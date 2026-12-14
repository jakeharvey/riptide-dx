"""RIPTIDE / 9918A Graphics II tile and sprite compiler. No library dependencies."""
from pathlib import Path
tiles=[]
def tile(*rows):
    assert len(rows)==8 and all(len(r)==8 for r in rows),rows
    pat=[];col=[]
    for r in rows:
        a,b=sorted(set(r))[0],sorted(set(r))[-1]
        assert len(set(r))<=2,r
        pat.append(int(''.join('1' if x==b else '0' for x in r),2))
        col.append(int(b+a,16))
    data=bytes(pat+col)
    if data not in tiles:tiles.append(data)
    assert len(tiles)<=256
    return tiles.index(data)
def sheet(s):
    rows=s.strip().upper().split()
    assert len(set(map(len,rows)))==1,rows
    return [[tile(*(r[x:x+8] for r in rows[y:y+8])) for x in range(0,len(rows[0]),8)] for y in range(0,len(rows),8)]
def solid(c):return tile(*([c*8]*8))
black=solid('1')
# Seven-line hand-cut figures. Score and speed share a white/gold ramp.
digits=['3e63676b73633e','0c1c3c0c0c0c3f','3e63030e38607f','7e03031e03633e','060e1e36667f06','7f607e0303633e','1e30607e63633e','7f63060c181818','3e63633e63633e','3e63633f03063c']
def glyph(s,pal):
    return tile('11111111',*[''.join(c if n&(128>>i) else '1' for i in range(8)) for n,c in zip(bytes.fromhex(s),pal)])
for d in digits:glyph(d,'FFFBBAA1')
def text(s,chars,pal):return [glyph(chars[c],pal) if c!=' ' else 0 for c in s]
logo=text('RIPTIDE',dict(R='7c66667c786c66',I='7e18181818187e',P='7c66667c606060',T='7e7e1818181818',D='7c66666666667c',E='7e60607c60607e'),'FF777551')
mph=text('MPH',dict(M='0000446c544444',P='00007844784040',H='000044447c4444'),'EEEEEEE1')
heart=glyph('006cfefe7c3810','1F988861')
empty=glyph('006c9282442810','1EEEEEE1')
bolt=glyph('0e1c387e1c3870','FF77FF71')
idle=glyph('0e1c387e1c3870','66666661')
line=tile(*(['11111111']*3+['44444444','77777777']+['11111111']*3))
flag=tile('11111111',*(['FF11FF11']*2+['11FF11FF']*2+['FF11FF11']*2+['11FF11FF']))
hud=[0,flag]+logo+[0,idle,0,heart,heart,heart,0,0]+[1]*5+[0]+[2,5,1]+mph+[0,flag,0]
assert len(hud)==32
# Surf and beach. The two shores scroll independently of the centre strip.
sea=solid('4')
swell=sheet("""
44444444
44444444
44444444
44447744
44774474
74444444
44444444
44444444
""")[0][0]
wave=sheet("""
4444444444444555
4444444444455555
4444444455555577
4444555555577775
4455555577755555
5555777755555555
5577555555555555
5555555555555555
""")[0]
water=[]
for z in range(32):
    row=[sea,sea]
    if z%11==0:row[0]=swell
    if z%11==5:row[1]=swell
    if z%16==9:row=wave
    water.append(row)
