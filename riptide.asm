* RIPTIDE DX / game logic and 9918A renderer, bank zero
       COPY 'header.inc'
VDPST  EQU  >8802
VDPWA  EQU  >8C02
VDPWD  EQU  >8C00
SOUND  EQU  >8400
* Private workspace >8300..831F. State is word aligned except HUD.
FRAME  EQU  >8320
ROAD   EQU  >8322
PAGE   EQU  >8324
TICKS  EQU  >8326
PACE   EQU  >8328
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
PLAY   EQU  >8344
WAVE   EQU  >8346
SIDE   EQU  >8348
GUN    EQU  >834A
BEEP   EQU  >834C
GOTONE EQU  >834E
HOLD   EQU  >8350
HUD    EQU  >8380
       LI   R14,VDPWA
       LI   R15,VDPWD
* Two reads of status 1. Stock aliases VR57 and VR15 to VR1/VR7.
* Keep display blank, select status zero again, restore normal VRs.
       CLR  @DX
       CLR  @DUSK
       CLR  @THELD
       CLR  @PALREQ
       MOVB @VDPST,R0
       LI   R1,PROBE
       LI   R2,12
PROBEL MOVB *R1+,*R14
       DEC  R2
       JNE  PROBEL
       MOVB @VDPST,R0
       MOVB @VDPST,R3
       LI   R1,>008F
       MOVB R1,*R14
       SWPB R1
       MOVB R1,*R14
       ANDI R0,>F000
       CI   R0,>E000
       JNE  CLASSIC
       ANDI R3,>F000
       CI   R3,>E000
       JNE  CLASSIC
       SETO @DX
       BL   @TOINIT
       JMP  SNDINI
PROBE  BYTE >82,>81,0,>B9,>1C,>B9,>1C,>B9,>82,>81,1,>8F
CLASSIC
       LI   R1,REGS
       LI   R2,16
VINIT  MOVB *R1+,*R14
       DEC  R2
       JNE  VINIT
* Graphics II, all three 64-line bands use the same dictionary.
       LI   R5,>4000
BANK   MOV  R5,R0
       LI   R1,PATS
       LI   R2,NCHAR
       BL   @LOAD
       MOV  R5,R0
       AI   R0,>2000
       LI   R1,INKS
       LI   R2,NCHAR
       BL   @LOAD
       AI   R5,>0800
       CI   R5,>5800
       JL   BANK
       LI   R0,>7800
       LI   R1,SPATS
       LI   R2,NSPR
       BL   @LOAD
SNDINI LI   R0,>9F00
       MOVB R0,@SOUND
       LI   R0,>BF00
       MOVB R0,@SOUND
       LI   R0,>DF00
       MOVB R0,@SOUND
       LI   R0,>FF00
       MOVB R0,@SOUND
       LI   R12,>0024
       SBO  3
RESET  LI   R1,FRAME
WIPE   CLR  *R1+
       CI   R1,HUD
       JL   WIPE
       LI   R1,PANEL
       LI   R2,HUD
HCOPY  MOV  *R1+,*R2+
       CI   R2,HUD+64
       JL   HCOPY
       LI   R0,120
       MOV  R0,@PX
       LI   R0,3
       MOV  R0,@HP
       MOV  R0,@PACE
       LI   R0,18
       MOV  R0,@VY
       LI   R0,36
       MOV  R0,@SIDE
       LI   R0,>5800
       MOV  R0,@PAGE
       BL   @DRIVE
       BL   @FLEET
       BL   @PAINT
       BL   @SPRITE
       MOVB @VDPST,R0
       LI   R0,>C281
       MOVB R0,*R14
       SWPB R0
       MOVB R0,*R14
* Display next fully committed name table on the next retrace.
SYNC   MOVB @VDPST,R0
       JLT  FLIP
       JMP  SYNC
FLIP   MOV  @PAGE,R0
       SRL  R0,10
       ANDI R0,7
       SWPB R0
       MOVB R0,*R14
       LI   R0,>8200
       MOVB R0,*R14
       BL   @SPRITE
       INC  @FRAME
       BL   @INPUT
       MOV  @HP,R0
       JNE  ALIVE
       MOV  @KEYS,R0
       ANDI R0,1
       JEQ  FREE
       MOV  @HOLD,R0
       JEQ  SYNC
       JMP  RESET
FREE   SETO @HOLD
       JMP  SYNC
