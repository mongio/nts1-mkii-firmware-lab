/* MTXT-1 preset storage. Two 4 KiB sectors per slot. Only the storage task
   owns this buffer, reused from stock sector read/modify/write. */
typedef struct {
 u32 magic,slot,gen,prog[128],rhythm,crc,done;
} Record;
_Static_assert(sizeof(Record)==536,"preset layout");
#define BUF ((Record*)0x2400e534)
#define PROG ((volatile u32*)0x20004290)
#define BUS B(0x24001e44)
#define READ ((u32(*)(u32,void*,u32))0x080112e5)
#define WRITE ((u32(*)(u32,const void*,u32))0x08011311)
#define CHECK ((u32(*)(void*))0x08024469)
#define MAGIC 0x3150544du
#define DONE 0x454e4f44u
enum {OK=128,EMPTY,LOCK,IOERR,BUSY,BAD};
static u32 checksum(Record *p){
 u32 c=~0u;
 for(u32 i=0;i<528;i++){
  c^=((u8*)p)[i];
  for(u32 j=0;j<8;j++)c=(c>>1)^((0-(c&1))&0xedb88320u);
 }
 return ~c;
}
static u32 erased(const void *p,u32 len){
 for(u32 i=0;i<len;i++)if(((const u8*)p)[i]!=255)return 0;
 return 1;
}
static u32 valid(Record *p,u32 slot){
 return p->magic==MAGIC && p->slot==slot && p->gen && p->done==DONE
     && checksum(p)==p->crc && !CHECK(p->prog);
}
static u32 tailBlank(u32 a){
 u32 *tmp=(u32*)(BUF+3);
 for(u32 i=sizeof(Record);i<4096;){
  u32 n=4096-i;if(n>128)n=128;
  if(READ(a+i,tmp,n)||!erased(tmp,n))return 0;
  i+=n;
 }
 return 1;
}
/* Shared driver scratch. All flash work stays on the storage task.
   A stock operation can invalidate staging. Confirm magic and CRC before use. */
