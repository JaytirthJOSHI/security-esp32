// Runs on a computer, no hardware needed:
//   g++ -std=c++17 -Wall -Wextra -o /tmp/t firmware/test/test_honeywell_345.cpp && /tmp/t
#include "../honeywell_345.h"
#include <cstdio>
#include <cstdlib>

using honeywell_345::decode;
using honeywell_345::Frame;

static int failures = 0;
#define CHECK(x) do { if (!(x)) { std::printf("FAIL line %d: %s\n", __LINE__, #x); failures++; } } while (0)

// Turn 8 bytes into the signed microsecond pulses that ESPHome's on_raw gives.
// flip swaps mark and space, jitter adds up to +/- that many microseconds per edge.
static std::vector<int32_t> pulses(const uint8_t (&bytes)[8], bool flip, int jitter) {
  std::vector<bool> half;
  for (uint8_t byte : bytes)
    for (int i = 7; i >= 0; i--) {
      bool bit = (byte >> i) & 1;
      half.push_back(bit != flip);
      half.push_back(bit == flip);
    }
  std::vector<int32_t> out;
  for (size_t i = 0; i < half.size();) {
    size_t j = i;
    while (j < half.size() && half[j] == half[i]) j++;
    int us = int(j - i) * 156 + (jitter ? std::rand() % (2 * jitter + 1) - jitter : 0);
    out.push_back(half[i] ? us : -us);
    i = j;
  }
  return out;
}

// The sensor ID 12345 is made up. CRCs were worked out separately in Python.
struct Sample { uint8_t event; uint8_t bytes[8]; };
static const Sample SAMPLES[] = {
    {0xA0, {0xFF, 0xFE, 0x81, 0x23, 0x45, 0xA0, 0x0B, 0x45}},  // door open
    {0x80, {0xFF, 0xFE, 0x81, 0x23, 0x45, 0x80, 0x8B, 0x86}},  // door closed, or motion seen
    {0x84, {0xFF, 0xFE, 0x81, 0x23, 0x45, 0x84, 0x0B, 0x9D}},  // door closed + check-in
    {0x00, {0xFF, 0xFE, 0x81, 0x23, 0x45, 0x00, 0x08, 0x85}},  // motion clear
    {0xE0, {0xFF, 0xFE, 0x81, 0x23, 0x45, 0xE0, 0x8A, 0xC6}},  // door open + tamper
    {0x88, {0xFF, 0xFE, 0x81, 0x23, 0x45, 0x88, 0x0B, 0xB5}},  // door closed + low battery
};
static const uint8_t (&OPEN_FRAME)[8] = SAMPLES[0].bytes;
static const uint8_t TWOGIG_FRAME[8] = {0xFF, 0xFE, 0xA1, 0x23, 0x45, 0x4C, 0x74, 0x00};

int main() {
  for (bool flip : {false, true}) {
    auto f = decode(pulses(OPEN_FRAME, flip, 0));
    CHECK(f.has_value());
    if (f) {
      CHECK(f->channel == 8 && f->id == 0x12345);
      CHECK(f->reed_open() && !f->tamper() && !f->low_battery() && !f->heartbeat());
    }
  }
  auto g = decode(pulses(TWOGIG_FRAME, false, 0));
  CHECK(g && g->channel == 0xA && g->id == 0x12345);
  CHECK(g && !g->reed_open() && g->tamper() && g->low_battery() && g->heartbeat());

  // What each event byte means, as seen from real 5800 sensors in a 24 h test.
  // Doors keep bit 0x80 set all the time, so only bit 0x20 tells open from closed.
  struct Want { bool reed_open, motion, tamper, low_battery, heartbeat; };
  const Want want[] = {
      {true, true, false, false, false},   // A0
      {false, true, false, false, false},  // 80
      {false, true, false, false, true},   // 84
      {false, false, false, false, false}, // 00
      {true, true, true, false, false},    // E0
      {false, true, false, true, false},   // 88
  };
  for (size_t i = 0; i < sizeof(want) / sizeof(want[0]); i++) {
    auto s = decode(pulses(SAMPLES[i].bytes, false, 0));
    CHECK(s && s->event == SAMPLES[i].event);
    if (!s) continue;
    CHECK(s->reed_open() == want[i].reed_open);
    CHECK(s->motion() == want[i].motion);
    CHECK(s->tamper() == want[i].tamper);
    CHECK(s->low_battery() == want[i].low_battery);
    CHECK(s->heartbeat() == want[i].heartbeat);
  }

  for (int i = 0; i < 1000; i++) CHECK(decode(pulses(OPEN_FRAME, i & 1, 45)).has_value());

  // A frame in the middle of receiver noise.
  auto p = pulses(OPEN_FRAME, false, 30);
  std::vector<int32_t> noisy{80, -95, 700, -60, 156, -900};
  noisy.insert(noisy.end(), p.begin(), p.end());
  noisy.insert(noisy.end(), {-2000, 77, -400});
  CHECK(decode(noisy).has_value());

  // Every single-bit error in the 48 data bits must be rejected.
  for (int bit = 16; bit < 64; bit++) {
    uint8_t bad[8];
    std::copy(std::begin(OPEN_FRAME), std::end(OPEN_FRAME), bad);
    bad[bit / 8] ^= 0x80 >> (bit % 8);
    CHECK(!decode(pulses(bad, false, 0)).has_value());
  }

  // Junk, empty and cut-off input.
  CHECK(!decode({}).has_value());
  CHECK(!decode({156, -156, 312}).has_value());
  p.resize(p.size() / 2);
  CHECK(!decode(p).has_value());
  int hits = 0;
  for (int i = 0; i < 2000; i++) {
    std::vector<int32_t> n;
    for (int k = 0; k < 400; k++) { int us = 60 + std::rand() % 400; n.push_back(k & 1 ? -us : us); }
    hits += decode(n).has_value();
  }
  CHECK(hits == 0);

  std::printf(failures ? "%d check(s) failed\n" : "all checks passed\n", failures);
  return failures != 0;
}
