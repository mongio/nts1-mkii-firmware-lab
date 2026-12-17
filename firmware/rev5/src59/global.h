/* Korg 1.03 GLOB (32 bytes). Keep active RAM untouched until reboot. */
#define GL ((volatile u8*)0x240001b8)
static u32 pcFlags(volatile u8 *g){
 return g[24]=='M'&&g[25]=='T'&&g[26]==1&&g[27]<4?g[27]:1;
}
static void panelPC(u32 slot){
 if(pcFlags(GL)&2){
  u8 packet[2]={192|(GL[15]&15),slot};
  ((void(*)(u8*,u32,u32))0x5a9d)(packet,2,2);
  if(!GL[14])((void(*)(u8*,u32,u32))0x5a9d)(packet,2,1);
 }
}
ENTRY void pc59(u32 slot){
 if(slot<32 && (pcFlags(GL)&1) && !S.job && !S.pending && !R.page && !RUN && !HELD){
  S.pad=slot;S.job=71;
 }
}
/* Input already filtered by short RX, route and channel. Preserve CC path. */
TAIL void dispatch59(void){
 __asm volatile("cmp r3,#176\n beq 1f\n cmp r3,#192\n bne 2f\n ldrb r0,[r0,#1]\n bl pc59\n 2: ldr pc,=0x4821\n 1: ldr pc,=0x4879\n .ltorg");
}
