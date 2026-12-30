// Decoder for Honeywell 5800-series (and 2GIG) 345 MHz door, window and motion sensors.
//
// Frame: 64 bits, on/off keyed, Manchester coded, 156 us per half bit.
//   FF FE | channel (4) | id (20) | event (8) | CRC-16 (16)
// The format matches rtl_433's Honeywell decoder. SiX-series sensors are
// encrypted and will never decode here.
#pragma once

#include <cstddef>
#include <cstdint>
#include <optional>
#include <vector>

namespace honeywell_345 {

struct Frame {
  uint8_t channel = 0;
  uint32_t id = 0;
  uint8_t event = 0;

  // Doors and windows: use reed_open(). Seen from real sensors: A0 = open,
  // 80 = closed, 84 = closed + check-in. Bit 0x80 stays set the whole time.
  bool reed_open() const { return event & 0x20; }
  // Motion sensors: 80 = motion, 00 = clear. Never use this for a door.
  bool motion() const { return event & 0x80; }
  bool tamper() const { return event & 0x40; }
  bool alarm() const { return event & 0x10; }
  bool low_battery() const { return event & 0x08; }
  bool heartbeat() const { return event & 0x04; }
};

inline uint16_t crc16(const uint8_t *data, size_t len, uint16_t poly) {
  uint16_t crc = 0;
  for (size_t i = 0; i < len; i++) {
    crc ^= uint16_t(data[i] << 8);
    for (int bit = 0; bit < 8; bit++)
      crc = (crc & 0x8000) ? uint16_t((crc << 1) ^ poly) : uint16_t(crc << 1);
  }
  return crc;
}

inline std::optional<Frame> parse(uint64_t bits48) {
  uint8_t b[6];
  for (int i = 0; i < 6; i++)
    b[i] = uint8_t(bits48 >> (40 - 8 * i));
  Frame f;
  f.channel = b[0] >> 4;
  f.id = (uint32_t(b[0] & 0x0F) << 16) | (uint32_t(b[1]) << 8) | b[2];
  f.event = b[3];
  const uint16_t crc = uint16_t((b[4] << 8) | b[5]);
  if (f.id == 0 && crc == 0)
    return {};
  const bool two_gig = f.channel == 0x2 || f.channel == 0x4 || f.channel == 0xA;
  if (crc16(b, 4, two_gig ? 0x8050 : 0x8005) != crc)
    return {};
  return f;
}

// raw: pulse lengths in microseconds, positive = carrier on, negative = off.
// Returns the first frame whose CRC is correct.
inline std::optional<Frame> decode(const std::vector<int32_t> &raw) {
  constexpr int32_t HALF_US = 156;
  constexpr int8_t GAP = -1;

  // 1. Pulses -> half-bit levels. Lengths that fit neither 1 nor 2 half bits end a run.
  std::vector<int8_t> half;
  half.reserve(raw.size() * 2);
  for (int32_t pulse : raw) {
    const int8_t level = pulse > 0;
    const int32_t us = pulse > 0 ? pulse : -pulse;
    if (us < HALF_US / 2) {
      half.push_back(GAP);
    } else if (us < HALF_US * 3 / 2) {
      half.push_back(level);
    } else {
      // The silence after a frame swallows its last half bits, so a long pulse still counts as two.
      half.push_back(level);
      half.push_back(level);
      if (us >= HALF_US * 3)
        half.push_back(GAP);
    }
  }

  // 2. Half bits -> bits. The bit boundary and the polarity are unknown, so try all four.
  for (size_t phase = 0; phase < 2; phase++) {
    for (int8_t one = 0; one < 2; one++) {
      int ones = 0;        // length of the current run of preamble 1s
      int remaining = 0;   // data bits still to collect, 0 = still searching
      uint64_t data = 0;
      // A gap can shift the boundary, but then the other phase picks the frame up.
      for (size_t i = phase; i + 1 < half.size(); i += 2) {
        if (half[i] == GAP || half[i + 1] == GAP || half[i] == half[i + 1]) {
          ones = remaining = 0;
          continue;
        }
        const bool bit = half[i] == one;
        if (remaining > 0) {
          data = (data << 1) | bit;
          if (--remaining == 0) {
            if (auto frame = parse(data))
              return frame;
            ones = 0;
          }
        } else if (bit) {
          ones++;
        } else {
          if (ones >= 11) {
            remaining = 48;
            data = 0;
          }
          ones = 0;
        }
      }
    }
  }
  return {};
}

}  // namespace honeywell_345
