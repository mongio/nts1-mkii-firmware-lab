/* S.pending: boot stages 10..12, click waiting 1/2, consume release 3. */
static u8 now(void){
 u32 t=*(volatile u32*)0x24001994;
 return t?(*(volatile u32*)(t+36)>>12):0;
}
static void page(u8 n){
 R.page=n;S.pad=0;
 display(n==1?"ArP1":n==2?"ArP2":"End ");
}
ENTRY void timer5(void){
 old_timer();
 if(!S.pending || S.pending==3)return;
 u8 time=now(), elapsed=time-S.pad;
 if(S.pending>=10){
  if(S.pending==10 || elapsed>=145){
   display(S.pending==10?"MTXT":S.pending==11?"-  1":"r5.0");
   S.pad=time;
   S.pending=S.pending==12?0:S.pending+1;
  }
 }else if(elapsed>=61){
  u8 stop=S.pending==2;
  S.pending=0;
  if(stop && RUN)stop4();
 }
}
ENTRY void button5(u32 a,u32 k,u32 down){
 if(S.pending>=10)S.pending=0;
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
 ((void(*)(u32,u32,u32))old_key)(a,k,down);
}
ENTRY void encoder5(u32 a,u32 k,int delta){
 if(R.page==2){
  static const char labels[5][5]={"ALL ","EVEN","Odd ","rAnd","LASt"};
  R.mode=(R.mode+(delta<0?4:1))%5;
  display(labels[R.mode]);return;
 }
 if(R.page==1){CALL(0x5977c,0x2400,delta,0,1);return;}
 if((DOWN&64) && delta<0 && !(EDIT&0x48)){
  EDIT|=8;page(1);return;
 }
 ((void(*)(u32,u32,int))old_type)(a,k,delta);
}
ENTRY void pot5(u32 a,u32 k,u32 value){
 if(R.page && (k==1||k==2)){
  u32 v=value>16383?16383:value;
  if(R.page==1){
   if(k==1)CALL(DISPATCH,0x2600,v>>4,0,1);
   else CALL(0x1d188,v>>4,1);
  }else if(k==1){
   R.swing=(v*26)>>14;
   u32 n=50+R.swing;
   char label[5]={'S',' ','0'+n/10,'0'+n%10,0};
   display(label);
  }else{
   R.factor=v>>12;
   display(R.factor==0?"rOFF":R.factor==1?"r  2":R.factor==2?"r  3":"r  4");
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
