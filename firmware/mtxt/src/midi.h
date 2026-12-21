/* RX enters from the existing Short Message dispatch in ITCM.
   Reply via Korg packet writer, output mask 2. Never write flash here. */
#define LIVE ((volatile u32*)0x2400f6e0)
#define EDITOR ((volatile u32*)0x200043b0)
ENTRY void reply5(u32 id,u32 value){
 u8 msg[6]={0xb0|(B(0x240001c7)&15),111,id,0xb0|(B(0x240001c7)&15),112,value&127};
 ((void(*)(u8*,u32,u32))0x5a9d)(msg,6,2);
}
#include "presets.h"
/* Slot selection with explicit preamble. Never issue writes from a lone CC.
   536 bytes use 76 groups of 7 plus 4 bytes, 613 MIDI-safe values. */
static u32 link58(u32 cc,u32 v){
 if(cc==105 && v==85){
  reply5(v,S.job?9:W.tag==LINK58?W.state:12);return 1;
 }
 /* Allow only reads while playing or touching controls. The storage
    task still serializes flash access. Never consume a page edit CC. */
 if(S.job)return 0;
 if(cc==105 && W.tag==LINK58 && !W.state && W.mode==65 && v>=90 && v<=121)goto snapshot;
 if((BUS&3)||R.page>=5||S.pending>=10)return 0;
 if((R.page||S.pending)&&!(cc==104&&(v==119||v==120||(v<32&&W.tag==0x5a39)))&&
    !(cc==105&&(v==87||v==80)))return 0;
 if(cc==104){
  if(v==119){W.tag=0x5a38;return 1;}
  if(v==120&&W.tag==0x5a38){W.tag=0x5a39;return 1;}
  if(v<32&&W.tag==0x5a39){
   W.slot=v;W.tag=LINK58;W.pos=0;W.mode=0;W.state=12;return 1;
  }
  if(W.tag==LINK58||W.tag==0x5a38||W.tag==0x5a39)W.tag=0;
  return 1;
 }
 if(W.tag!=LINK58||W.slot>=32)return 0;
 if(cc==105&&v==87){reply5(v,W.mode==0?W.slot:127);return 1;}
 if(cc==105&&v>=80&&v<=84){
  if(v==83&&W.mode==0){W.mode=63;W.pos=0;reply5(v,8);return 1;}
  if(v==83||(v==84?(W.mode!=63||W.pos!=613):W.mode!=0)){
   reply5(v,12);return 1;
  }
  W.mode=v==84?68:65+v-80;W.state=9;S.job=W.mode;
  reply5(v,9);return 1;
 }
 snapshot:;
 u32 n=W.pos;
 if(cc==105&&v==86){reply5(v,n&127);return 1;}
 if(n>=613)return 0;
 u32 a=n/8*7,j=n%8;
 volatile u8 *raw=(volatile u8*)&W.data;
 if(cc==105&&v==90+n%32&&W.mode==65&&!W.state){
  u32 x=0;
  if(j)x=raw[a+j-1]&127;
  else for(u32 k=0;k<7&&a+k<536;k++)x|=(raw[a+k]>>7)<<k;
  W.pos=n+1;reply5(v,x);return 1;
 }
 if(cc==106&&W.mode==63){
  if(j)raw[a+j-1]=(raw[a+j-1]&128)|v;
  else for(u32 k=0;k<7&&a+k<536;k++)raw[a+k]=((v>>k)&1)<<7;
  W.pos=n+1;return 1;
 }
 return 0;
}
ENTRY void receive5(u32 cc,u32 v){
 /* Direct edit: CC104=116, CC104=field, CC106=value.
    One field per prefix. Never use S.pad (panel timers and preset index)
    or touch the flash buffer during a job. Retain the old page protocol. */
 if(v>127)return;
 if(S.pending==EG_WAIT && !(cc==105 && v==75))S.pending=0;
 if(cc==111||cc==112){focus_rx(cc,v);return;}
 u32 field;
 /* Explicit storage and sequencer transactions take priority over screen refresh. */
 if(cc==105&&v==73){reply5(v,GD.mode|(GD.curve<<2));return;}
 if(cc==105&&v==74){reply5(v,GD.time);return;}
 if(cc==105&&v==75){reply5(75,S.hold|(legato63()<<1));return;}
 if(cc==105&&v==76){reply5(76,62);return;}
 if(S.pending>=32 && S.pending<93)S.pending=0;
 if(cc==105 && v==79){
  reply5(v,(S.job||(BUS&3)||R.page>=5||S.pending)?2:B(0x2400f725)?1:61);
  return;
 }
 if(!S.job && !(BUS&3)){
  const u32 prefix=0x61314400;
  u32 tag=W.tag;
  if((tag&~255u)==prefix){
   W.tag=0;
   if(R.page>=5||S.pending)return;
   if(cc==104 && tag==prefix && v<38){W.tag=prefix+64+v;return;}
   if(cc==106 && tag>=prefix+64 && tag<prefix+102){
    field=tag-prefix-64;
    goto apply;
   }
   if(cc==106)return;
  }
  if(cc==104 && v==116){
   if(R.page<5 && !S.pending)W.tag=prefix;
   return;
  }
 }
 if(link58(cc,v))return;
 if(cc==105){
  if(v==77){reply5(77,64);return;}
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
 if(S.job || R.page<2 || R.page>3 || S.pending)return;
 if(cc==104){if(R.page==3&&v>=32&&v<64){S.pad=v+32;return;}S.pad=(v>=64 && v<102)?v:0;return;}
 if(cc!=106 || S.pad<64 || S.pad>=102)return;
 field=S.pad-64;
 S.pad=0;
 if(field>=32 && (field>=35)!=(R.page==3))return;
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
TAIL void cc_hook(void){
 __asm volatile("add.w r0,r4,#96\n mov r1,r7\n bl receive5\n add sp,#4\n pop.w {r4-r11,pc}");
}

/* Only previously unmapped CCs reach this ITCM dispatch. Continue the
   original 6/7, 38/39 and 96+ paths with the original registers. */
ENTRY void live63(u32 cc,u32 value){
 if(value>127)return;
 if(cc==5)GD.time=value;
 else if(cc==65)GD.mode=value>=64;
 else if(cc==80)GD.mode=2;
 else if(cc==81)GD.curve=value>=64;
 else if(cc==64){
  if(value<64 || (!RUN && !B(0x2400f725)))hold63(value>=64);
 }else if(cc==68)S.legato=1+(value>=64);
}
TAIL void unmapped63(void){
 __asm volatile(
 "cmp r2,#95\n bhi 1f\n cmp r4,#5\n beq 5f\n cmp r4,#38\n beq 2f\n blo 3f\n cmp r4,#39\n beq 4f\n"
 "5: mov r0,r4\n mov r1,r7\n bl live63\n ldr pc,=0x664b\n"
 "1: ldr pc,=0x6655\n 2: ldr pc,=0x6ae1\n 3: ldr pc,=0x6731\n 4: ldr pc,=0x66fb\n .ltorg");
}
