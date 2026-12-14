* Bank one. Extended Color Mode 3 on tiles and sprites.
       COPY 'header.inc'
       B    @INIT
       B    @FRAME18
TICKS  EQU  >8326
FRAME  EQU  >8320
KEYS   EQU  >832A
PX     EQU  >832C
EX     EQU  >832E
EY     EQU  >8330
VX     EQU  >8332
VY     EQU  >8334
BX     EQU  >8336
BY     EQU  >8338
HP     EQU  >833A
BLINK  EQU  >833C
POWER  EQU  >833E
BOOM   EQU  >8340
SUPPLY EQU  >8342
* VR0=0 Graphics I, VR3=>80 attributes, VR6=5 sprites >2800.
* VR49=>33 ECM3 with conventional Y origin. Keep a 4-sprite limit.
REGS   BYTE 0,>80,>82,>81,6,>82,>80,>83,0,>84,>36,>85,5,>86,0,>87
       BYTE 0,>98,0,>9B,0,>9C,0,>9D,4,>9E,0,>9F,0,>AF,1,>B0
       BYTE >33,>B1,0,>B2,32,>B3
INIT   MOV  R11,R10
       LI   R1,REGS
       LI   R2,INIT-REGS
REG    MOVB *R1+,*R14
       DEC  R2
       JNE  REG
       LI   R0,>4000
       LI   R1,TILES
       LI   R4,NTILE
       BL   @PLANES
       LI   R0,>6800
       LI   R1,CARS
       LI   R4,NCAR
       BL   @PLANES
       LI   R0,>6000
       LI   R1,ATTR
       LI   R2,NATTR
       BL   @BLOCK
       B    @PALET
PLANES MOV  R11,R9
       LI   R5,3
PLOOP  MOV  R4,R2
       BL   @BLOCK
       AI   R0,>0800
       DEC  R5
       JNE  PLOOP
       B    *R9
BLOCK  SWPB R0
       MOVB R0,*R14
       SWPB R0
       MOVB R0,*R14
BLP    MOVB *R1+,*R15
       DEC  R2
       JNE  BLP
       RT
* One RGB444 palette upload per switch. VR47 auto-increment
* ends at entry 63. Explicitly restore the VRAM data port too.
PALET  CLR  @PALREQ
       LI   R1,DAY
       MOV  @DUSK,R0
       JEQ  CHOOSE
       LI   R1,NIGHT
CHOOSE LI   R0,>C0AF
       MOVB R0,*R14
       SWPB R0
       MOVB R0,*R14
       LI   R2,16
PLP    MOVB *R1+,*R15
       MOVB *R1+,*R15
       MOVB *R1+,*R15
       MOVB *R1+,*R15
       MOVB *R1+,*R15
       MOVB *R1+,*R15
       MOVB *R1+,*R15
       MOVB *R1+,*R15
       DEC  R2
       JNE  PLP
       LI   R0,>00AF
       MOVB R0,*R14
       SWPB R0
       MOVB R0,*R14
       B    @BACK
* R1 X, R2 hardware Y, R3 pattern number / palette.
PAIR   MOV  R11,R9
       BL   @ONE
       AI   R2,16
       AI   R3,>0400
       MOV  R9,R11
ONE    MOVB @>8305,*R15
       MOVB @>8303,*R15
       MOVB R3,*R15
       MOVB @>8307,*R15
       RT
FRAME18
       MOV  R11,R10
       LI   R0,>005B
       MOVB R0,*R14
       SWPB R0
       MOVB R0,*R14
       MOV  @HP,R0
       JNE  PLAYER
       B    @ENDSP
PLAYER MOV  @BLINK,R0
       ANDI R0,4
       JNE  VAN
       MOV  @PX,R1
       LI   R2,147
       LI   R3,>000A
       MOV  @KEYS,R0
       ANDI R0,6
       JEQ  CAR
       LI   R3,>080A
       CI   R0,2
       JEQ  CAR
       LI   R3,>100A
CAR    BL   @PAIR
VAN    MOV  @VX,R1
       MOV  @VY,R2
       DEC  R2
       LI   R3,>280E
       BL   @PAIR
       AI   R2,16
       LI   R3,>300E
       MOV  @FRAME,R0
       ANDI R0,8
       JEQ  RAMP
       LI   R3,>340E
RAMP   BL   @ONE
       MOV  @SUPPLY,R0
       JNE  SHADOW
       MOV  @EX,R1
       MOV  @EY,R2
       DEC  R2
       MOV  @BOOM,R0
       JNE  BURST
       LI   R3,>180C
       MOV  @FRAME,R0
       ANDI R0,4
       JEQ  TEETH
       LI   R3,>200C
TEETH  BL   @PAIR
       MOV  @BY,R2
       JEQ  SHADOW
       AI   R2,-10
       MOV  @BX,R1
       LI   R3,>380C
       MOV  @POWER,R0
       JEQ  FIRE
       LI   R3,>3C0A
       JMP  FIRE
BURST  AI   R2,8
       ANDI R0,2
       SLA  R0,9
       LI   R3,>400C
       A    R0,R3
FIRE   BL   @ONE
* Dark silhouettes are lower priority than every vehicle.
SHADOW MOV  @BLINK,R0
       ANDI R0,4
       JNE  SVAN
       MOV  @PX,R1
       INCT R1
       LI   R2,148
       LI   R3,>4800
       BL   @PAIR
SVAN   MOV  @VX,R1
       INCT R1
       MOV  @VY,R2
       LI   R3,>5800
       BL   @PAIR
       AI   R2,16
       LI   R3,>6000
       BL   @ONE
       MOV  @SUPPLY,R0
       JNE  LAMPS
       MOV  @BOOM,R0
       JNE  LAMPS
       MOV  @EX,R1
       INCT R1
       MOV  @EY,R2
       LI   R3,>5000
       BL   @PAIR
LAMPS  MOV  @DUSK,R0
       JEQ  ENDSP
       MOV  @BLINK,R0
       ANDI R0,4
       JNE  ENDSP
       MOV  @PX,R1
       LI   R2,131
       LI   R3,>640A
       BL   @ONE
ENDSP  LI   R0,>D000
       MOVB R0,*R15
       MOV  @PALREQ,R0
       JEQ  NEXT
* Full palette upload runs while the offscreen map is idle.
       MOV  @HP,R0
       JEQ  SWAP
       MOV  @TICKS,R0
       CI   R0,1
       JLT  OUT
       JEQ  OUT
SWAP   B    @PALET
* Shallow water shimmers on an independent 32-frame cycle.
NEXT   MOV  @FRAME,R1
       ANDI R1,7
       JNE  OUT
       MOV  @FRAME,R1
       SRL  R1,2
       ANDI R1,6
       MOV  @DUSK,R0
       JEQ  GLINT
       AI   R1,8
GLINT  LI   R0,>8CAF
       MOVB R0,*R14
       SWPB R0
       MOVB R0,*R14
       MOV  @WAVES(R1),R0
       MOVB R0,*R15
       SWPB R0
       MOVB R0,*R15
OUT    B    @BACK
WAVES  DATA >06EE,>09FF,>06EE,>04DE,>0F69,>0FA9,>0F69,>0C59
       COPY 'color.inc'
       END
