* Non-inverted 378 banks. Entry vectors are at identical addresses
* in both banks. Only the branch targets belong to the other bank.
       AORG >6000
       DATA >AA01,0,0,LIST,0,0,0,0
LIST   DATA 0,START
       BYTE 10
       TEXT 'RIPTIDE DX'
       EVEN
START  LIMI 0
       LWPI >8300
       CLR  @>6000
       B    @>6060
TOINIT CLR  @>6002
       B    @>6060
TODRAW CLR  @>6002
       B    @>6064
BACK   CLR  @>6000
       B    *R10
DX     EQU  >83C0
DUSK   EQU  >83C2
THELD  EQU  >83C4
PALREQ EQU  >83C6
       AORG >6060
