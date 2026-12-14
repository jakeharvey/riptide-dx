"""Riptide DX art pack. Pixels 0-7 select a local ramp. Sprite zero is clear."""
import art as base
from pathlib import Path
import math,random
rng=random.Random(24)
# 8 groups of 8 RGB444 words. The same ink positions are used at dusk.
day=[
 '112 234 345 456 89a ffe f43 5a4', # tarmac, paint and verge
 '036 068 09b 0cd 6ee eff dc7 fed', # surf
 '132 153 273 5a4 8c4 ce6 f93 ffd', # tropical foliage
 '153 393 9c3 943 c75 db6 fed 5a4', # fronds, trunks and sand
 '112 247 0ae 5ef fff fe6 fa2 f45', # instruments
 '000 012 146 09d 6ef bcd fff f34', # ice
 '000 201 712 d12 f54 fc2 ffd 589', # ember
 '000 113 236 35c 4af eff fb1 e34'  # carrier
]
night=[
 '101 213 324 435 a6b fbb e26 247',
 '103 215 327 55b f69 fda 946 d77',
 '012 124 136 247 179 4ec f47 ff8',
 '012 146 18a 423 935 b57 d77 247',
 '101 51a d4f 0ff fff ff8 f83 f16',
 '000 102 336 28d 0ff b9e ffe f15',
 '000 201 603 b04 f27 f82 ffa 96c',
 '000 103 215 54d 1cf dff fe4 f14'
]
def palette(src):return bytes.fromhex(''.join('0'+c for line in src for c in line.split()))
def orig(i):
    t=base.tiles[i]
    return [''.join('%X'%((t[y+8]>>4) if t[y]&(128>>x) else t[y+8]&15) for x in range(8)) for y in range(8)]
def plot(w,h,fn):return [''.join(str(fn(x,y)) for x in range(w)) for y in range(h)]
tiles={}
def put(i,group,rows):
    if isinstance(rows,str):rows=rows.split()
    assert len(rows)==8 and all(len(row)==8 for row in rows),(i,rows)
    assert all(c in '01234567' for row in rows for c in row)
    tiles[i]=(group,rows)
def grid(ids,group,rows):
    if isinstance(rows,str):rows=rows.split()
    assert all(len(line)==len(ids[0])*8 for line in rows),[(r,len(r)) for r in rows]
    assert len(rows)==len(ids)*8
    for j,row in enumerate(ids):
        for k,n in enumerate(row):
            put(n,group,[s[k*8:k*8+8] for s in rows[j*8:j*8+8]])
def stamp(i,group,fn):
    data=orig(i)
    put(i,group,plot(8,8,lambda x,y:fn(x,y,data[y][x])))
# HUD. Keep ink zero opaque on all tiles.
for i in [*range(26),*range(110,124)]:
    ramp='04445566' if 1<=i<=10 else '04433322'
    if i in base.mph:ramp='03334444'
    if i in [base.heart,base.idle]:ramp='04777777'
    if i==base.empty:ramp='01111111'
    if i==base.bolt:ramp='04455566'
    if i==base.line:ramp='00023000'
    if i==base.flag:ramp='04444433'
    stamp(i,4,lambda x,y,c:0 if c=='1' else ramp[y])
put(base.heart,4,'00000000 00000000 07707700 74777770 77777770 07777700 00777000 00070000')
# Ocean. Fine foam and bands of reflected light.
for i in [26,27,28,29,30,31,32,33,34,35,63,64,65,69,*range(70,82)]:
    def sea(x,y,c):
        grain=rng.random()
        if c=='4':return 1 if grain>.83 else 0
        if c=='5':return 1 if grain<.17 else 2
        if c=='7':return 4 if grain>.58 else 3
        if c=='F':return 4 if grain<.16 else 5
        if c=='A':return 6
        return 6 if grain<.11 else 7
    stamp(i,1,sea)
for i in [27,69,65]:
    put(i,1,'00000001 00001000 00000000 00112210 01334421 12211000 00000000 00100000' if i!=65 else '10000100 00000000 00000000 00000000 00001223 11234321 22110000 00100000')