typedef struct {u32 tag,pos,slot,mode,state; Record data;} Link58;
#define W (*(volatile Link58*)(0x2400e534+2304))
#define LINK58 0x58543538u
/* Written by us, complete or cut short by a power loss. */
static u32 ours(Record *p){
 return p->magic==MAGIC||erased(p,sizeof *p);
}
static u32 operate(u32 job,u32 remote){
 u32 slot=(job-1)&31,base=0x30000+8192*slot;
 Record *x=BUF,*y=BUF+1;
 if(READ(base,x,sizeof *x)||READ(base+4096,y,sizeof *y))return IOERR;
 u32 vx=valid(x,slot),vy=valid(y,slot);
 u32 newest=vy && (!vx||y->gen>x->gen);
 Record *last=BUF+newest;
 if(job<=32){
  if(!vx&&!vy)return erased(x,sizeof *x)&&erased(y,sizeof *y)?EMPTY:BAD;
  if(remote==65){
   for(u32 i=0;i<536;i++)((volatile u8*)&W.data)[i]=((u8*)last)[i];
   return OK;
  }
  /* Never import the autosave generation or its reserved field. */
  u32 ext=last->prog[127];
  last->prog[126]=PROG[126];last->prog[127]=PROG[127];
  u32 rhythm=last->rhythm;
  BUS&=~3; /* Match native load before DSP dispatch. */

  if(((u32(*)(void*,u32))0x0805972d)(last->prog,2))return 134;
  *(volatile u32*)0x2400f580=rhythm;
  if((ext>>11)==(0x474c5000u>>11) && (ext&3)<3){
   GD.time=(ext>>3)&127;GD.curve=(ext>>2)&1;X.legato=1+((ext>>10)&1);GD.mode=ext&3;
  }else{GD.mode=GD.curve=X.legato=0;GD.time=32;}
  return OK;
 }
 /* The first save needs two sectors free of foreign data. From then on a
    valid copy proves that both belong to this slot, so a damaged twin is an
    interrupted write or erase and can be recycled. */
 if(!vx&&!vy&&!(ours(x)&&ours(y)&&tailBlank(base)&&tailBlank(base+4096)))return LOCK;
 u32 which=(vx||vy)?1-newest:0;
 u32 a=base+4096*which,blank=erased(BUF+which,sizeof *x)&&tailBlank(a);
 if(a<0x30000||a>=0x70000)return LOCK;
 Record *p=BUF+2;
 p->magic=MAGIC;p->slot=slot;p->gen=(vx||vy)?last->gen+1:1;
 if(!p->gen)return LOCK;
 if(remote==68){
  Record *tmp=BUF+3;
  for(u32 i=0;i<536;i++)((u8*)tmp)[i]=((volatile u8*)&W.data)[i];
  if(tmp->slot>=32||!valid(tmp,tmp->slot)||((u8*)tmp->prog)[0x142]>24)return BAD;
  for(u32 i=0;i<128;i++)p->prog[i]=tmp->prog[i];
  p->rhythm=tmp->rhythm;
 }else{
 for(u32 i=0;i<128;i++)p->prog[i]=PROG[i];
 p->rhythm=*(volatile u32*)0x2400f580;
 if(CHECK(p->prog))return BAD;

 for(u32 i=0;i<128;i++)if(p->prog[i]!=PROG[i])return BUSY;
 /* Store KEYS even when panel selection bypassed Korg dispatch. */
 ((u8*)p->prog)[0x142]=S.selection;
 p->prog[127]=0x474c5000u|GD.mode|(GD.curve<<2)|(GD.time<<3)|(legato63()<<10);
 }
 p->done=DONE;
 p->crc=checksum(p);
 /* Blank destinations do not need an erase. Never erase the newest copy. */
 CALL(0x112a4,0);
 u32 err=0;
 if(!blank)err=((u32(*)(u32))0x0801133d)(a>>12);
 if(!err)err=WRITE(a,p,532);
 Record *verify=BUF+which;
 if(!err)err=READ(a,verify,532);
 if(!err)for(u32 i=0;i<532;i++)if(((u8*)verify)[i]!=((u8*)p)[i])err=1;
 if(!err)err=WRITE(a+532,&p->done,4);
 CALL(0x112a4,1);
 if(err||READ(a,verify,sizeof *p)||!valid(verify,slot)||verify->gen!=p->gen)return IOERR;
 return OK;
}

ENTRY void work55(void){
 u32 job=S.job;
 if(!job||job>71)return;
 u32 remote=job>64?job:0;
 if(remote==71){if(S.pad>=32){S.job=0;return;}job=S.pad+1;}else if(remote){
  if(W.tag!=LINK58||W.slot>=32||W.mode!=job||W.state!=9){S.job=0;return;}
  if(remote>68){S.job=0;return;}
  job=1+W.slot+(remote>=67?32:0);
 }
 u32 ipsr,pri,mask;
 __asm volatile("mrs %0,ipsr\n mrs %1,basepri\n mrs %2,primask":"=r"(ipsr),"=r"(pri),"=r"(mask));
 if(ipsr||pri||mask||*(volatile u32*)0x24001a58!=0x0803c174||
    (*(volatile u32*)0x24001e3c&0x61000)!=0x61000||(BUS&3)||
    ((remote!=65)&&(RUN||HELD||B(0x2400f725)))){
  if(remote==71)S.job=0;else if(remote){W.state=BUSY-OK;S.job=0;}else S.job=BUSY;
  return;
 }
 BUS|=3;
 u32 result=operate(job,remote);
 if(remote==65 || job>32 || (result!=OK && result!=134))BUS&=~3;
 if(remote){
  if(remote==71){S.job=0;return;} W.state=result-OK;W.pos=0;S.job=0;
 }else S.job=result;
}
TAIL void wait55(void){
 __asm volatile("push {r0,r1,r2,lr}\n bl work55\n pop.w {r0,r1,r2,lr}\n ldr pc,=0x0800bb01\n .ltorg");
}