ALIVE  BL   @DRIVE
       BL   @FLEET
       BL   @ACTION
       BL   @AUDIO
       DEC  @TICKS
       JGT  SYNC
       MOV  @PACE,@TICKS
       DEC  @ROAD
       SZC  @ALLHI,@ROAD
       LI   R0,>0400
       XOR  @PAGE,R0
       MOV  R0,@PAGE
       BL   @PAINT
       MOV  @HP,R0
       JNE  SYNC
       MOV  @PAGE,R0
       AI   R0,320
       LI   R1,GAMEOVER
       LI   R2,160
       BL   @LOAD
       JMP  SYNC
ALLHI  DATA >FFC0
REGS   BYTE >82,>81,>02,>80,6,>82,>FF,>83
       BYTE 3,>84,>36,>85,7,>86,1,>87
LOAD   SWPB R0
       MOVB R0,*R14
       SWPB R0
       MOVB R0,*R14
LOADLP MOVB *R1+,*R15
       DEC  R2
       JNE  LOADLP
       RT
* R1/R2 walk the shore strips. R3 addresses a 64-row curve map.
* A whole line goes to the VDP in a single burst, no VRAM reads.
PAINT  MOV  R11,R10
       MOV  @PAGE,R0
       LI   R1,HUD
       SWPB R0
       MOVB R0,*R14
       SWPB R0
       MOVB R0,*R14
       LI   R2,4
HWRITE MOVB *R1+,*R15
       MOVB *R1+,*R15
       MOVB *R1+,*R15
       MOVB *R1+,*R15
       MOVB *R1+,*R15
       MOVB *R1+,*R15
       MOVB *R1+,*R15
       MOVB *R1+,*R15
       MOVB *R1+,*R15
       MOVB *R1+,*R15
       MOVB *R1+,*R15
       MOVB *R1+,*R15
       MOVB *R1+,*R15
       MOVB *R1+,*R15
       MOVB *R1+,*R15
       MOVB *R1+,*R15
       DEC  R2
       JNE  HWRITE
       MOV  @ROAD,R3
       MOV  R3,R1
       ANDI R1,31
       MOV  R1,R2
       SLA  R1,2
       A    R2,R1
       AI   R1,COAST
       MOV  R1,R2
       AI   R2,GROVE-COAST
       SLA  R3,1
       AI   R3,ROUTE
       LI   R5,22
ROW    MOV  *R3+,R4
       MOVB *R1+,*R15
       MOVB *R1+,*R15
       MOVB *R1+,*R15
       MOVB *R1+,*R15
       MOVB *R1+,*R15
       MOVB *R4+,*R15
       MOVB *R4+,*R15
       MOVB *R4+,*R15
       MOVB *R4+,*R15
       MOVB *R4+,*R15
       MOVB *R4+,*R15
       MOVB *R4+,*R15
       MOVB *R4+,*R15
       MOVB *R4+,*R15
       MOVB *R4+,*R15
       MOVB *R4+,*R15
       MOVB *R4+,*R15
       MOVB *R4+,*R15
       MOVB *R4+,*R15
       MOVB *R4+,*R15
       MOVB *R4+,*R15
       MOVB *R4+,*R15
       MOVB *R4+,*R15
       MOVB *R4+,*R15
       MOVB *R4+,*R15
       MOVB *R4+,*R15
       MOVB *R4+,*R15
       MOVB *R2+,*R15
       MOVB *R2+,*R15
       MOVB *R2+,*R15
       MOVB *R2+,*R15
       MOVB *R2+,*R15
       CI   R1,COAST+160
       JL   NOROLL
       LI   R1,COAST
       LI   R2,GROVE
NOROLL CI   R3,ROUTE+128
       JL   NEXT
       LI   R3,ROUTE
NEXT   DEC  R5
       JNE  ROW
       B    *R10
* Select keyboard columns by CRU. Joystick bits are active low.
READ   LI   R12,>0024
       LDCR R0,3
       LI   R12,6
       STCR R1,8
       INV  R1
       SRL  R1,8
       RT
INPUT  MOV  R11,R10
       LI   R0,>0600
       BL   @READ
       ANDI R1,31
       MOV  R1,R3
       CLR  R0
       BL   @READ
       ANDI R1,2
       SRL  R1,1
       SOC  R1,R3
       LI   R0,>0100
       BL   @READ
       MOV  R1,R2
       ANDI R1,32
       SRL  R1,4
       SOC  R1,R3
       ANDI R2,128
       SRL  R2,4
       SOC  R2,R3
       LI   R0,>0200
       BL   @READ
       ANDI R1,96
       MOV  R1,R2
       ANDI R2,32
       SRL  R2,3
       SOC  R2,R3
       ANDI R1,64
       SRL  R1,2
       SOC  R1,R3
       MOV  @DX,R0
       JEQ  GOTKEY
       LI   R0,>0400
       BL   @READ
       ANDI R1,64
       JEQ  LATCH
       MOV  @THELD,R2
       JNE  LATCH
       INV  @DUSK
       SETO @PALREQ
