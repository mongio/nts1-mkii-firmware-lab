/* S.pending: boot stages 10..16, click waiting 1/2, consume release 3. */
static u8 now(void){
 u32 t=*(volatile u32*)0x24001994;
 return t?(*(volatile u32*)(t+36)>>12):0;
}
#include "follow.h"
static void base61(u32 n){
 if(n && n<=4)((void (*)(const char*,u32,u32,u32))0x0801959d)(
   n==1?"ArP1":n==2?"ArP2":n==3?"SEq2":"SEq1",4,0,0);
}
static void page(u8 n){
 R.page=n;S.pad=0;
 if(n)base61(n);
 else CALL(0x199bc,((u32(*)(void))0x0801a1f1)());
 display(n==1?"ArP1":n==2?"ArP2":n==3?"SEq2":n==4?"SEq1":"End ");
}
/* Pages 5/6 = load/save. pending 6/7 awaits second click.
   pending 8 consumes second release. pending 9 confirms on release. */
static void slotLabel(void){
 u32 n=S.pad+1;
 char label[5]={R.page==5?'L':'S','P','0'+n/10,'0'+n%10,0};
 /* Native base layer. Timed messages return to this slot. */
 ((void (*)(const char*,u32,u32,u32))0x0801959d)(label,4,0,0);
}
static void leaveSlot(void){
 R.page=0;S.pending=0;S.pad=0;
 CALL(0x199bc,((u32(*)(void))0x0801a1f1)());
}
/* The first click reaches the stock handler immediately. Only two
   unmodified short EG presses can toggle live legato. */
enum { EG_FIRST=17, EG_WAIT=19, EG_SECOND=20, EG_WINDOW=61 };
static u32 egPressed(u32 p){return p==EG_FIRST||p==EG_SECOND;}
static void cancelEG(void){
 if(egPressed(S.pending)||S.pending==EG_WAIT)S.pending=0;
}
/* A sustained EG press belongs to Tremolo. Cancel the click pair,
   preserving the native overlay unless HOLD was just selected. */
