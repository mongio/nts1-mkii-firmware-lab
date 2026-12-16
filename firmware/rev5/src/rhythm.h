/* Tick periods are 18..72. Opposite offsets preserve pair duration. */
ENTRY u32 duration5(u32 period){
 u32 offset=(period*R.swing+25)/50;
 return R.step&1?period-offset:period+offset;
}
TAIL void period_hook(void){
 __asm volatile("push {r0-r3,r12,lr}\n mov r0,r7\n bl duration5\n mov r7,r0\n pop {r0-r3,r12,lr}\n mul r1,r7,r1\n bx lr");
}
static void step_start(u32 note,u32 velocity){
 u32 n=R.step,m=R.mode;
 u32 length=effective_length(LENG);
 u32 enabled=m==0 || (m==1 && (n&1)) || (m==2 && !(n&1)) ||
   (m==3 && (B(0xe0001004)&0x80)) || (m==4 && length && n%length==length-1);
 R.pitch=note;R.velocity=velocity;
 R.hits=enabled && velocity?1+R.factor:1;
}
ENTRY void step_tick(u32 t,u32 period){
 u32 hits=R.hits;
 if(hits>1 && S.count && RUN){
  for(u32 j=1;j<hits;j++){
   u32 at=j*period/hits;
   if(t==at+1){
    gate();
    u32 note=R.pitch,v=R.velocity;
    CALL(0x3bb0c,note,0,v);
    S.tx=note+1;CALL(0x3bd2c,note,v);
   }
  }
  if(t==period-period/(2*hits))gate();
 }
 if(t>=period){
  u32 len=effective_length(LENG);
  R.step=(len && R.step+1u>=2*len)?0:R.step+1u;R.hits=0;
 }
}
TAIL void step_hook(void){
 __asm volatile("push {r0-r3,r12,lr}\n mov r0,r2\n mov r1,r7\n bl step_tick\n pop {r0-r3,r12,lr}\n udiv r3,r2,r7\n bx lr");
}
