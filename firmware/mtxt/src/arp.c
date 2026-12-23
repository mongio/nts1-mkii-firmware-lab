/* MTXT-1 6.6 · Korg 1.03 */
/* NTS-1 mkII 1.03 only. All callback addresses are Thumb pointers. */
typedef unsigned char u8;
typedef unsigned int u32;
#define B(a) (*(volatile u8 *)(a))
#define F(a) ((void (*)(void)) (0x08000001u+(a)))
#define CALL(a,...) ((void (*)(u32,...))(0x08000001u+(a)))(__VA_ARGS__)
#define KEYS ((volatile u8 *)0x2400f564)
#define HELD B(0x2400f5ab)
#define RUN B(0x2400f5aa)
#define FLAGS (*(volatile unsigned short*)0x2400f54e)
#define LIMIT 24
#define N 24
/* Upper 40 bytes of the original 64-byte list reserved by limiting both
   input routes. No allocation, no dependence on unverified free SRAM. */
struct state { u8 notes[N], count, root, selection, add, tx, pending, job, pad; };
_Static_assert(sizeof(struct state)==32,"space");
#include "ext.h"
#define S (*(volatile struct state *)(0x2400f564+32))
#define FREE (S.selection>=12)
#define SCALE (S.selection%12)
#define ENTRY __attribute__((used,noinline))
static const u8 scales[12][13]={
 {1,0},{3,0,4,7},{3,0,5,7},{3,0,4,8},{3,0,3,7},{3,0,3,6},
 {12,0,1,2,3,4,5,6,7,8,9,10,11},{5,0,2,4,7,9},
 {7,0,2,3,5,7,9,10},{6,0,2,4,6,8,10},{5,0,3,5,7,10},
 {USER_SCALE}
};
static const char names[25][5]={
 "OCT ","MAJ ","SUS ","AUG ","MIN ","DIM ","CHRO","PENT","DORI","WHOL","PMIN","USER",
 "FOCT","FMAJ","FSUS","FAUG","FMIN","FDIM","FCHR","FPEN","FDOR","FWHO","FPMI","FUSR","KEYS"
};
static void display(const char *s){
 ((void (*)(const char*,u32,u32,u32))0x0801959d)(s,4,0,1000);
}
static void release_tx(void){
 u32 prev=S.tx;
 S.tx=0;
 if(prev) CALL(0x3bd4c,prev-1);
}
ENTRY void gate(void){
 release_tx();
 F(0x3bde4)();
}
#include "ui.h"
#include "glide.h"
static void clear(void){
 R.step=0;R.hits=0;
 S.count=0;
 release_tx();
}
ENTRY void init4(void){
 for(u32 i=0;i<40;i++) KEYS[24+i]=0;
 X.hold=X.deferred=X.legato=X.egTurn=X.fast=X.pc=X.mod=X.range=X.rpn=0;
 B(0x4a6a)=B(0x4a60)=B(0x4ad0)=B(0x4af0)=0;
 GD.mode=GD.curve=GR.gate=GR.valid=0;GD.time=32;
 S.pending=10;
 HELD=0;
 F(0x1ce68)();

}
ENTRY void scale4(u32 code,u32 show){
 if(code>24) code=0;
 S.selection=code;
 /* Keep Korg's scale and length lookups in their original bounds. */
 CALL(0x1d09c,code%6,0);
 if(show)display(names[code]);
}
ENTRY u32 scale_label(u32 code,u8 *out){
 if(code>24||!out)return 0;
 out[0]=37;out[1]=code;out[2]=0;
 for(u32 i=0;i<13;i++)out[i+3]=i<4?names[code][i]:0;
 return 1;
}
ENTRY void panel(u32 id,u32 key,u32 from,u32 show){
 if(key>5)return;
 u32 old=S.selection;
 /* OSC adds KEYS after FCHR. CC118 retains its original range. */
 if(!key && (old==18 || old==24)){
  scale4(old==18?24:0,show);
  return;
 }
 u32 next=key+(old>=12?12:0);
 if(old==24){
  CALL(DISPATCH,id,next,from,show);
  return;
 }
 if(old%6==key){
  /* A -> free A -> B -> free B -> A */
  next=old<12?old+12:(old-12+6)%12;
 }
 CALL(DISPATCH,id,next,from,show);
}
static void save_keys(void){
 u32 n=HELD;
 if(n>N)n=N;
 for(u32 i=0;i<n;i++) S.notes[i]=KEYS[i];
 S.count=n;
}
static void mute(void){
 FLAGS&=~(32u|64u|128u|256u|1024u);
 gate();
}
static void append(u32 note){
 u32 n=S.count;
 if(n>=N)return;
 if(!n) S.root=note;
 S.notes[n]=note;
 S.count=n+1;
}
static void toggle(u32 note){
 u32 n=S.count;
 for(u32 i=0;i<n && i<N;i++) if(S.notes[i]==note){
  for(;i+1<n;i++)S.notes[i]=S.notes[i+1];
  S.count=n-1;

  return;
 }
 append(note);
}
/* The mono voice retains only the last released note. Its entry stays
   in the native key list until replacement or explicit release. */
