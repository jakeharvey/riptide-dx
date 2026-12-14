"""Rebuild the raw TI cartridge, MAME RPK and optional standalone player."""
import os,sys,subprocess,zipfile,base64
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
out=Path('build')
out.mkdir(exist_ok=True)
subprocess.run([sys.executable,'color.py'],check=True)
banks=[]
for src in ['riptide','enhanced']:
    dest=out/(src+'.bank')
    subprocess.run([sys.executable,'tools/xas99.py','-R','-b','--quiet-opts',src+'.asm','-o',str(dest),'-L','build/'+src+'.lst','-E','build/'+src+'.equ'],check=True)
    data=dest.read_bytes()
    assert data[:2]==b'\xaa\x01' and len(data)<=8192
    print(src,len(data),'bytes used out of 8192')
    banks.append(data.ljust(8192,b'\xff'))
assert banks[0][:96]==banks[1][:96]
rom=b''.join(banks)
raw=out/'RIPDX8.bin'
raw.write_bytes(rom)
with zipfile.ZipFile(out/'RiptideDX.rpk','w',zipfile.ZIP_DEFLATED) as z:
    z.writestr('layout.xml','''<?xml version="1.0" encoding="utf-8"?>
<romset version="1.0">
  <resources><rom id="romimage" file="RIPDX8.bin"/></resources>
  <configuration><pcb type="paged378">
    <socket id="rom_socket" uses="romimage"/>
  </pcb></configuration>
</romset>''')
    z.writestr(raw.name,rom)
if Path('player').is_dir():
    read=lambda name:(Path('player')/name).read_text(encoding='utf8')
    page=read('player.html').replace('@@LICENSE@@',read('LICENSE'))
    page=page.replace('@@EMU@@','\n'.join(read(n+'.js') for n in ['decoder','tms9900','tms9918a','f18a']))
    page=page.replace('@@BUS@@',read('bus.js')).replace('@@ROM@@',base64.b64encode(rom).decode())
    (out/'Play Riptide DX.html').write_text(page,encoding='utf8')
