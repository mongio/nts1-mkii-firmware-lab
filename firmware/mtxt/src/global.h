/* Korg 1.03 GLOB (32 bytes). Keep active RAM untouched until reboot. */
#define GL ((volatile u8*)0x240001b8)
static u32 pcFlags(volatile u8 *g){
 return g[24]=='M'&&g[25]=='T'&&g[26]==1&&g[27]<12?g[27]:1;
}
static void panelPC(u32 slot){
 if(pcFlags(GL)&2){
  u8 packet[2]={192|(GL[15]&15),slot};
  ((void(*)(u8*,u32,u32))0x5a9d)(packet,2,2);
  if(!GL[14])((void(*)(u8*,u32,u32))0x5a9d)(packet,2,1);
 }
}
/* The latest Program Change waits here until notes, ARP and SEQ are idle. */
ENTRY void pc59(u32 slot){
 if(slot<32 && (pcFlags(GL)&1))X.pc=slot+1;
}
static void queued66(void){
 u32 slot=X.pc;
 if(slot && !S.job && !S.pending && !R.page && !RUN && !HELD && !B(0x2400f725)){
  X.pc=0;S.pad=slot-1;S.job=71;
 }
}
/* Input already filtered by short RX, route and channel. Preserve CC path. */
TAIL void dispatch59(void){
 __asm volatile("cmp r3,#176\n beq 1f\n cmp r3,#192\n bne 2f\n ldrb r0,[r0,#1]\n bl pc59\n 2: ldr pc,=0x4821\n 1: ldr pc,=0x4879\n .ltorg");
}

/* Global setup only. Preserve 15 = CAL and 16 = calibration result.
   Slots 17 and 18 are UI indices only, never GLOB byte offsets. */
#define MENU ((volatile u8*)0x2400e52c)
static u32 setup60(void){return ((u32(*)(void))0x0803bca5)()==5;}
static u32 writable60(void){
 u32 w=*(volatile u32*)(GL+24);
 return !w||w==~0u||(GL[24]=='M'&&GL[25]=='T'&&GL[26]==1&&GL[27]<12);
}
ENTRY void type60(u32 a,u32 k,int delta){
 if(!setup60()||(MENU[3]&0x38)||!delta)return;
 u32 old=MENU[2];
 if(old==16){CALL(0x1a5d0,a,k,delta);return;}
 int pos=old==15?18:old>=17?old-2:old;
 int next=pos+delta;
 next=next<0?0:next>18?18:next;
 u32 dest=next==18?15:next>=15?next+2:next;
 if(dest<=14){
  CALL(0x1a5d0,a,k,(int)dest-(int)old);return;
 }
 *(volatile unsigned short*)MENU=0xffff;
 MENU[2]=dest;
 MENU[3]=(MENU[3]&~2u)|1;
}
ENTRY void pot60(u32 a,u32 k,u32 value){
 u32 n=MENU[2];
 if(n<17){CALL(0x1a63c,a,k,value);return;}
 if(n>19||k!=2||!setup60()||(MENU[3]&0x38)||!writable60())return;
 u32 mask=1u<<(n-17),f=pcFlags(GL);
 if(n==19)f=(f&3)|(((value*3)>>14)<<2);
 else f=(f&~mask)|((value&8192)?mask:0);
 GL[24]='M';GL[25]='T';GL[26]=1;GL[27]=f;
 MENU[3]|=1;
}
ENTRY void draw60(u32 n){
 char label[6]={0};
 if(n>=17){
  if(n>19||!writable60()){display("LoCK");return;}
  if(n==19){
   u32 mode=pcFlags(GL)>>2;
   ((void (*)(const char*,u32,u32,u32))0x0801959d)(mode==2?"Soft":mode?"CtCH":"JUMP",4,0,0);return;
  }
  label[0]='P';label[1]='C';label[2]='.';label[3]=n==17?'r':'t';
  label[4]='0'+((pcFlags(GL)>>(n-17))&1);
 }else{
  const char *s=((const char*const*)0x080444c8)[n];
  if(!s[0])return;
  for(u32 j=0;j<3;j++)label[j]=s[j];
  if(n<15){label[3]='.';label[4]="0123456789ABCDEF"[GL[4+n]&15];}
 }
 ((void (*)(const char*,u32,u32,u32))0x0801959d)(label,5,0,0);
}
