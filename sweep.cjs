const fs=require('fs'),vm=require('vm'), assert=require('assert');
for(const name of ['decoder','tms9900','tms9918a','f18a'])vm.runInThisContext(fs.readFileSync('player/'+name+'.js','utf8'));
vm.runInThisContext(fs.readFileSync("player/bus.js",'utf8'));
const ctx={fillRect(){},getImageData:()=>({data:new Uint8Array(304*240*4)}),putImageData(){}};
for(let enhanced of [true,false]){
console.log(enhanced?'F18A':'9918A');
const m=machine(fs.readFileSync('build/RIPDX8.bin'),{getContext:()=>ctx},()=>{},enhanced,1);
for(let i=0;i<22;i++)m.frame(0,false)
const data=fs.readFileSync('build/riptide.equ','utf8');
let symbols=Object.fromEntries([...data.matchAll(/^(\w+):\s+equ\s+>([\da-f]+)/gmi)].map(e=>[e[1],parseInt(e[2],16)]))
const mem=m.mem, cpu=m.cpu, v=m.vdp;
function put(a,value){mem[a]=value>>8;mem[a+1]=value&255}
const set=(name,n)=>put(symbols[name],n);
const scan=new Uint8Array(192)
let samples=0,peak=0,over=0,maxCount=0,longest=0;
function test(ey,vy,by,explosion,supply){
  set('ey',ey);set('vy',vy);set('by',by);set('boom',explosion);set('supply',supply);
  put(0x8316,symbols.sync);cpu.PC=symbols.sprite;
  const start=cpu.cycles;
  while(m.bank||cpu.PC!==symbols.sync){cpu.run(1);assert(cpu.cycles-start<9000)}
  longest=Math.max(longest,cpu.cycles-start);
  samples++;
  scan.fill(0);
  let n=0;
  for(let i=v.spriteAttributeTable;n<32;i+=4,n++){
   let y=v.ram[i];if(y===208)break
   if(y>208)y-=256
   for(let line=Math.max(y+1,0);line<=y+16&&line<192;line++){
     peak=Math.max(peak,++scan[line]);
     if(scan[line]>4)over++;
   }
  }
  maxCount=Math.max(maxCount,n)
  assert(n<32)
}
assert.equal(m.bank,0)
for(let dusk of (enhanced?[0,65535]:[0]))for(let blink of [0,4])for(let phase of [0,4])for(let power of [0,1])for(let keys of [0,2,4,6]){
 set("dusk",dusk);set("blink",blink);set("frame",phase);set("power",power);set("keys",keys)
 for(let ey=68;ey<=190;ey++){
   for(let by=139;by>=17;by-=5)test(ey,18,by,0,0);
   for(let explosion of [0,1,2])test(ey,18,0,explosion,0)
 }
 for(let vy=18;vy<=175;vy++)test(68,vy,0,0,1)
}
set('hp',0);test(124,18,0,14,0);
console.log({samples,peak,maxCount,over,longest})

assert.equal(over,0);
}
