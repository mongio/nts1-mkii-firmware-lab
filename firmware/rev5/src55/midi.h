/* RX enters from the existing Short Message dispatch in ITCM.
   Reply via Korg packet writer, output mask 2. Never write flash here. */
#define LIVE ((volatile u32*)0x2400f6e0)
#define EDITOR ((volatile u32*)0x200043b0)
ENTRY void reply5(u32 id,u32 value){
 u8 msg[6]={0xb0|(B(0x240001c7)&15),111,id,0xb0|(B(0x240001c7)&15),112,value&127};
 ((void(*)(u8*,u32,u32))0x5a9d)(msg,6,2);
}
#include "probe.h"
ENTRY void receive5(u32 cc,u32 v){
 if(v>127)return;
 if(cc==105){
  if(v==77){reply5(77,55);return;}
  if(v==78){reply5(78,R.page);return;}
  if(v==105){u32 j=S.job;reply5(v,j&128?j&127:j?7:118);return;}
  if(v>=38 && v<=104){u32 j=S.job;if(j && j<128){reply5(v,117);return;}S.job=v;reply5(v,7);return;}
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
 if(R.page<2 || R.page>3 || S.pending)return;
 if(cc==104){S.pad=(v>=64 && v<102)?v:0;return;}
 if(cc!=106 || S.pad<64 || S.pad>=102)return;
 u32 field=S.pad-64,i=field>>2;
 S.pad=0;
 if((field>=35)!=(R.page==3))return;
 if(field>=32){
  volatile Settings *s=CFG;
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
TAIL void cc_hook(void){
 __asm volatile("add.w r0,r4,#96\n mov r1,r7\n bl receive5\n add sp,#4\n pop.w {r4-r11,pc}");
}
