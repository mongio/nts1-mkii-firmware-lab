/* 6.6 state in ITCM alignment gaps, cleared at boot with the ITCM image and
   checked by build.py. The gaps follow unconditional branches and are never
   executed. One writer per byte: MIDI runs at priority 254 and may preempt
   the panel, so flags shared by both are whole bytes, never bitfields. */
typedef unsigned short U16;
typedef struct {
 u32 last,busy;u8 blocks,strikes,load,notice;   /* 0x5898 */
 u32 code0;
 u32 fx[3];                                     /* 0x58a8 */
 u32 code1;
 u8 shed,pc,mod,range;U16 rpn,phase;            /* 0x58b8 */
 u8 hold,deferred,local,legato;
 u32 code2[9];
 u8 egTurn,fast;                                /* 0x58e8 */
} Ext;
_Static_assert(__builtin_offsetof(Ext,fx)==16 && __builtin_offsetof(Ext,shed)==32 &&
               __builtin_offsetof(Ext,egTurn)==80,"ITCM gaps");
#define X (*(volatile Ext*)0x5898)