LATCH  MOV  R1,@THELD
GOTKEY MOV  R3,@KEYS
       SOC  R3,@PLAY
       B    *R10
* Steer and clamp against the moving shoulders, 2 px per frame.
DRIVE  LI   R0,3
       LI   R1,>0205
       MOV  @KEYS,R2
       ANDI R2,16
       JEQ  CHECKX
       DEC  R0
       LI   R1,>0301
CHECKX MOV  @KEYS,R2
       ANDI R2,8
       JEQ  SPEED
       LI   R0,5
       LI   R1,>0109
SPEED  MOV  R0,@PACE
       MOVB R1,@HUD+23
       SWPB R1
       MOVB R1,@HUD+24
       MOV  @ROAD,R1
       AI   R1,18
       ANDI R1,63
       CLR  R2
       MOVB @CENTRE(R1),R2
       SRL  R2,8
       MOV  @PLAY,R0
       JEQ  SETX
       MOV  @PX,R3
       MOV  @KEYS,R1
       ANDI R1,2
       JEQ  RIGHT
       DECT R3
RIGHT  MOV  @KEYS,R1
       ANDI R1,4
       JEQ  BOUNDS
       INCT R3
BOUNDS AI   R2,-45
       C    R3,R2
       JLT  SETX
       AI   R2,90
       C    R3,R2
       JGT  SETX
       MOV  R3,R2
SETX   MOV  R2,@PX
       RT
* Manta shadows a lane, then cuts in. The van follows the inside bend.
FLEET  MOV  @VY,R1
       SRL  R1,3
       A    @ROAD,R1
       ANDI R1,63
       CLR  R2
       MOVB @CENTRE(R1),R2
       SRL  R2,8
       S    @SIDE,R2
       MOV  R2,@VX
       MOV  @PLAY,R0
       JNE  HUNT
       MOV  @FRAME,R0
       SRL  R0,2
       ANDI R0,63
       CLR  R1
       MOV  R0,R2
       MOVB @CENTRE(R2),R1
       SRL  R1,8
       AI   R1,-36
       MOV  R1,@EY
       JMP  TRACK
HUNT   MOV  @SUPPLY,R0
       JNE  RETURN
       MOV  @BOOM,R0
       JNE  RETURN
       MOV  @FRAME,R0
       ANDI R0,1
       JNE  SWERVE
       INC  @EY
SWERVE MOV  @EY,R0
       CI   R0,105
       JLT  TRACK
       CI   R0,153
       JGT  PASS
       MOV  @PX,R0
       C    R0,@EX
       JEQ  RETURN
       JLT  LEFT
       INC  @EX
       RT
LEFT   DEC  @EX
RETURN RT
PASS   CI   R0,191
       JLT  RETURN
       JMP  RESPAWN
TRACK  MOV  @EY,R1
       SRL  R1,3
       A    @ROAD,R1
       ANDI R1,63
       CLR  R0
       MOVB @CENTRE(R1),R0
       SRL  R0,8
       A    @SIDE,R0
       MOV  R0,@EX
       RT
RESPAWN
       LI   R0,68
       MOV  R0,@EY
       NEG  @SIDE
       CLR  @SUPPLY
       LI   R0,18
       MOV  R0,@VY
       JMP  FLEET
* Shot and collision state. Only one rival is active at a time.
ACTION MOV  R11,R10
       MOV  @BLINK,R0
       JEQ  TIMER
       DEC  @BLINK
TIMER  MOV  @POWER,R0
       JEQ  TEST
       DEC  @POWER
       JNE  TEST
       LI   R0,SINGLE*256
       MOVB R0,@HUD+10
TEST   MOV  @SUPPLY,R0
       JEQ  BATTLE
       B    @PICKUP
BATTLE MOV  @BOOM,R0
       JEQ  SHOOT
       DEC  @BOOM
       JNE  DONE
       MOV  @GOTONE,R0
       JEQ  AGAIN
       CLR  @GOTONE
       MOV  @WAVE,R0
       ANDI R0,1
       JEQ  AGAIN
       INC  @SUPPLY
       JMP  DONE
AGAIN  BL   @RESPAWN
       JMP  DONE