foam=sheet("""
444455557777777FBBBBBBBB
44445555777777FFBBBBBBBA
4444555577F77FFFBBBBBBAA
444555557777FF7FBBBBBBBB
44555555777FF77FBBBBBBBB
4555555577FF77FFBBBBBBBB
555555557FF77FFFBBBBBBBB
55555555FF7FFFF7BBBBBBBB
55555555FFFF7777BBBBBBBB
555555557FF77FF7BBBBBBBB
4555555577FF777FBBBBBBBB
44555555777FF77FBBBBBBBB
444555557777FFFFBBBBBBBB
444455557F7777FFBBBBBBBB
444455557777777FBBBBBBBB
44444455777777FFBBBBBBBB
""")
# Fronds and bent ringed trunks, 24 by 32, with cast shadows.
palm=sheet("""
BBBBBBBBBBBBBBBBBBBBBBBB
BBBBBBBBBB11BBBBBBBBBBBB
BBBBBBBBBB111BBBBBBBBBBB
BBBBBBBBBBB1BBBBBBBBBBBB
BB1111BB11B11BB1BB111BBB
B11111111BB11B11111111BB
111BB11111111111111BB11B
11BBBBB11111111BBBBBBB1B
BBBBB111111111111BBBBBBB
BBB1111122222222111BBBBB
BB111111121221211111BBBB
B11BB111111111111B111BBB
11BB11BB111111111BBB11BB
1BB11BB1BB11BB1111BBB1BB
BB11BBB1BB11BB1BB11BBBBB
BB1BBBB1BB11BB1BBB1BBBBB
B11BBBBBBB11BBBBBB11BBBB
B1BBBBBBBB11BBBBBBB1BBBB
BBBBBBBBBBBAABBBBBBBBBBB
BBBBBBBBBBB11BBBBBBBBBBB
BBBBBBBBBBB11BBBBBBBBBBB
BBBBBBBBBBBBAABBBBBBBBBB
BBBBBBBBBBBB11BBBBBBBBBB
BBBBBBBBBBBB11BBBBBBBBBB
BBBBBBBBBBBBBAABBBBBBBBB
BBBBBBBBBBBBB11BBBBBBBBB
BBBBBBBBBBBBAAAABBBBBBBB
BBBBBBBBBAAAAAAAAAABBBBB
BBBBBBAAAAAAAAAABBBBBBBB
BBBBBBBAAAAAABBBBBBBBBBB
BBBBBBBBBBBBBBBBBBBBBBBB
BBBBBBBBBBBBBBBBBBBBBBBB
""")
# Recolour palm into dark green silhouette with lemon/lime highlights.
for y,row in enumerate(palm):
    for x,n in enumerate(row):
        a=tiles[n]
        tiles[n]=a[:8]+bytes([(((12 if y<2 else 6) if c>>4==1 else c>>4)<<4)|((12 if y<2 else 6) if c&15==1 else c&15) for c in a[8:]])
sand=solid('B')
grass=solid('C')
tuft=sheet("""
CCCCCCCC
CCCCCCCC
CC3C3CCC
CCC3CCCC
CCCCCCCC
CCCCCCCC
CCCCCCCC
CCCCCCCC
""")[0][0]
rough=sheet("""
CCCCCCCC
CCCCC222
C2CC2222
22222332
22233333
22333333
33333333
33333333
33333333
33333333
33333233
32332222
22222222
C22CC22C
CCCCCCCC
CCCCCCCC
""")
bank=sheet("""
BBBBCCCC
BBBCCCCC
BBCCCCCC
BBBCCCCC
BBBCCCCC
BBBBCCCC
BBBCCCCC
BBBCCCCC
""")[0][0]
# Right shoulder, steel barrier and a two-tile direction board.
post=tile('CCCEEECC','CC11111C','111FFF11','111FFF11','11188811','CC11111C','CCCEEECC','CCCEEECC')
rail=tile(*(['CCCEEECC']*8))
board=sheet("""
C11111111111111C
1AAAAAAAAAAAAAA1
1AAA11AAAA11AAA1
1AA111AAA111AAA1
1A111AAA111AAAA1
1111AAA111AAAAA1
1A111AAA111AAAA1
1AA111AAA111AAA1
1AAA11AAAA11AAA1
1AAAAAAAAAAAAAA1
1111111111111111
CCC1CCCCCCCC1CCC
CCC1CCCCCCCC1CCC
CCC1CCCCCCCC1CCC
CCCCCCCCCCCCCCCC
CCCCCCCCCCCCCCCC
""")
# Broadleaf canopies with an offset shadow
tree=sheet("""
CCCCCCCCCC1111CC
CC1111CC1111111C
C111111111111111
1112222112222111
1222222222222211
2223322222332222
2233333323333322
2333333323333332
2333333222333332
2233322222223322
2222222222222222
1222222112222211
1111111111111111
C11111111111111C
CC11111CCC1111CC
CCCCCCCCCCCCCCCC
""")
pebbles=tile('BBBBBBBB','BBABBBBB','BBBBBBBB','BBBBBBBA','BBBBBBAA','BBBBBBBB','BABBBBBB','BBBBBBBB')
beach=tile('BBBBAAAA','BBBBBAAA','BBBBBAAA','BBBBBBAA','BBBBBAAA','BBBBBAAA','BBBBAAAA','BBBAAAAA')
surf=tile('44444444','44444444','44554444','45555444','55555555','57777555','55555555','44445554')
blooms=tile('CCCCCCCC','CCCCCCCC','CCFCCCCC','CFFFCCFC','CCFCCFFF','CCCCCCFC','CCCCCCCC','CCCCCCCC')
blades=tile('CCCCCCCC','CCCCCCCC','CC2CCCC2','C222CC22','22222222','33323332','33333333','33333333')
leaves=tile('33333333','33333333','33233332','22232222','22222222','CC22CC22','CCC2CCCC','CCCCCCCC')
spray=tile('44444444','44444444','44444444','44447444','47774474','74444444','44444444','44444444')
# Taper the surf around the little points of land under the palms.
def shoreline(k):
    # Transition cells use white foam as a common colour.
    pixels='4'*(k*2+3)+'5'*5+'7'*5+'F'*3+'B'*(16-2*k)
    result=''
    for i in range(0,32,8):
        cell=pixels[i:i+8]
        if len(set(cell))==3:
            if cell.count(cell[0])<cell.count(cell[-1]):
                cell=cell.replace(cell[0],cell[4])
            else:
                cell=cell.replace(cell[-1],cell[3])
        result+=cell
    return result