static u32 legato63(void){return X.legato?X.legato-1:B(0x240001c9);}
static void releaseHeld(void){
 if(!X.deferred)return;
 X.deferred=0;
 if(!RUN && HELD==1){
  u32 n=KEYS[0];
  if(X.local)CALL(0x1cfd8,n);else CALL(0x1cd08,n);
 }
}
static void hold63(u32 enable){
 X.hold=enable;
 if(!enable)releaseHeld();
}
/* Reproduce the native overlapping-note prologue only when overriding
   legato. press() already bounds pitch to 127 and key count to 24.
   Both continuations return through the original 8-register frame. */
TAIL void overlap63(u32 n,u32 v,u32 legato){
 __asm volatile(
 "push {r0,r1,r2,r4,r5,r6,r7,lr}\n mov r4,r0\n mov r5,r1\n"
 "ldr r3,=0x2400f5a4\n ldr r7,=0x2400f564\n ldrb r6,[r3,#7]\n"
 "cmp r6,#24\n bhs 2f\n adds r0,r6,#1\n strb r0,[r3,#7]\n mov r0,r4\n"
 "cbz r6,1f\n cbz r2,1f\n ldr pc,=0x0801cc53\n"
 "1: ldr pc,=0x0801cc87\n 2: add sp,#12\n pop {r4,r5,r6,r7,pc}\n .ltorg");
}
static void note63(u32 n,u32 v,u32 local){
 u32 mode=X.legato;
 if(mode && HELD){
  overlap63(n,v,mode-1);
  if(local)CALL(0x3bd2c,n,v);
 }else if(local)CALL(0x1cfc0,n,v);
 else CALL(0x1cc34,n,v);
}
static void press(u32 note,u32 velocity,u32 local){
 if(note>127 || HELD>=LIMIT)return;
 u32 before=HELD;
 u32 active=RUN;
 if(!active){
  u32 prior=X.deferred && before==1, last=KEYS[0],send=X.local;
  if(prior && (last==note || !legato63())){releaseHeld();prior=0;}
  note63(note,velocity,local);
  if(prior){
   X.deferred=0;
   if(send)CALL(0x1cfd8,last);else CALL(0x1cd08,last);
  }
  return;
 }
 /* With a latched chord the clock is already running. Update the
    physical key list without invoking the normal note-on restart. */
 if(active==2 && S.count){
  KEYS[before]=note;
  HELD=before+1;
 }else{
  if(!before || legato63()!=1)release_tx();
  note63(note,velocity,0);
 }
 if(active==2 && S.add){
  u32 empty=!S.count;
  toggle(note);
  if(empty && before && S.count) CALL(0x1c820,note,0,velocity,0);
  if(!S.count)mute();
 }else{
  if(!before)S.root=note;
  if(active==2){
   if(!before)S.count=0;
   append(note);
  }else save_keys();
 }
}
static void lift(u32 note,u32 local){
 if(note>127)return;
 if(!RUN && X.hold && HELD==1 && KEYS[0]==note){
  if(!X.deferred){X.local=local;X.deferred=1;}
  return;
 }
 if(!RUN && local){CALL(0x1cfd8,note);return;}
 if(RUN==2 && S.count){
  u32 n=HELD;
  if(n>LIMIT)return;
  for(u32 i=0;i<n;i++)if(KEYS[i]==note){
   for(;i+1<n;i++)KEYS[i]=KEYS[i+1];
   HELD=n-1;
   break;
  }
  return;
 }
 CALL(0x1cd08,note);
 if(RUN==1){save_keys();if(!HELD)release_tx();}
}
ENTRY void key_on(u32 n,u32 v){press(n,v,1);}
ENTRY void key_off(u32 n){lift(n,1);}
ENTRY void midi_on(u32 n,u32 v){if(v)press(n,v,0);else lift(n,0);}
ENTRY void midi_off(u32 n){lift(n,0);}
ENTRY void start4(void){
 hold63(0);
 if(!RUN){
  clear();
  u32 n=HELD;
  for(u32 i=0;i<n && i<LIMIT;i++)CALL(0x3bd4c,KEYS[i]);
  if(n){S.root=KEYS[0];save_keys();}
  F(0x1cf3c)();
 }
}
ENTRY void stop4(void){
 clear(); S.add=0;
 F(0x1cf60)();
}
ENTRY void panic4(void){
 X.hold=X.deferred=0;
 clear();
 F(0x1cff4)();
 HELD=0;
 if(RUN)mute();
}
static void set_latch(u32 mode);
static u8 now(void);
static void advance(void){
 set_latch(RUN!=2?1:(S.add?0:2));
}
ENTRY void cycle4(u32 ignored){
 (void)ignored;
 advance();
 if(RUN==2&&!S.add){
  display("LATC");S.pending=18;S.pad=now();
 }else display(RUN==2?"ADD ":"ON  ");
}
#define PERIOD (*(volatile unsigned short*)0x2400e294)
#define PHASE (*(volatile unsigned short*)0x2400e2f4)
ENTRY void blink(void){
 if(RUN==2 && S.add){
  if(PERIOD==400){
   PERIOD=200;
   if(PHASE>=200)PHASE=0;
   X.fast=1;
  }
 }else if(X.fast){
  if(PERIOD==200)PERIOD=400;
  X.fast=0;
 }
}
ENTRY void led_tick(u32 arg){
 blink();
 CALL(0x19be0,arg);
}
static void base61(u32 n);
ENTRY void finish_release(u32 arg){
 CALL(0x199bc,arg);
 if(R.page==1){base61(1);display("ArP1");}
}
#include "global.h"
#include "knob.h"
#include "ui.c.inc"
__attribute__((naked,used)) void release_hook(void){
 __asm volatile(
  "push {r0-r3,r12,lr}\n"
  "mov r0,r3\n"
  "bl on_release\n"
  "pop {r0-r3,r12,lr}\n"
  "cmp r3,#255\n"
  "bx lr\n");
}
ENTRY void control4(u32 mode){
 if(mode==0){stop4();return;}
 if(mode>3)return;
 if(!RUN)start4();
 if(RUN)set_latch(mode-1);
}
static void set_latch(u32 mode){
 if(!mode){
  S.add=0;
  CALL(0x1cf8c,0);
  save_keys();
  if(!HELD)mute();
 }else{
  if(RUN!=2){
   save_keys();
   if(HELD)S.root=KEYS[0];
   CALL(0x1cf8c,1);
  }
  S.add=mode==2;
 }
}
/* The sequencer reads its effective step count into r9. Preserve
   live registers and flags at both in-line replacement sites. */