SHOOT  MOV  @BY,R1
       JNE  FLY
       MOV  @KEYS,R0
       ANDI R0,1
       JEQ  CONTACT
       MOV  @PX,@BX
       LI   R1,139
       LI   R0,9
       MOV  R0,@GUN
       JMP  HIT
FLY    AI   R1,-5
       CI   R1,17
       JHE  HIT
       CLR  @BY
       JMP  CONTACT
HIT    MOV  R1,@BY
       S    @EY,R1
       CI   R1,-5
       JLT  CONTACT
       CI   R1,29
       JGT  CONTACT
       MOV  @BX,R1
       S    @EX,R1
       ABS  R1
       MOV  @POWER,R0
       JEQ  NORMAL
       AI   R1,-5
NORMAL CI   R1,7
       JGT  CONTACT
       BL   @POINTS
       SETO @GOTONE
       INC  @WAVE
       LI   R0,18
       MOV  R0,@BOOM
       CLR  @BY
       JMP  DONE
CONTACT
       MOV  @EY,R1
       CI   R1,121
       JLT  DONE
       CI   R1,176
       JGT  DONE
       MOV  @BLINK,R0
       JNE  DONE
       MOV  @EX,R1
       S    @PX,R1
       ABS  R1
       CI   R1,15
       JGT  DONE
       LI   R0,75
       MOV  R0,@BLINK
       LI   R0,14
       MOV  R0,@BOOM
       CLR  @BY
       MOV  @HP,R1
       LI   R0,EMPTY*256
       MOVB R0,@HUD+11(R1)
       DEC  @HP
       JNE  DONE
       CLR  @HUD+24
       CLR  @HUD+26
       CLR  @HUD+28
       CLR  @HUD+22
       CLR  @TICKS
DONE   B    *R10
* The first and every other interception releases the blue carrier.
PICKUP INC  @VY
       MOV  @VY,R1
       CI   R1,100
       JLT  DONE
       CI   R1,176
       JHE  AGAIN
       CI   R1,157
       JGT  DONE
       MOV  @VX,R2
       S    @PX,R2
       ABS  R2
       CI   R2,12
       JGT  DONE
       LI   R0,480
       MOV  R0,@POWER
       LI   R0,ARMED*256
       MOVB R0,@HUD+10
       LI   R0,30
       MOV  R0,@BEEP
       MOV  @HP,R1
       CI   R1,3
       JHE  BONUS
       INC  @HP
       LI   R0,FULL*256
       MOVB R0,@HUD+12(R1)
BONUS  BL   @POINTS
       BL   @POINTS
       B    @AGAIN
* Carry the score directly in the tile bytes. Each award is 100.
POINTS LI   R1,HUD+19
       LI   R2,>0100
CARRY  AB   R2,*R1
       CB   *R1,@TEN
       JNE  PDONE
       MOVB R2,*R1
       DEC  R1
       CI   R1,HUD+17
       JHE  CARRY
PDONE  RT
TEN    BYTE 11,0
* SN76489: quiet throttle-dependent pulse, swept shot, crash noise
* and a rising three-note resupply signal. Silence on loss.
AUDIO  MOV  @HP,R0
       JNE  MOTOR
       LI   R1,MUTE
       LI   R2,4
       JMP  NOTES
MOTOR  MOV  @PACE,R0
       SLA  R0,1
       MOV  R0,R2
       MOV  @ENGINE(R2),R1
       MOV  @FRAME,R2
       ANDI R2,4
       JEQ  REV
       AI   R1,>0701
REV    MOVB R1,@SOUND
       SWPB R1
       MOVB R1,@SOUND
       LI   R0,>9E00
       MOVB R0,@SOUND
       MOV  @BOOM,R0
       JEQ  QUIET
       CI   R0,14
       JLT  FADE
       LI   R0,>E600
       MOVB R0,@SOUND
       LI   R0,>F500
       JMP  NOISE
FADE   SRL  R0,1
       NEG  R0
       AI   R0,>FF
       SWPB R0
       JMP  NOISE
QUIET  LI   R0,>FF00
NOISE  MOVB R0,@SOUND
       MOV  @BEEP,R0
       JEQ  LASER
       DEC  @BEEP
       SRL  R0,3
       SLA  R0,1
       MOV  R0,R2
       MOV  @CHIME(R2),R1
       JMP  TONE
LASER  MOV  @GUN,R0
       JEQ  HUSH
       DEC  @GUN
       NEG  R0
       AI   R0,>A70D
       MOV  R0,R1
