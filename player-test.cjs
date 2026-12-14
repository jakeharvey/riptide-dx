// Execute the inline bundle with a synthetic canvas and a manual frame clock.
// This is a logic test, with no browser, network, audio device or console ROM.
const fs=require('fs'),assert=require('assert'),vm=require('vm');
const html=fs.readFileSync('build/Play Riptide DX.html','utf8');
const src=html.split('<script>')[1].split('</script>')[0];
const nodes={},events={};let now=0,advance;
const ctx={fillRect(){},getImageData:()=>({data:new Uint8Array(304*240*4)}),putImageData(p){this.image=p.data}};
function element(id){return nodes[id]??={getContext:()=>ctx,style:{},dataset:{},classList:{toggle(){}},setAttribute(k,v){this[k]=v}}}
const context={console,performance,atob,document:{getElementById:element,body:element('body'),addEventListener(){},querySelectorAll:()=>[]},addEventListener(k,f){events[k]=f},requestAnimationFrame(step){advance=step}};
vm.runInNewContext(src,context);
function run(n){for(let i=0;i<n;i++)advance(now+=1000/60)}
function colors(){
 const out=new Set();
 for(let y=24;y<216;y++)for(let x=24;x<280;x++){
  const i=(y*304+x)*4;
  out.add((ctx.image[i]<<16)+(ctx.image[i+1]<<8)+ctx.image[i+2]);
 }
 return out.size;
}
run(45);const day=colors();assert(day>40);
nodes.night.onclick();run(8);const dusk=colors();assert(dusk>40);
assert.equal(nodes.body.dataset.mode,'night');
events.keydown({code:'KeyT',preventDefault(){}});run(8);assert.equal(nodes.body.dataset.mode,'day');
nodes.classic.onclick();run(45);const classic=colors();assert(classic>8&&classic<=15);
nodes.night.onclick();run(10);assert(colors()>40);
events.keydown({code:'Space',preventDefault(){}});run(6);assert(!nodes.tip.innerHTML.includes('Take the wheel'));
nodes.pause.onclick();run(5);assert.equal(nodes.shade.style.display,'grid');
nodes.reset.onclick();run(10);assert.equal(nodes.body.dataset.mode,'day');
console.log('Distinct RGB values in sample frames',{day,dusk,classic});
