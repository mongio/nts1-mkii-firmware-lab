/* Top eight physical key slots. Keep all 24 latched pitches. */
typedef struct {u8 swing:5,mode:3; u8 amount;} Settings;
typedef struct {u8 page:2,hits:3,reserved:3; u8 step,pitch,velocity; Settings arp,seq;} Rhythm;
#define CFG (R.page==3?&R.seq:&R.arp)
#define Q ((volatile u8*)0x2400f700)
_Static_assert(sizeof(Rhythm)==8,"RAM");
#define R (*(volatile Rhythm*)0x2400f57c)
#define DOWN B(0x24000186)
#define EDIT B(0x240001b3)
#define ARP B(0x2400f540)
#define LENG B(0x2400f542)
#define TAIL __attribute__((used,naked))
/* Keep the original argument registers when resuming the mirrored handlers. */
TAIL void old_key(u32 a,u32 k,u32 down){
 __asm volatile("cmp r1,#8\n push.w {r3-r9,lr}\n ldr pc,=0x0805827f\n .ltorg");
}
TAIL void old_type(u32 a,u32 k,int delta){
 __asm volatile("push {r4-r6,lr}\n ldr r4,=0x24000180\n ldr pc,=0x080586d9\n .ltorg");
}
TAIL void old_pot(u32 a,u32 k,u32 v){
 __asm volatile("cmp r1,#2\n push.w {r4-r10,lr}\n ldr pc,=0x08058917\n .ltorg");
}
TAIL void old_timer(void){
 __asm volatile("push {r4-r7,lr}\n ldr r4,=0x24000180\n ldr pc,=0x08057f95\n .ltorg");
}