ENTRY u32 effective_length(u32 a){
 if(S.selection!=24)return a;
 u32 n=S.count;
 if(!n || n>N)return 1;
 if(a<1)a=1;
 if(a>4)a=4;
 return n*a;
}
__attribute__((naked,used)) void length_hook(void){
 __asm volatile(
  "push {r0-r3,r12,lr}\n"
  "mrs r0,apsr\n"
  "push {r0,r1}\n"
  "ldrb r0,[r4,#2]\n"
  "bl effective_length\n"
  "mov r9,r0\n"
  "pop {r0,r1}\n"
  "msr apsr_nzcvq,r0\n"
  "pop {r0-r3,r12,lr}\n"
  "bx lr\n");
}
ENTRY u32 max_steps(void){return S.selection==24?96:24;}
__attribute__((naked,used)) void max_hook(void){
 __asm volatile(
  "push {r0,r1,r3,r12,lr}\n"
  "mrs r0,apsr\n"
  "push {r0}\n"
  "bl max_steps\n"
  "mov r2,r0\n"
  "pop {r0}\n"
  "msr apsr_nzcvq,r0\n"
  "pop {r0,r1,r3,r12,lr}\n"
  "bx lr\n");
}
static u32 quant(u32 note,u32 root,const u8 *scale){
 u32 d=(note+132-root)%12;
 u32 lo=0,hi=12;
 for(u32 i=1;i<=scale[0];i++){
  u32 x=scale[i];
  if(x<=d)lo=x;
  if(x>=d){hi=x;break;}
 }
 if((hi-d<=d-lo && note+hi-d<=127)||note<d-lo)return note+hi-d;
 return note-(d-lo);
}
static u32 free_pitch(u32 pos,const u8 *scale){
 u8 sorted[N];
 u32 n=0,root=S.root, count=S.count;
 for(u32 i=0;i<count && i<N;i++){
  u32 note=quant(S.notes[i],root,scale);
  u32 j=0;
  while(j<n && sorted[j]<note)j++;
  if(j<n && sorted[j]==note)continue;
  for(u32 k=n;k>j;k--)sorted[k]=sorted[k-1];
  sorted[j]=note;n++;
 }
 if(!n)return ~0u;
 return sorted[pos%n]+12*(pos/n);
}
#include "rhythm.h"
ENTRY void play4(u32 pos,u32 base,u32 vel){
 u32 count=S.count;
 if(!RUN || pos>=(S.selection==24?96:24) || !count || count>N){release_tx();return;}
 const u8 *scale=scales[S.selection==24?6:SCALE];
 u32 note;
 if(FREE)note=free_pitch(pos,scale);
 else{
  if(RUN==2)base=S.add?S.notes[count-1]:S.root;
  u32 n=scale[0];
  note=base+scale[1+pos%n]+12*((pos/n)%4);
 }
 if(note==~0u){release_tx();return;}
 while(note>127)note-=12;
 release_tx();
 step_start(note,vel);
 CALL(0x3bb0c,note,0,vel);
 if(vel){S.tx=note+1;CALL(0x3bd2c,note,vel);}
}

