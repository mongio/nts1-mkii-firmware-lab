/* Only fixed reads, in thread context. No mode change or flash write. */
ENTRY u32 inspect55(u32 id){
 u32 ipsr,pri,mask;
 __asm volatile("mrs %0,ipsr\n mrs %1,basepri\n mrs %2,primask":"=r"(ipsr),"=r"(pri),"=r"(mask));
 if(ipsr)return 119;
 if(pri)return 120;
 if(mask)return 121;
 if(*(volatile u32*)0x24001a58!=0x0803c174)return 122;
 if(!(*(volatile u32*)0x24001e3c&0x1000) || (B(0x24001e44)&3))return 123;
 u32 buf[8];
 u32 (*read)(u32,u32*,u32)=(void*)0x080112e5;
 if(id==104){
  for(u32 a=0x10000;a<0x20000;a+=4096){
   if(read(a,buf,4))return 124;
   if(buf[0]!=0x474f5250)continue;
   if(read(a+500,buf,4))return 124;
   if(buf[0]==0x44455250)return 8;
  }
  return 125;
 }
 if(id<38||id>103||id==77||id==78)return 126;
 u32 base=0x30000+4096*(id-(id>78?40:38));
 u32 used=0;
 for(u32 i=0;i<4096;i+=sizeof(buf)){
  if(read(base+i,buf,sizeof(buf)))return 124;
  for(u32 j=0;j<8;j++)used|=~buf[j];
 }
 return used?10:9;
}
/* One request at a time. High bit marks a finished reply. */
ENTRY void work55(void){
 u32 job=S.job;
 if(job>=38 && job<=104)S.job=128|inspect55(job);
}
TAIL void wait55(void){
 __asm volatile("push {r0,r1,r2,lr}\n bl work55\n pop.w {r0,r1,r2,lr}\n ldr pc,=0x0800bb01\n .ltorg");
}
