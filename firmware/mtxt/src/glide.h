/* Two pairs of aligned NOPs in the stock ITCM copy, checked by build.py.
   The audio thread owns all fields except the first three control bytes. */
typedef struct {u8 mode,curve,time,events; U16 last,position;} Control;
typedef struct {U16 start,step,length;u8 gate,valid;} Ramp;
#define GD (*(volatile Control*)0x7980)
#define GR (*(volatile Ramp*)0x7a30)
static u32 blocks(u32 t){return 4+(1873*t*t*t+512095)/1024191;}
/* 1873*t^3+512095 stays below 2^32 up to t=131. */
_Static_assert(1873ull*127*127*127+512095<=0xffffffffull,"glide time range");
/* 64 samples per block at 48 kHz. Q8.8 pitch, Q15 interpolation. */
ENTRY u32 glide64(u32 target){
 u32 e=GD.events, n=GR.length;
 /* Most audio blocks have neither a new pitch nor a gate edge. */
 if(!(e&3)&&GD.last==target){
  if(!n)return target;
  if(!GD.mode)GR.length=n=0;
 }else{
  u32 mode=GD.mode,overlap=GR.gate && !(e&2);
  if(e&3)GR.gate=e&1;
  if(!mode || !GR.valid || (mode==2 && !overlap && ((e&1)||target!=GD.last))){
   GR.valid=GR.gate; GR.length=n=0;
  }else if(target!=GD.last){
   GR.start=GD.position; GR.step=0; GR.length=n=blocks(GD.time);
  }
  GD.last=target;
 }
 if(n){
  u32 i=GR.step+1;GR.step=i;
  if(i>=n)GR.length=0;
  else{
   int x=((n-i)<<15)/n;
   if(GD.curve){
    /* Normalized exponential, eight half-lives. Interpolate between powers of two. */
    u32 t=32768-x; x=((((8192-(t&4095))*4)>>(t>>12))-128)*256/255;
   }
   target+=(((int)GR.start-(int)target)*x)>>15;
  }
 }
 GD.position=target;return target;
}
/* Bend range from RPN 0 and CC1 vibrato, about 5.5 Hz and up to 50 cents.
   Neither touches the edited program. Stock bend is +-512 = 2 semitones. */
ENTRY u32 pitch66(u32 target,int bend){
 int p=glide64(target);
 u32 m=X.mod;
 p+=bend*(int)(X.range^2)/2;
 if(m){
  u32 a=X.phase+481;X.phase=a;
  int w=(short)a;
  p+=((w<0?-w:w)-16384)*(int)m>>14;
 }
 return p<0?0:p;
}
TAIL void capture64(void){
 __asm volatile("ldr r1,=0x24000790\n ldrh r2,[r1,#210]\n ldrb r3,[r1,#229]\n"
 "push {r0}\n ldr r0,=0x7980\n strb r3,[r0,#3]\n pop {r0}\n ldr pc,=0xb193\n .ltorg");
}
TAIL void pitch64(void){
 __asm volatile("ldrsh r1,[r0,#214]\n ldr r0,[sp,#12]\n .inst.w 0xeefd7ae7\n"
 "push {r1-r3,r12,lr}\n sub sp,#4\n bl pitch66\n add sp,#4\n pop {r1-r3,r12,lr}\n"
 "ldr pc,=0xb2a5\n .ltorg");
}
static void glideLabel(void){display(GD.mode==2?"Auto":GD.mode?"On  ":"OFF ");}