#include "midi.h"
#include "load.h"
/* SEQ and ARP share the clock but never play at the same time.
   Keep the native pattern engine, including transposition and rests. */
ENTRY void seq_tick(u32 edge,u32 counter){
 if(B(0x2400f724)!=1 || RUN || (!R.seq.swing && !R.seq.amount)){
  CALL(0x1f290,edge,counter);return;
 }
 u32 flags=*(volatile u32*)(Q+8);
 if((flags&4)&&!edge)return;
 if(flags&1)R.step=0;
 u32 first=!Q[3] || (flags&1);
 u32 index=(flags&1)?0:Q[0]&7;
 u32 base=72;
 if(((u32(*)(void))0x0801f081)()){
  u32 rate=Q[7]>>2;
  if(rate<5)base=((const unsigned short*)0x08044738)[rate];
 }
 u32 offset=(base*R.seq.swing+25)/50;
 u32 duration=R.step&1?base-offset:base+offset;
 u32 t=first?0:R.pitch;
 CALL(0x1f290,edge,counter);
 if(!(Q[8]&16))return;
 if(first){
  R.velocity=B(0x2400f6e2+4*index);
  R.hits=(Q[7]&1) && Q[5]<=100 && (B(0x2400f6e0+4*index)&15)==1?
    hits(&R.seq,index,index==7 || !(B(0x2400f6e4+4*index)&15)):1;
 }
 u32 count=R.hits;
 if(count>1){
  for(u32 j=1;j<count;j++)if(t==j*duration/count){
   if(Q[7]&1){F(0x3bde4)();CALL(0x3bd4c,Q[2]);}
   CALL(0x3bb0c,Q[2],0,R.velocity);CALL(0x3bd2c,Q[2],R.velocity);
   Q[7]|=1;
  }
 }
 if(++t>=duration){
  if((Q[7]&1)&&Q[5]<=100){F(0x3bde4)();CALL(0x3bd4c,Q[2]);Q[7]&=~1;}
  Q[3]=0;R.step++;R.pitch=0;
 }else{
  R.pitch=t;
  Q[3]=1+(t-1)*(base-1)/(duration-1);
 }
}