ENTRY void egLong(u32 text,u32 size,u32 scroll,u32 duration){
 cancelEG();
 if(!X.egTurn)CALL(0x1959c,text,size,scroll,duration);
}
ENTRY void timer5(void){
 old_timer();
 if(B(0x4a6a)&&(u8)(now()-B(0x4a6b))>=24)B(0x4a6a)=0;
 if(X.hold && B(0x2400f725))hold63(0);
 if(X.notice){
  char label[5]={'C','P','U',"OMdr"[X.notice-1],0};
  X.notice=0;display(label);
 }
 queued66();
 if(S.pending>=32){follow();return;}
 if(S.job>=128){
  u32 x=S.job;
  if(x==128 && R.page==5){X.pc=0;panelPC(S.pad);}
  if(x==128)leaveSlot();
  else slotLabel();
  S.job=0;
  display(x==128?"done":x==129?"EmPt":x==130?"LoCK":x==131?"Err ":x==132?"buSY":"bAd ");
 }
 if(R.page>=5)return;
 if(!S.pending || S.pending==3 || S.pending==5)return;
 u8 time=now(), elapsed=time-S.pad;
 if(egPressed(S.pending))return;
 if(S.pending==EG_WAIT){
  if(elapsed>=EG_WINDOW)S.pending=0;
  return;
 }
 if(S.pending==18){
  if(elapsed>=55){S.pending=0;display("ATCH");}
  return;
 }
 if(S.pending>=10){
  if(S.pending==10 || elapsed>=(S.pending==11?82:44)){
   u32 i=S.pending-10;
   if(i<6)display(&"MTXT-1    "[i]);
   else display("r6.6");
   S.pad=time;
   S.pending=i>=6?0:S.pending+1;
  }
 }else if(elapsed>=61){
  if(S.pending==4){
   S.pending=0;
   if(B(0x2400f725)==1)CALL(0x1f988,0);
   else{if(RUN)stop4();F(0x1f910)();CALL(0x1f92c,1,0);}
   return;
  }
  u8 stop=S.pending==2;
  S.pending=0;
  if(stop && RUN)stop4();
 }
}
ENTRY void button5(u32 a,u32 k,u32 down){
 if(R.page==7){
  if(k==2&&!down){
   if(X.egTurn){
    X.egTurn=0;((void(*)(u32,u32,u32))old_key)(a,k,0);
    CALL(0x1959c,(u32)"GLId",4,0,0);glideLabel();
   }else leaveSlot();
  }
  return;
 }
 if(k==2 && !down)X.egTurn=0;
 u32 prior=S.pending;
 u32 second=k==2 && down && !DOWN && prior==EG_WAIT && (u8)(now()-S.pad)<EG_WINDOW;
 u32 tap=k==2 && !down && DOWN==4 && egPressed(prior);
 if(down)R.reserved=0;
 if(S.pending>=10 && !(S.pending==18&&k==6&&!down))S.pending=0;
 if(S.job)return;
 if(R.page>=5){
  if(down){
   if(k==R.page-5)S.pending=9;
   else {leaveSlot();display("End ");}
  }else if(S.pending==8)S.pending=0;
  else if(S.pending==9 && k==R.page-5){
   u32 j=S.pad+1+32*k;
   S.pending=0;
   display("----");S.job=j;
  }
  return;
 }
 if(down && (S.pending==6||S.pending==7)){
  u8 open=S.pending==6+k && !DOWN && !R.page && (u8)(now()-S.pad)<61;
  S.pending=0;
  if(open){
   R.page=5+k;S.pending=8;S.pad=0;slotLabel();return;
  }
 }
 if(k==7){
  if(!down && S.pending==5){S.pending=0;return;}
  if(down && (R.page==3 || R.page==4 || S.pending==4)){
   page(R.page?0:3);S.pending=5;return;
  }
  if(!down && (DOWN&128) && !(B(0x240001b2)&0xf8) &&
     ((u32(*)(void))0x0801a1f1)()!=0x16){
   B(0x240001b2)|=8;
   S.pad=now();S.pending=4;
  }
 }
 if(k==6){
  if(!down && S.pending==3){S.pending=0;return;}
  if(down && (R.page || S.pending)){
   page(R.page?0:2);
   S.pending=3;
   return;
  }
 }
 if(k<6 && R.page){
  if(down && R.page==1)panel(0x2500,k,0,1);
  return;
 }
 u8 arm=k<=1 && !down && DOWN==(1u<<k) && !R.page && !S.pending &&
    ((u32(*)(void))0x0801a1f1)()!=0x16;
 ((void(*)(u32,u32,u32))old_key)(a,k,down);
 if(k==2 && !S.pending && section()<=6){
  if(down && DOWN==4)S.pending=second?EG_SECOND:EG_FIRST;
  if(tap && !DOWN){
   if(prior==EG_SECOND){
    u32 enabled=!legato63();
    X.legato=1+enabled;
    display(enabled?"LEG1":"LEG0");
   }else{S.pad=now();S.pending=EG_WAIT;}
  }
 }
 if(arm){S.pad=now();S.pending=6+k;}
 if(k==7 && !down && R.page==4){base61(4);display("SEq1");}
}
ENTRY void encoder5(u32 a,u32 k,int delta){
 cancelEG();
 if(S.job)return;
 /* Only steal the negative turn with EG alone. Consume additional
    detents in either direction until release, preserving EG type. */
 if(!R.page && DOWN==4 && section()<=6){
  if(X.egTurn)return;
  if(delta>0){X.egTurn=1;R.page=7;S.pending=0;display("GLId");return;}
  if(delta<0){
   X.egTurn=1;
   if(RUN || B(0x2400f725)){display("buSY");return;}
   hold63(!X.hold);
   display(X.hold?"HOLD":"OFF ");
   return;
  }
 }
 if(R.page==7){if(!X.egTurn){GD.mode=(GD.mode+(delta<0?2:1))%3;glideLabel();}return;}
 if(R.page>=5){S.pad=(S.pad+(delta<0?31:1))&31;slotLabel();return;}
 if(S.pending==6||S.pending==7)S.pending=0;
 if(R.page==4){CALL(0x5977c,0x2100,delta,0,1);return;}
 if(R.page==2 || R.page==3){
  static const char labels[6][5]={"ALL ","EVEN","Odd ","rAnd","LASt","HUMn"};
  volatile Settings *c=CFG;
  u32 next=(c->mode+(delta<0?5:1))%6;
  if((c->mode==5)!=(next==5))c->amount=0;
  c->mode=next;
  display(labels[c->mode]);return;
 }
 if(R.page==1){CALL(0x5977c,0x2400,delta,0,1);return;}
 if((DOWN&128) && delta<0 && !(B(0x240001b2)&0xf8) && ((u32(*)(void))0x0801a1f1)()!=0x16){
  B(0x240001b2)|=8;page(4);return;
 }
 if((DOWN&64) && delta<0 && !(EDIT&0x48)){
  EDIT|=8;page(1);return;
 }
 ((void(*)(u32,u32,int))old_type)(a,k,delta);
}
ENTRY void pot5(u32 a,u32 k,u32 value){
 if(k==1||k==2){
  u32 x=value>>4,page=R.page;
  track65(k,x);
  u32 mode=pcFlags(GL)>>2;
  if(mode&&page){
   volatile Knob *p=KN(k);
   u32 y=0,steps=0;
   if(page==7&&k==2){steps=128;y=GD.time;}
   if(page==2||page==3){
    if(k==1){steps=26;y=CFG->swing;}
    else if(CFG->mode==5){steps=101;y=CFG->amount;}
   }
   if(steps){
    x=scale65(p,40+page,x,y*1023/(steps-1),mode);
    if(x>1023)return;
    value=x<<4;
    p->last=((x*steps)>>10)*1023/(steps-1);
   }else if(page==1&&k==1){knob65(0x2600,x,0,1);return;}
  }
 }
 cancelEG();
 if(R.page==7){
  if(k==1){GD.curve=value>=8192;display(GD.curve?"EXP ":"Lin ");}
  if(k==2){
   GD.time=value>16383?127:value>>7;
   u32 ms=(blocks(GD.time)*4+1)/3;char label[5]={0};
   for(int i=3;i>=0;i--){label[i]='0'+ms%10;ms/=10;}
   display(label);
  }
  return;
 }
 if(!S.job&&secondary(k,value))return;
 if(R.page>=5 || S.job)return;
 if(R.page && (k==1||k==2)){
  u32 v=value>16383?16383:value;
  if(R.page==4){
   if(k==1)CALL(DISPATCH,0x2300,((v>>4)*99+512)/1024+1,0,1);
   else CALL(0x1d188,v>>4,1);
  }else if(R.page==1){
   if(k==1)CALL(DISPATCH,0x2600,v>>4,0,1);
   else CALL(0x1d188,v>>4,1);
  }else if(k==1){
   CFG->swing=(v*26)>>14;
   u32 n=50+CFG->swing;
   char label[5]={'S',' ','0'+n/10,'0'+n%10,0};
   display(label);
  }else{
   if(CFG->mode==5){
    u32 n=v*101>>14;CFG->amount=n;
    char txt[5]={'H',n==100?'1':' ','0'+n/10%10,'0'+n%10,0};
    display(txt);return;
   }
   CFG->amount=v>>12;
   display(CFG->amount==0?"rOFF":CFG->amount==1?"r  2":CFG->amount==2?"r  3":"r  4");
  }
  return;
 }
 ((void(*)(u32,u32,u32))old_pot)(a,k,value);
}
ENTRY void long5(void){
 if(!(EDIT&8)){cycle4(0);blink();}
}
ENTRY void on_release(u32 flags){
 if(!(flags&0xc8)){
  S.pad=now();
  S.pending=flags&16?1:2;
 }
}