inlet=sheet(' '.join(shoreline(k) for k in [8,8,7,7,6,6,5,4,4,3,2,2,1,1,0,0]))
outlet=sheet(' '.join(shoreline(k) for k in [0,0,1,1,1,2,3,3,4,5,6,6,7,7,8,8]))
left=[];right=[]
for i in range(32):
    a=water[i]+foam[i%2]
    y=i%16
    if 3<=y<7:a[2:]=palm[y-3]
    elif y in [2,7]: a[3:]=[sand,pebbles]
    elif y in [0,1,8,9]:a[4]=beach
    elif y in [12,13]:a[4]=bank
    else:a[4]=pebbles if y==11 else sand
    if y in (1,2):a[0:4]=inlet[y-1]
    if y in (7,8):a[0:4]=outlet[y-7]
    if y in (3,4,5,6):a[0:2]=foam[i%2][:2]
    if y==11:a[0]=surf
    if y==12:a[0]=spray
    left+=a
    b=[post if i%4==0 else rail,grass,tuft if i%3==0 else grass,grass,grass]
    if y in (0,1,7,8):b[2:4]=tree[y%7]
    if y in (3,4):b[:2]=board[y-3]
    if y in (10,11,14,15):b[3:5]=tree[y%2]
    if y in (5,6,12,13):b[2]=rough[(y+1)%2][0]
    if y in (10,11,12,13,14,15): b[1]=[blades,leaves][y%2]
    if y in (2,8,13):b[4]=blooms
    if y in (0,6):b[4]=tuft
    if i in (16,17):b[2:4]=[blooms,tuft]
    right+=b
