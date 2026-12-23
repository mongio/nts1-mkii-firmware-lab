/* USB SOUND only. F0 7D M T X 01 channel opcode value xor F7.
   Reply opcode = request index, version byte = 65 (response bit).
   Experiment ID 7D is shared. Check the entire signature and direction.
   Channel 127 is accepted only by the read-only firmware query. */
#define RX65 ((volatile u8*)0x4a60)
static void reply5(u32 id,u32 value){
 u8 ch=GL[15]&15;
 u8 msg[]={240,125,77,84,88,65,ch,id,value&127,(65^ch^id^value)&127,247};
 ((void(*)(u8*,u32,u32))0x5a9d)(msg,sizeof msg,2);
}
ENTRY void receive5(u32 field,u32 v);
ENTRY u32 byte65(u32 x){
 volatile u8 *buf=RX65;
 u32 n=buf[0];
 if(x>=248)return 0;
 if(x>=128 && x!=247){buf[0]=x==240;return 0;}
 if(!n)return 0;
 if(n==1){
  if(x!=125){buf[0]=0;return 0;}
  /* Native F0 allocated this per-port parser. No Korg data accepted yet. */
  *(volatile u32*)0x20005c4c=0;
 }
 if(x!=247){
  if(n<10){buf[n]=x;buf[0]=n+1;}else buf[0]=11;
  return 1;
 }
 buf[0]=0;
 if(n==10 && buf[2]==77 && buf[3]==84 && buf[4]==88 && buf[5]==1 &&
    (buf[6]==(GL[15]&15) || (buf[6]==127 && buf[7]==1 && buf[8]==77)) && buf[9]==(1^buf[6]^buf[7]^buf[8])){
  u32 op=buf[7],v=buf[8];
  if(op<3||(op>=48&&op<86))receive5(op,v);
  else if(op>=16&&op<45)focus65(op-16,v);
  else if(op==8&&v<=1){buf[11]=now();buf[10]=v?250:252;}
  else if(op==5&&v==127)GD.mode=2;
  else if(op==6)GD.curve=v>=64;
  else if(op==7)control4(v>>5);
 }
 return 1;
}
TAIL void stream65(void){
 __asm volatile("ldr r3,=0x2400dfed\n ldrb r3,[r3]\n cbnz r3,2f\n"
 "cmp r4,#1\n bne 1f\n mov r0,r6\n bl byte65\n cbnz r0,3f\n"
 "1: ldr pc,=0x46a1\n 2: ldr pc,=0x4629\n 3: ldr pc,=0x4623\n .ltorg");
}

/* Only a matching USB Start/Stop immediately following the editor's
   arm frame requests panel initialisation. All other clocks and transports
   follow the original Korg path, including the Global clock setting. */
ENTRY u32 transport65(u32 x){
 if(RX65[10]!=x)return 0;
 RX65[10]=0;
 if((u8)(now()-RX65[11])>=24)return 0;
 if(!DOWN&&!S.job&&R.page<5&&(!S.pending||(S.pending>=32&&S.pending<93)))
  S.pending=x==250?94:93;
 return 1;
}
TAIL void real65(void){
 __asm volatile("cmp r6,#247\n bls 1f\n cmp r6,#250\n beq 2f\n cmp r6,#252\n bne 3f\n"
 "2: mov r0,r6\n bl transport65\n cbnz r0,4f\n"
 "3: ldr r7,=0x20005c18\n ldrb r5,[r7,#166]\n ldr pc,=0x465f\n"
 "1: ldr pc,=0x4699\n 4: ldr pc,=0x4623\n .ltorg");
}
