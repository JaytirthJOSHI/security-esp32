cd "$(dirname "$(readlink -f "$0")")"; for l in F B; do docker exec -w $PWD kc kicad-cli pcb export svg --mode-single --page-size-mode 2 --exclude-drawing-sheet --drill-shape-opt 2 --layers $l.Cu,$l.Mask,$l.Silkscreen,Edge.Cuts,$l.Courtyard -o $1-$l.svg $1.kicad_pcb >/dev/null; docker exec -w $PWD kc sh -c "which rsvg-convert" >/dev/null 2>&1; done
cat > r.js <<'J'
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();for(const l of ['F','B']){const p=await b.newPage({viewport:{width:1500,height:1500}});const s=require('fs').readFileSync(process.argv[2]+'-'+l+'.svg','utf8').replace(/width="[\d.]+mm" height="[\d.]+mm"/,'width="1500" height="1500"');await p.setContent('<body style="margin:0;background:#fff">'+s);await p.screenshot({path:process.argv[2]+'-'+l+'.png'});}await b.close()})()
J
node r.js $1