TONE   MOVB R1,@SOUND
       SWPB R1
       MOVB R1,@SOUND
       LI   R0,>B700
       MOVB R0,@SOUND
       RT
HUSH   LI   R0,>BF00
       MOVB R0,@SOUND
       RT
NOTES  MOVB *R1+,@SOUND
       DEC  R2
       JNE  NOTES
       RT
ENGINE DATA 0,0,>8521,>842D,0,>823C
CHIME  DATA >AA06,>AF08,>AA0A,>A60D
MUTE   BYTE >9F,>BF,>DF,>FF
* Each DRAW call emits a pair of 16x16 sprites, front half first.
* R1=x, R2=y, R3=pattern/color. Preserve the scanline budget by
* dropping accent planes when another car draws alongside.
DRAW   DEC  R2
       MOVB @>8305,*R15
       MOVB @>8303,*R15
       MOVB R3,*R15
       MOVB @>8307,*R15
       AI   R2,16
       AI   R3,>0400
       MOVB @>8305,*R15
       MOVB @>8303,*R15
       MOVB R3,*R15
       MOVB @>8307,*R15
       AI   R2,-15
       RT
ONE    MOVB @>8305,*R15
       MOVB @>8303,*R15
       MOVB R3,*R15
       MOVB @>8307,*R15
       RT
SPRITE MOV  @DX,R0
       JEQ  SAT9918
       B    @TODRAW
SAT9918 MOV  R11,R10
       LI   R0,>005B
       MOVB R0,*R14
       SWPB R0
       MOVB R0,*R14
       MOV  @HP,R0
       JNE  LIVING
       B    @STOP
LIVING MOV  @BLINK,R0
       ANDI R0,4
       JNE  OTHERS
       MOV  @PX,R1
       LI   R2,148
       CLR  R4
       MOV  @KEYS,R0
       ANDI R0,6
       JEQ  STRAIT
       CI   R0,2
       JNE  LEANR
       LI   R4,>7400
       JMP  STRAIT
LEANR  LI   R4,>9400
STRAIT MOV  @SUPPLY,R0
       JNE  VANPOS
       MOV  @EY,R0
       AI   R0,1
       JMP  OVER
VANPOS MOV  @VY,R0
       AI   R0,16
OVER   CI   R0,117
       JHE  BASE
       LI   R3,>0008
       A    R4,R3
       BL   @DRAW
       LI   R3,>0807
       A    R4,R3
       BL   @DRAW
BASE   LI   R3,>100F
       A    R4,R3
       BL   @DRAW
       LI   R3,>1804
       A    R4,R3
       BL   @DRAW
OTHERS MOV  @VX,R1
       MOV  @VY,R2
       DEC  R2
       CI   R2,132
       JHE  CAB
       LI   R3,>700B
       BL   @ONE
CAB    LI   R3,>600F
       BL   @ONE
       LI   R3,>6404
       BL   @ONE
       AI   R2,17
       CI   R2,117
       JHE  VBASE
       LI   R3,>300B
       BL   @DRAW
VBASE  LI   R3,>380F
       BL   @DRAW
       LI   R3,>4004
       BL   @DRAW
       MOV  @SUPPLY,R0
       JNE  STOP
       MOV  @EX,R1
       MOV  @EY,R2
       MOV  @BOOM,R0
       JNE  BURST
       LI   R3,>200B
       MOV  @FRAME,R0
       ANDI R0,4
       JEQ  TEETH
       LI   R3,>680B
TEETH  BL   @DRAW
       LI   R3,>2808
       BL   @DRAW
       CI   R2,117
       JHE  BOLT
       LI   R3,>5801
       BL   @DRAW
BOLT   MOV  @BY,R2
       JEQ  STOP
       AI   R2,-9
       MOV  @BX,R1
       LI   R3,>500B
       MOV  @POWER,R0
       JEQ  FIRE
       LI   R3,>5407
FIRE   DEC  R2
       MOVB @>8305,*R15
       MOVB @>8303,*R15
       MOVB R3,*R15
       MOVB @>8307,*R15
       JMP  STOP
BURST  AI   R2,7
       ANDI R0,2
       JEQ  EVENFX
       INC  R1
       INCT R2
EVENFX LI   R3,>480B
       MOVB @>8305,*R15
       MOVB @>8303,*R15
       MOVB R3,*R15
       MOVB @>8307,*R15
       LI   R3,>4C08
       INC  R2
       JMP  FIRE
STOP   LI   R0,>D000
       MOVB R0,*R15
       B    *R10
       COPY 'art.inc'
       END
