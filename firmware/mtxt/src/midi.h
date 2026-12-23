/* MTX operations arrive through the USB SysEx decoder.
   Reply via Korg packet writer, output mask 2. Never write flash here. */
#define LIVE ((volatile u32*)0x2400f6e0)
#define EDITOR ((volatile u32*)0x200043b0)
#include "sysex.h"
#include "presets.h"
/* Slot selection with explicit preamble. Never issue writes without a selected slot.
   536 bytes use 76 groups of 7 plus 4 bytes, 613 MIDI-safe values. */
static u32 link58(u32 op,u32 v){
 if(op==1 && v==85){
  reply5(v,S.job?9:W.tag==LINK58?W.state:12);return 1;
 }
 /* Allow only reads while playing or touching controls. The storage
    task still serializes flash access.  */
 if(S.job)return 0;
 if(op==1 && W.tag==LINK58 && !W.state && W.mode==65 && v>=90 && v<=121)goto snapshot;
 if((BUS&3)||R.page>=5||S.pending>=10)return 0;
 if((R.page||S.pending)&&!(op==0&&(v==119||v==120||(v<32&&W.tag==0x5a39)))&&
    !(op==1&&(v==87||v==80)))return 0;
 if(op==0){
  if(v==119){W.tag=0x5a38;return 1;}
  if(v==120&&W.tag==0x5a38){W.tag=0x5a39;return 1;}
  if(v<32&&W.tag==0x5a39){
   W.slot=v;W.tag=LINK58;W.pos=0;W.mode=0;W.state=12;return 1;
  }
  if(W.tag==LINK58||W.tag==0x5a38||W.tag==0x5a39)W.tag=0;
  return 1;
 }
 if(W.tag!=LINK58||W.slot>=32)return 0;
 if(op==1&&v==87){reply5(v,W.mode==0?W.slot:127);return 1;}
 if(op==1&&v>=80&&v<=84){
  if(v==83&&W.mode==0){W.mode=63;W.pos=0;reply5(v,8);return 1;}
  if(v==83||(v==84?(W.mode!=63||W.pos!=613):W.mode!=0)){
   reply5(v,12);return 1;
  }
  W.mode=v==84?68:65+v-80;W.state=9;S.job=W.mode;
  reply5(v,9);return 1;
 }
 snapshot:;
 u32 n=W.pos;
 if(op==1&&v==86){reply5(v,n&127);return 1;}
 if(n>=613)return 0;
 u32 a=n/8*7,j=n%8;
 volatile u8 *raw=(volatile u8*)&W.data;
 if(op==1&&v==90+n%32&&W.mode==65&&!W.state){
  u32 x=0;
  if(j)x=raw[a+j-1]&127;
  else for(u32 k=0;k<7&&a+k<536;k++)x|=(raw[a+k]>>7)<<k;
  W.pos=n+1;reply5(v,x);return 1;
 }
 if(op==2&&W.mode==63){
  if(j)raw[a+j-1]=(raw[a+j-1]&128)|v;
  else for(u32 k=0;k<7&&a+k<536;k++)raw[a+k]=((v>>k)&1)<<7;
  W.pos=n+1;return 1;
 }
 return 0;
}
ENTRY void receive5(u32 op,u32 v){
 if(v>127)return;
 /* Live reads leave the EG double-click window open. */
 if(S.pending==EG_WAIT && (op!=1 || v>=79))S.pending=0;

 u32 field;
 /* Explicit storage and sequencer transactions take priority over screen refresh. */
 if(op==1&&v==73){reply5(v,GD.mode|(GD.curve<<2));return;}
 if(op==1&&v==74){reply5(v,GD.time);return;}
 if(op==1&&v==75){reply5(75,X.hold|(legato63()<<1));return;}

 if(op==1&&v==76){reply5(v,X.load);return;}
 if(op==1&&v==72){u32 x=X.shed;X.shed=0;reply5(v,x);return;}

 if(S.pending>=32 && S.pending<93)S.pending=0;
 if(op==1 && v==79){
  reply5(v,(S.job||(BUS&3)||R.page>=5||S.pending)?2:B(0x2400f725)?1:61);
  return;
 }
 if(op>=48 && op<86){
  if(S.job||(BUS&3)||R.page>=5||S.pending)return;
  field=op-48;goto apply;
 }
 if(link58(op,v))return;
 if(op==1){
  if(v==77){reply5(77,66);return;}
  if(v==78){reply5(78,R.page);return;}
  if(v>=32 && v<=37){
   volatile Settings *s=v<35?&R.arp:&R.seq;
   reply5(v,v==32||v==35?s->swing:v==33||v==36?s->amount:s->mode);return;
  }
  if(v<32){
   u32 word=LIVE[v>>2];
   reply5(v,v%4?word>>(8*(v%4)):word&15);
  }
  return;
 }
 return;
apply:;
 u32 i=field>>2;
 if(field<32 && B(0x2400f725))return;
 if(field>=32){
  volatile Settings *s=field<35?&R.arp:&R.seq;
  switch((field-32)%3){
  case 0: if(v<=25)s->swing=v;break;
  case 1: if(v<=(s->mode==5?100:3))s->amount=v;break;
  case 2: if(v<=5){if((s->mode==5)!=(v==5))s->amount=0;s->mode=v;}break;
  }
  return;
 }
 switch(field&3){
 case 0:
  if(v==2)CALL(0x1fbec,i);
  else if(v==1)CALL(0x1fc08,i,(LIVE[i]>>8)&127);
  else return;
  break;
 case 1: CALL(0x1fc08,i,v);break;
 case 2: if(!v)return;CALL(0x1fc2c,i,v);break;
 case 3: if(!v || v>100)return;CALL(0x1fc40,i,v);break;
 }
 EDITOR[i]=LIVE[i];
 B(0x20004495)|=1;
}
/* Only previously unmapped CCs reach this ITCM dispatch. Continue the
   original 6/7, 38/39 and 96+ paths with the original registers. */
ENTRY void live63(u32 op,u32 value){
 if(value>127)return;
 if(op==1)X.mod=value;
 else if(op==6){
  /* RPN 0/0. Whole semitones, a zero state means 2. */
  if(X.rpn==0x7f7f)X.range=(value>24?24:value)^2;
 }else if(op==5)GD.time=value;
 else if(op==65)GD.mode=value>=64;
 else if(op==64){
  if(value<64 || (!RUN && !B(0x2400f725)))hold63(value>=64);
 }else if(op==68)X.legato=1+(value>=64);
}
TAIL void unmapped63(void){
 __asm volatile(
 "cmp r2,#95\n bhi 1f\n cmp r4,#38\n beq 2f\n cmp r4,#39\n beq 4f\n"
 "mov r0,r4\n mov r1,r7\n bl live63\n cmp r4,#38\n blo 3f\n ldr pc,=0x664b\n"
 "1: ldr pc,=0x6655\n 2: ldr pc,=0x6ae1\n 3: ldr pc,=0x6731\n 4: ldr pc,=0x66fb\n .ltorg");
}