# The road moves eight pixels over two rows where the dash breaks.
def roadedge(side,d,c):
    def sliver(k):
        # Each of the 8-pixel colour cells uses two inks at most.
        strip='C'*(4+k)+c*8+'11FF'+'1'*(8-k)
        if d==0:strip=strip[:16].replace('888811FF','88881188')
        return strip if side==0 else strip[::-1]
    if d==0:return sheet(' '.join([sliver(0)]*8))[0]
    return sheet(' '.join(sliver(i//2 if d>0 else 7-i//2) for i in range(16)))
dash=tile(*(['111EE111']*8))

roads=[];indices=[];centers=[]
def choose(s):
    if s not in roads:roads.append(s)
    return roads.index(s)*22
for y in range(64):
    phase=y%8
    x=[-2,-1,0,1,2,1,0,-1][y//8]
    d=1 if y<32 else -1
    bevel=phase in (5,6)
    if phase==7:x+=d
    centers.append(120+8*x+(d*(2+4*(phase-5)) if bevel else 0))
    if bevel:
        l=roadedge(0,d,'F')[phase-5];r=roadedge(1,-d,'F')[phase-5]
        row=[grass]*(2+x+min(0,d))+l+[black]*13+r
    else:
        c='F' if phase in (0,1,4,7) else '8'
        mid=[black]*14
        if phase in (0,1,2):mid[4]=mid[9]=dash
        row=[grass]*(2+x)+roadedge(0,0,c)+mid+roadedge(1,0,c)
    row+=[grass]*(22-len(row))
    if row[0]==grass:row[0]=[tuft,grass,grass,blooms,grass,grass,tuft,grass][phase]
    if row[21]==grass:row[21]=[grass,tuft,grass,grass,grass,tuft,grass,grass][phase]
    indices.append(choose(row))
# Vehicles are assembled from 16x16 hardware planes. Ink priority
# in each legend runs from front to back. Dots are transparent.
coupe="""
.....wwwwww.....
...wwwwwwwwww...
..wcccwwwwcccw..
..wwwwwwwwwwww..
..wwwwwwwwwwww..
.bwwwwbbbbwwwwb.
.bwwwbbbbbbwwwb.
.bwwwbwwwwbwwwb.
..wwwwwwwwwwww..
..wwbbbbbbbbww..
..wbbccccccbbw..
..wbccccccccbw..
.wwwbcbbbbcbwww.
wwbwbbbbbbbbwbww
..bwwwwwwwwwwb..
..bwwwwwwwwwwb..
..bcwwwwwwwwcb..
..bcwwwwwwwwcb..
..bbwwwwwwwwbb..
.bwbwwwwwwwwbwb.
.bwwbbbbbbbbwwb.
.bwwbccccccbwwb.
.bwwbbbbbbbbwwb.
.bwwbbbbbbbbwwb.
..wbbbbbbbbbbw..
.wwwwwwwwwwwwww.
.wbbbbbbbbbbbbw.
..wwwwwwwwwwww..
..rrrwwwwwwrrr..
..rrrbbbbbbrrr..
...wwbbwwbbww...
....b......b....
"""
# Manta: a blunt copper nose, split canopy and outboard cutter pods.
manta="""
......yyyy......
....rrryyrrr....
...rrrryyrrrr...
..yyrrryyrrryy..
..rrrrryyrrrrr..
..r.rrryyrrr.r..
.rr.rr.rr.rr.rr.
.rr.rr....rr.rr.
..rrrrrrrrrrrr..
..rr..rrrr..rr..
..r.yy....yy.r..
..r..........r..
..rr........rr..
...rrrrrrrrrr...
.y.rrryrryrrr.y.
.y.rrryrryrrr.y.
yy.rrryrryrrr.yy
.yrrr.rrrr.rrry.
yyrr..rrrr..rryy
.yrr........rry.
yyrr..yyyy..rryy
.y.rr......rr.y.
.y.rrrrrrrrrr.y.
..rrryrrrryrrr..
..rrryrrrryrrr..
..rr.rrrrrr.rr..
.rrrrrrrrrrrrrr.
.ryyyrrrrrryyyr.
..rrr......rrr..
...yy......yy...
................
................
"""
cab="""
....wwwwwwww....
..wwwwwwwwwwww..
.wyyywwwwwwyyyw.
.wbbbbbbbbbbbbw.
.wbbbwwwwwwbbbw.
.wbbbbbbbbbbbbw.
.w............w.
ww..bbbbbbb...ww
ww.bbbbbbb....ww
.w............w.
.wbbbbbbbbbbbbw.
.wwwwwwwwwwwwww.
..wbbbbbbbbbbw..
..bbbbbbbbbbbb..
...ww......ww...
..bbbbbbbbbbbb..
"""
carrier="""
.wwwwwwwwwwwwww.
wbbbbbbbbbbbbbbw
wbwwwwwwwwwwwwbw
wbwbbbbbbbbbbwbw
wbwbbbbbyyybbwbw
wbwbbbbyyybbbwbw
wbwbbbyyybbbbwbw
wbwbbyyybbbbbwbw
wbwbyyyyyyyybwbw
wbwbbbbbyyybbwbw
wbwbbbbyyybbbwbw
wbwbbbyyybbbbwbw
wbwbbyyybbbbbwbw
wbwbbbybbbbbbwbw
wbwbbbbbbbbbbwbw
wbwwwwwwwwwwwwbw
wbbbbbbbbbbbbbbw
wwwwwwwwwwwwwwww
wbbbbbbbbbbbbbbw
wybybybyybybybyw
wbbbbbbbbbbbbbbw
wwwwwwwwwwwwwwww
wbb..........bbw
wbb...yyyy...bbw
wbb..yyyyyy..bbw
wbb.yyy..yyy.bbw
wbb..........bbw
wbb...yyyy...bbw
wbb..yyyyyy..bbw
wbb.yyy..yyy.bbw
.wy..........yw.
.wwwwwwwwwwwwww.
"""
spark="""
..y........y....
..yr..y....y..r.
...yr.yy..yy.r..
....yryyyyyyr...
r...ryrryyyy..yy
.ryyrrryrrryyy..
...yryyryrrry...
..yyryyyyyrryr..
.ryrryyyyyyrryy.
yyryryyyryryrryy
...rryryyryyr...
..ryryrrryyyr...
.ry.yyr.yy.yr...
...yy...y...yy..
..y.....y....yr.
........r.......
"""
sprites=[]
def plane(lines,ink):
    assert len(lines)==16 and all(len(s)==16 for s in lines),[(len(s),s) for s in lines]
    sprites.extend(int(''.join('1' if c in ink else '0' for c in s[x:x+8]),2) for x in (0,8) for s in lines)
def car(s,*inks):
    rows=s.strip().split()
    for ink in inks:
        plane(rows[:16],ink)
        plane(rows[16:],ink)
car(coupe,'r','c','wcr','b')
car(manta,'y','r')
car(carrier,'y','w','by')
for ink in ['y','r']:plane(spark.strip().split(),ink)
for row in ['.......xx.......','..xx........xx..']:
    plane(['.'*16]*9+[row]*7,'x')
# Dark underlay so lane dashes cannot show through the cockpit.
def backing(s):
    return '\n'.join(''.join('k' if len(row)-len(row.lstrip('.'))<=i<len(row.rstrip('.')) else '.' for i in range(16)) for row in s.strip().split())
car(backing(manta),'k')
plane(cab.strip().split(),'w')
plane(cab.strip().split(),'by')
# Alternate teeth and moving glints on the cutter arms.
car(manta.replace('yy.rrryrryrrr.yy','...rrryrryrrr...').replace('.yrrr.rrrr.rrry.','yyrrr.rrrr.rrryy').replace('yyrr..rrrr..rryy','.yrr..rrrr..rry.').replace('.yrr........rry.','yyrr........rryy').replace('yyrr..yyyy..rryy','.yrr..yyyy..rry.'),'y')
plane(cab.strip().split(),'y')
# Two additional banks for steering. Offset the nose and tail
# in opposite directions, retaining the full-width mirrors.
for direction in [-1,1]:
    bank=[]
    for y,scanline in enumerate(coupe.strip().split()):
        dx=direction*(2 if y<3 else 1 if y<10 else 0 if y<21 else -1 if y<29 else -2)
        bank.append(('..'+scanline+'..')[2-dx:18-dx])
    car('\n'.join(bank),'r','c','wcr','b')
alphabet=dict(G='3e63606f63633e',A='1c3663637f6363',M='63777f6b636363',E='7f60607c60607f',O='3e63636363633e',V='63636363361c08',R='7e63637e786c63',F='7f60607c606060',I='7e18181818187e',T='7f181818181818',S='3f60603e03037e')
endcard=[0]*43+text('GAME OVER',alphabet,'FF99886')+[0]*53+text('FIRE TO RESET',alphabet,'FF77755')+[0]*42
assert len(endcard)==160
endcard[:32]=[line]*32
endcard[-32:]=[line]*32
def emit():
    assert len(sprites)<=2048 and len(left)==len(right)==160
    out=[]
    def data(label,seq):
        out.append('       EVEN')
        for i in range(0,len(seq),12):
            out.append(f"{(label if i==0 else ''):10} BYTE "+','.join('>%02X'%x for x in seq[i:i+12]))
    for name,n in [('NCHAR',len(tiles)*8),('NSPR',len(sprites)),('FULL',heart),('EMPTY',empty),('ARMED',bolt),('SINGLE',idle)]:
        out.append(f'{name:10} EQU  {n}')
    data('PATS',b''.join(t[:8] for t in tiles))
    data('INKS',b''.join(t[8:] for t in tiles))
    data('SPATS',sprites)
    data('PANEL',hud+[line]*32)
    data('GAMEOVER',endcard)
    data('COAST',left)
    data('GROVE',right)
    data('TARMAC',sum(roads,[]))
    data('CENTRE',centers)
    out.append('       EVEN')
    for i,x in enumerate(indices):out.append(f"{('ROUTE' if i==0 else ''):10} DATA TARMAC+{x}")
    Path('art.inc').write_text('\n'.join(out)+'\n')
if __name__=='__main__':emit()