grid([[30,31],[33,34]],1,"""
0001112223344555
0000112223334545
0011122223344355
0011222233434555
0111222334345554
0112222334455455
0112223345554544
1122233455454455
1112223345454455
0122223334554454
0112222333455555
0011122233434555
0011122223334554
0001112223344355
0001112223334455
0000111222333455
""")
# Palm grove. Independent highlights on each individual blade.
palm=base.palm
def palm_pixel(x,y):
    c=orig(palm[y//8][x//8])[y%8][x%8]
    if y>24 and c=='A':return 4 if y<28 else 5
    if c=='B':return 5 if (x*3+y*13)%37==0 else 6
    if c in '6A':return 3 if x%2==0 else 4
    if y>13 and 10<=x<=13:return 3 if x%2==0 else 4
    if y in (9,10) and x in (10,12,13):return 3
    if c=='2':return 2
    if y<7:return 1 if y%2 else 2
    return 0 if (y+x//3)%3==0 or x%5==1 else 1
grid(palm,3,plot(24,32,palm_pixel))
put(52,3,'66665227 66522177 66221777 66652777 66552177 66652177 66521777 66217777')
# Verge, guard rail and direction signs
put(48,2,'33333333 33333333 33333333 33333333 33343333 33333333 33333333 33333333')
put(49,2,'33333333 33333333 34334333 32433343 33232433 33323333 33333333 33333333')
put(66,2,'33333333 33733333 37673363 33733673 33233663 33242333 33323333 33333333')
put(54,0,'77145107 77145107 77145107 77145107 77145107 77145107 77145107 77145107')
put(53,0,'77145107 70000007 70455507 70466607 70466607 70111107 77000007 77145107')
for n in [50,51,67,68]:
    stamp(n,2,lambda x,y,c:3 if c=='C' else (1 if x%3==1 else 2) if c=='2' else (4 if (x+y)%3 else 5))
grid(base.board,2,"""
3000000000000003
0777777777777770
0766600666600660
0766000666000660
0760006660006660
0700066600066660
0760006660006660
0766000666000660
0766600666600660
0666666666666660
0000000000000000
3110111111110113
3310333333310333
3310333333310333
3312333333312333
3333333333333333
""")
grid(base.tree,2,"""
3333322221133333
3332244554221333
3324555544442133
3245554442524223
3244442424544213
2454244442224221
2455422244222211
2444424422242211
2422224224221110
1244222222211210
1222242122121110
3122121111111100
3112111111111003
3311100111000033
3331000000000333
3333310000033333
""")
# Use additional IDs to give the enhanced road wheel tracks, painted
# reflector studs and more foliage. Keep every stock tile byte-identical.
def clone(i,group,pixels):
    n=len(base.tiles)
    base.tiles.append(base.tiles[i])
    put(n,group,pixels)
    return n
asphalt=[clone(0,0,plot(8,8,lambda x,y: 3 if (x*7+y*11+offset)%67==0 else 2))
         for offset in (1,7,12,33)]
wear=clone(0,0,'22222222 22222222 22222222 22222222 22222222 22222222 22222222 22222222')
tar=clone(0,0,'22222222 22222222 22222222 22122222 22122222 22222222 22222222 22222222')
for y,r in enumerate(base.roads):
    l=r.index(0)
    for x,c in enumerate(r):
        if c==0:
            r[x]=tar if (x+y)%9==0 else wear if (x-l)%5 in (1,3) else asphalt[(x+3*y)%4]
put(82,0,'22245222 22245222 22245222 22245222 22245222 22245222 22245222 22245222')
# The same band model applies on all 8 phases of a curve.
for i in range(83,110):
    stamp(i,0,lambda x,y,c:{'C':7,'F':5,'8':6,'1':2}[c])
def edge(side,d,ink):
    ids=base.roadedge(side,d,ink)
    if not d:ids=[ids]
    width=8*len(ids[0])
    def paint(x,y):
        k=0 if not d else y//2 if d==1 else 7-y//2
        u=(width-1-x if side else x)-4-k
        if u<-2:return 7
        if u<0:return 1
        if u<8:
            if u in (0,7):return 0
            if u==1:return 5
            if u==6:return 4 if ink=='F' else 1
            return 6 if ink=='8' else 5
        if u<10:return 1
        if u<12:return 4 if u==10 else 5
        return 2
    grid(ids,0,plot(width,len(ids)*8,paint))
for side in (0,1):
    for d in (-1,1,0):edge(side,d,'F')
    edge(side,0,'8')
# Individual roadside details. Orange parasol, sun loungers, and 
# a second species of tree. Each layout has a stock equivalent.
def replacement(old,group,rows):
    return clone(old,group,rows.split())
def alt(row,col,w,h,group,src,right=False):
    arr=base.right if right else base.left
    lines=src.strip().split()
    assert len(lines)==h*8 and all(len(s)==w*8 for s in lines)
    for dy in range(h):
        for dx in range(w):
            ix=(row+dy)*5+col+dx
            arr[ix]=clone(arr[ix],group,[s[dx*8:dx*8+8] for s in lines[dy*8:dy*8+8]])
alt(9,4,1,2,3,"""
66666666
66666666
66533566
65366356
63633636
63643636
65366356
66533566
66645666
66555666
66666666
66666666
66555666
66333666
66666666
66666666
""")
alt(16,1,3,3,2,"""
333333333333333333333333
333333333333222233333333
333333333322445421333333
333333332245554422133333
333333324445444222113333
333222245442244424421333
332454454222224455421133
324554422442124454421133
324442224554221442211133
322422245444222212111333
332122444442422111211333
333124422422422224422133
333124222222122245442133
333122121111122444222133
333311111000122242221133
333331100001111222111333
333333000000011111103333
333333300000000000033333
333333333000000033333333
333333333333333333333333
333333333333333333333333
333333333333333333333333
333333333333333333333333
333333333333333333333333
""",True)
# Secondary flowering bushes
for y in [2,6,11,18,24,29]:
    n=5*y+4
    if base.right[n] in (48,49,66):
        base.right[n]=replacement(base.right[n],2,'33333333 33323333 32444233 24566423 24676421 12566411 31111113 33311333')
# Ice coupe. Strong outline, edge reflections, and split tail lamps.
ice="""
....11111111....
...1566666651...
..156666666651..
.15444666644451.
.15555666655551.
.15666555566651.
.15665222256651.
.15665166156651.
.15666666666651.
.15552222225551.
..152344433251..
..123443333221..
.15134333222151.
6511222222221156
..156666666651..
..145666666541..
..135666666531..
..125666666521..
.11556666665511.
.15655555555651.
.15612222221651.
.15613443321651.
.15512222221551.
.15511111111551.
.15666666666651.
1565555555555651
1512222222222151
.15555555555551.
.17771666617771.
.17771155117771.
..155111111551..
...11......11...
"""
ember="""
.....111111.....
...1124444211...
..124455554421..
..144333333441..
.14665433456641.
.14333455433341.
.14323455432341.
.12321344312321.
.12311133111321.
..143222222341..
..142777711241..
..127771111121..
..121111111121..
.51443333334415.
.71443355333417.
.71443355333417.
6714333553334176
.71423244232417.
6713211111123176
.71317771111317.
6713171111113176
.71421111112417.
.51433333333415.
..143344443341..
..143222222341..
.11111111111111.
.14444444444441.
.15553322335551.
..122711117221..
...111....111...
................
................
"""
van="""
...1111111111...
..155555555551..
.15666333366651.
.14333333333341.
.14334555543341.
.14333333333341.
.11111111111111.
5512444433222155
5513444332221155
.11111111111111.
.14444444444441.
.15555555555551.
..122222222221..
..132111111231..
...11......11...
..122222222221..
1555555555555551
1544444444444431
1433333333333321
1432222222222321
1432222256622321
1432222566222321
1432225662222321
1432256622222321
1432566666662321
1432222256622321
1432222566222321
1432225662222321
1432256622222321
1432256222222321
1432222222222321
1433333333333321
1544444444444431
1555555555555551
1422222222222241
1462626226262641
1422222222222241
1544444444444431
1331111111111331
1421111661111241
1421116666111241
1421166116611241
1421661111661241
1421111661111241
1421116666111241
1421166116611241
1771661111661771
1555555555555551
"""
cars=[]
def vehicle(rows):
    if isinstance(rows,str):rows=rows.split()
    assert len(rows)%16==0 and all(len(r)==16 for r in rows),[r for r in rows if len(r)!=16]
    for i in range(0,len(rows),16):
        cars.append([r[:8] for r in rows[i:i+16]]+[r[8:] for r in rows[i:i+16]])
vehicle(ice)
for direction in (-1,1):
    bank=[]
    for y,row in enumerate(ice.split()):
        dx=direction*(2 if y<3 else 1 if y<10 else 0 if y<21 else -1 if y<29 else -2)
        bank.append(('..'+row+'..')[2-dx:18-dx])
    vehicle(bank)
vehicle(ember)
spinning=list(ember.split())
for i in range(14,22):
    tip='.6' if i%2==0 else '67'
    spinning[i]=tip+spinning[i][2:-2]+tip[::-1]
vehicle(spinning)
vehicle(van)
vehicle([r.replace('6','4') if i<11 else r.replace('6','5') for i,r in enumerate(van.split()[-16:])])
for double in (False,True):
    def shot(x,y):
        delta=min(abs(x-2),abs(x-13)) if double else min(abs(x-7),abs(x-8))
        if y<9 or delta>1:return '.'
        if delta==1:return (3 if double else 4) if y in range(10,14) else '.'
        return (6 if y<13 else 4 if double else 5)
    vehicle(plot(16,16,shot))
for phase in [0,1]:
    def flare(x,y):
        d=math.hypot(x-7.5,y-7.5)+rng.uniform(-2.8,2.8)
        if d>7:return '.'
        if phase and d<2.9:return '.'
        return '66655544332'[int(max(0,d*1.4))]
    vehicle(plot(16,16,flare))
for obj in (ice,ember,van):
    vehicle([''.join('1' if c!='.' else '.' for c in r) for r in obj.split()])
# Headlight spill has a dithered cut-off on dark tarmac. Two cones
# share one hardware sprite, with its bottom edge above the bumper.
def headlights(x,y):
    d=min(abs(x-3),abs(x-12))
    if y<2+d or d>3-y//6:return '.'
    if y<9 and (x+y)%2:return '.'
    if y<10:return 2
    if y<14:return 3 if (x+y)%2==0 else 2
    return 4 if d==0 else 3
vehicle(plot(16,16,headlights))
# Plane 0 carries the low bit on both ECM3 generators.
def pack(rows,plane):
    return bytes(sum(((int(c) >> plane)&1)<<(7-x) for x,c in enumerate(row.replace('.','0'))) for row in rows)
def emit():
    out=[]
    def data(label,seq):
        out.append('       EVEN')
        for i in range(0,len(seq),12):
            out.append(f"{(label if i==0 else ''):10} BYTE "+','.join('>%02X'%x for x in seq[i:i+12]))
    assert len(cars)*32<=2048 and len(tiles)==len(base.tiles)
    out.extend([f'NTILE  EQU {len(tiles)*8}',f'NCAR   EQU {len(cars)*32}',f'NATTR  EQU {len(tiles)}'])
    data('TILES',b''.join(pack(tiles[i][1],p) for p in range(3) for i in range(len(tiles))))
    data('CARS',b''.join(pack(c,p) for p in range(3) for c in cars))
    data('ATTR',[tiles[i][0]<<1 for i in range(len(tiles))])
    data('DAY',palette(day))
    data('NIGHT',palette(night))
    Path('color.inc').write_text('\n'.join(out)+'\n')
    base.emit()
if __name__=='__main__':emit()
