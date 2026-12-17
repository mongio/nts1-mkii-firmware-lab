#define GDATA ((volatile u8*)&W.data)
static u32 cap59(u32 i){return i==0?7:i==2||i==11?15:1;}
static u32 globalJob(u32 job){
 u8 *p=(u8*)BUF;
 if(READ(0,p,32))return IOERR;
 if(((u32(*)(void*))0x0802443d)(p))return BAD;
 for(u32 i=0;i<15;i++)if(p[i+4]>cap59(i))return BAD;
 if(job==69){
  for(u32 i=0;i<32;i++)GDATA[32+i]=p[i];
  for(u32 i=0;i<17;i++)GDATA[i]=i<15?p[i+4]:(pcFlags(p)>>(i-15))&1;
  return OK;
 }
 if(W.pos!=17)return BAD;
 for(u32 i=0;i<32;i++)if(p[i]!=GDATA[32+i])return LOCK;
 for(u32 i=0;i<17;i++)if(GDATA[i]>cap59(i))return BAD;
 for(u32 i=0;i<15;i++)p[4+i]=GDATA[i];
 u32 flags=GDATA[15]+2*GDATA[16];
 if(flags!=pcFlags(p)){
  u32 old=BUF->prog[3];
  if(old && old!=~0u && !(p[24]=='M'&&p[25]=='T'&&p[26]==1&&p[27]<4))return LOCK;
  p[24]='M';p[25]='T';p[26]=1;p[27]=flags;
 }
 u32 diff=0;
 for(u32 i=0;i<32;i++)diff|=p[i]^GDATA[32+i];
 if(!diff)return OK;
 /* Never erase a sector shared with unrecognised data. */
 for(u32 i=32;i<4096;i+=32){
  if(READ(i,p+32,32))return IOERR;
  if(!erased(p+32,32))return LOCK;
 }
 CALL(0x112a4,0);
 u32 err=((u32(*)(u32))0x0801133d)(0);
 if(!err)err=WRITE(0,p,32);
 CALL(0x112a4,1);
 if(err||READ(0,p+32,32))return IOERR;
 for(u32 i=0;i<32;i++)if(p[i]!=p[i+32])return IOERR;
 return OK;
}
