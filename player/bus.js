// Cartridge bus for RIPTIDE. Start at the program list entry, bypassing the OS.
const Log = {getLog:()=>({info(){},debug(){},setMinLevel(){},warn:console.warn,error:console.error})};
Number.prototype.toHexByte=function(){return this.toString(16).padStart(2,"0")};
Number.prototype.toHexWord=function(){return this.toString(16).padStart(4,"0")};
function machine(rom,canvas,psg=()=>{},enhanced=true,startBank=0){
 const mem=new Uint8Array(65536);
 let bank=startBank;
 const select=n=>{bank=n;mem.set(rom.subarray(n*8192,n*8192+8192),0x6000)};
 select(bank);
 let col=0, buttons=0, lastPoll=0, lastWrite=0, satWrite=0, overshoot=0;
 const cru={
   writeBit(bit,set){ if(bit>=18&&bit<=20){let m=1<<(bit-18);col=(col&~m)|(set?m:0)} },
   setVDPInterrupt(){},isVDPInterrupt(){return false},isTimerInterrupt(){return false}
 };
 cru.readBit=function(bit){
   const matrix=[(buttons>>4)&2,((buttons&64)?32:0)|((buttons&128)?128:0),((buttons&256)?32:0)|((buttons&512)?64:0),0,(buttons&1024)?64:0,0,buttons&31,0];
   return !(matrix[col]&(1<<(bit-3)));
 };
 const vdp=enhanced?new F18A(canvas,cru,{setGROMClock(){}},true):new TMS9918A(canvas,cru,true);
 const word=a=>mem[a]*256+mem[a+1];
 const bus={getWord:word,
   readWord(a,cpu){a&=65534;
     if(a<0x8300||a>=0x8400)cpu.addCycles(4);
     if(a===0x8802){lastPoll=cpu.cycles;return vdp.readStatus()<<8}
     if(a>=0x6000&&a<0x8000||a>=0x8300&&a<0x8400||a===0x8c00||a===0x8c02||a===0x8400)return word(a);
     throw Error("Bad read "+a.toString(16)+" PC "+cpu.PC.toString(16));
   },
   writeWord(a,w,cpu){a&=65534;
     if(a>=0x8300&&a<0x8400){mem[a]=w>>8;mem[a+1]=w;return}
     cpu.addCycles(4);
     const b=w>>8;
     if(a===0x6000||a===0x6002)select((a>>1)&1);
     else if(a===0x8c02)vdp.writeAddress(b);
     else if(a===0x8c00){if(vdp.addressRegister>=0x1b00&&vdp.addressRegister<0x1b80)satWrite=cpu.cycles;lastWrite=cpu.cycles;vdp.writeData(b)}
     else if(a===0x8400){psg(b);cpu.addCycles(28)}
     else throw Error("Bad write "+a.toString(16));
   }
 };
 const cpu=new TMS9900(bus,cru,{},[],[]);
 cpu.PC=word(word(0x6006)+2);
 return {cpu,mem,word,vdp,get bank(){return bank},frame(keys=0,render=true){
   buttons=keys;
   const start=cpu.cycles;
   overshoot=cpu.run(50000-overshoot);
   if(render)vdp.drawFrame(0);
   vdp.statusRegister|=128;
   return [lastPoll-start,lastWrite-start,satWrite-start];
 }};
}
