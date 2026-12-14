const fs=require('fs'),vm=require('vm'), assert=require('assert');
for(const name of ['decoder','tms9900','tms9918a','f18a'])vm.runInThisContext(fs.readFileSync('player/'+name+'.js','utf8'));
vm.runInThisContext(fs.readFileSync("player/bus.js",'utf8'));
const ctx={fillRect(){},getImageData:()=>({data:new Uint8Array(304*240*4)}),putImageData(){}};
for(let enhanced of [true,false]){
console.log(enhanced?'F18A':'9918A');
const m=machine(fs.readFileSync('build/RIPDX8.bin'),{getContext:()=>ctx},()=>{},enhanced,1);
const w=i=>m.word(0x8300+i);
let max=0,ms=0,miss=0,total=0,scan=0,hits=0,dock=0,damaged=0,passed=0;
const symbols=fs.readFileSync('build/riptide.equ','utf8');
const nchar=parseInt(symbols.match(/nchar:\s+equ\s+>([0-9a-f]+)/i)[1],16)/8;
function tick(k){
 let hp=w(58),before=w(62),bl=w(64),sup=w(66);
 let [poll,write,sat]=m.frame(k|(total%13===0?1024:0),false);
 if(total>20&&hp&&w(58)){
    max=Math.max(write,max);ms=Math.max(ms,sat)
    if(poll<49000){if(++miss<5)console.log("late",total,poll,write,sat,m.cpu.PC.toString(16))}
    assert(w(44)>=59&&w(44)<=181)
    if(w(62)>before){dock++;if(dock===1) console.log("dock",total,w(62),w(58))}
    if(w(58)<hp)damaged++;
    if(w(64)===18&&bl===0)hits++;
    if(sup&&!w(66)&&w(62)<=before)passed++;
 }
 total++;
 if(!m.vdp.displayOn)return;
 let counts=new Uint8Array(192);
 const a=m.vdp.ram;
 for(let i=0x1b00;i<0x1b80&&a[i]!=208;i+=4){
  for(let y=a[i]+1;y<a[i]+17&&y<192;y++) {
    scan=Math.max(scan,++counts[y]);
    if(counts[y]>4)throw Error('overflow at '+total+' line '+y+' '+[w(44),w(48),w(52),w(56),w(64),w(66),JSON.stringify(Array.from(a.slice(0x1b00,0x1b60)))]);
  }
 }
 if(w(58)>0&&total>20){
 const table=m.vdp.nameTable;
 assert([0x1800,0x1c00].includes(table));
 for(let i=table;i<table+768;i++)assert(a[i]<nchar)
 }
}
// Attract mode, then CRU keyboard and joystick checks.
for(let f=0;f<220;f++)tick(0);
assert.equal(w(68),0);assert.equal(w(192),enhanced?65535:0);
for(let [key,val] of [[64,2],[128,8],[256,4],[512,16],[32,1]]){tick(key);assert.equal(w(42),val);}
function follow(x,extra=0){let dx=x-w(44);return (dx<-1?2:dx>1?4:0)|extra}
// Track rivals and supply vans with alternating throttle and brake.
for(let f=0;f<3200;f++){
 let k=follow(w(w(66)||w(64)&&w(70)%2?50:46),f%300<140?17:9)
 if(w(58)==0)break
 tick(k)

}
console.log({hits,dock,passed,max,ms,scan,miss,damaged,total,score:Array.from(m.mem.slice(0x8391,0x8396))})
assert(dock>2&&hits>6)
// Force contact until all hearts are gone, release fire and restart.
for(let f=0;f<1400&&w(58)>0;f++)tick(follow(w(46)));
assert.equal(w(58),0); for(let i=0;i<5;i++)tick(0);
for(let i=0;i<6;i++)tick(1)
assert.equal(w(58),3);
for(let f=0;f<3000;f++)tick(w(58)?(f%90<45?7:24):(f%2?0:1));
console.log({hits,dock,passed,max,ms,scan,miss,damaged,total})

assert.equal(miss,0);
assert(max<50000 && scan<=4 && damaged>0 && passed>0);
assert.equal(m.cpu.illegalCount,0);

}
