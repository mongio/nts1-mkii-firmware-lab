/* CPU guard. The audio thread has the highest priority. When a block takes
   longer than its period the next event is already pending, the thread never
   sleeps and panel, MIDI and USB stop. Two hooks measure the work: the wait
   call of the audio loop and the three effect calls. If the load stays at
   LIMIT for two windows, one module is suspended with Korg's own mechanism:
   effects go to dry bypass, a user oscillator is silenced. Selecting another
   TYPE makes the stock loader re-enable it. */
#define CYC (*(volatile u32*)0xe0001004)
#define BLOCK (550000000u/750u)          /* 64 samples at 48 kHz, 550 MHz */
#define WINDOW 32u
#define LOADLIMIT 97u
#define OSCST ((volatile u8*)0x20004020)
#define FXOBJ(i) (((const u32[]){0x24010260,0x2400f7fc,0x2400fdc0})[i])
ENTRY void fx66(u32 obj,u32 in,u32 out,u32 n){
 u32 i=obj==0x24010260?0:obj==0x2400f7fc?1:2,t=CYC;
 ((void(*)(u32,u32,u32,u32))((const u32[]){0x0802a039,0x08026091,0x08027ed9})[i])(obj,in,out,n);
 X.fx[i]+=CYC-t;
}
static void shed66(u32 busy){
 u32 top=0,sum=0,who=0;
 for(u32 i=0;i<3;i++){u32 c=X.fx[i];sum+=c;if(c>top){top=c;who=i+1;}}
 /* Too heavy even without effects: only the oscillator can be the cause. */
 if(OSCST[0]==6 && (!who || busy-sum>=BLOCK/10*9*WINDOW)){OSCST[2]|=2;who=0;}
 else if(!who)return;
 else CALL(0x25cb0,FXOBJ(who-1),3,0,1);
 X.shed|=1u<<who;X.notice=who+1;
}
ENTRY u32 wait66(u32 mask){
 X.busy+=CYC-X.last;
 u32 event=((u32(*)(u32))0x0800bac9)(mask);
 X.last=CYC;
 if((event&1) && ++X.blocks>=WINDOW){
  u32 busy=X.busy,load=busy/(BLOCK/100*WINDOW);
  X.load=load>127?127:load;
  if(load<LOADLIMIT)X.strikes=0;
  else if(++X.strikes>=2){X.strikes=0;shed66(busy);}
  X.blocks=0;X.busy=X.fx[0]=X.fx[1]=X.fx[2]=0;
 }
 return event;
}
TAIL void fxhook66(void){__asm volatile("b.w fx66");}
/* CC100/101 select RPN 0/0, stored inverted so that zero means none.
   The stock code then clears its own NRPN address. */
ENTRY void rpn66(u32 odd,u32 v){
 u32 r=X.rpn;
 X.rpn=odd&1?(r&255)|((127-v)<<8):(r&0xff00)|(127-v);
}
TAIL void rpnhook66(void){
 __asm volatile("mov r0,r4\n mov r1,r7\n bl rpn66\n ldr pc,=0x6633\n .ltorg");
}
/* CC98/99 take data entry away from the RPN, then run the stock code. */
_Static_assert(0x5898+__builtin_offsetof(Ext,rpn)==0x58bc,"nrpnhook66");
TAIL void nrpnhook66(void){
 __asm volatile("ldr r0,=0x58bc\n movs r2,#0\n strh r2,[r0]\n cmp r4,#2\n beq 1f\n"
 "ldr pc,=0x68c1\n 1: ldr pc,=0x6895\n .ltorg");
}
/* CC121, RP-015. HOLD off, bend centred, modulation and RPN cleared.
   Glide and Legato belong to the sound and keep their value. */
ENTRY void reset66(void){
 hold63(0);X.mod=0;X.rpn=0;
 ((void(*)(void))0x7a99)();
}
TAIL void resethook66(void){__asm volatile("bl reset66\n ldr pc,=0x664b\n .ltorg");}
