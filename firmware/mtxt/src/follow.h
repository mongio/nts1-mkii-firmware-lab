/* Atomic SysEx focus. Only the most recent display change is queued. */
static void focus65(u32 field,u32 v){
 if(R.page||DOWN||S.job||S.pending>=93||(S.pending&&S.pending<32))return;
 S.pad=v;S.pending=64+field;
}
static u32 section(void){return ((u32(*)(void))0x0801a1f1)();}
static void follow(void){
 u32 p=S.pending,v=S.pad;
 S.pending=0;
 /* Transport belongs to the panel task. Use the same initialisation
    as the physical button. Source 2 prevents a MIDI transport echo. */
 if(DOWN||S.job||R.page>=5||section()>6)return;
 if(p==93||p==94){
  u32 playing=B(0x2400f725);
  if(p==93){if(playing)CALL(0x1f988,2);return;}
  if(!playing&&(B(0x2400f6e0)&15)&&!(B(0x24001e44)&3)){
   if(RUN)stop4();
   F(0x1f910)();
   CALL(0x1f92c,1,2);
  }
  return;
 }
 if(p<64||p>=93||R.page)return;
 u32 n=p-64;
 if(n>=26)n=18+(n-26)*2;
 /* 0..5 base, 6..17 main A/B, 18..23 secondary A/B, 24..25 mix */
 u32 i=n<6?n:n<18?(n-6)/2:n<24?(n-18)/2:n-20;
 u32 target=((const u8[]){1,3,2,4,5,6})[i];
 u32 alt=n>=24?2:n>=18;
 if(section()!=target || n<6 || alt!=R.reserved){
  if(!((u32(*)(u32,u32))0x0801a169)(target,1))return;
 }
 R.reserved=alt;
 if(p>=90){
  display(i==0?"LFO ":i==1?"SWEP":"trEM");return;
 }
 if(n<6)return;
 char label=n>=24?'b':n&1?'b':'A';
 if(n==19||n==21||n>=24){
  u32 positive=v>64;
  label=!positive?(n==19?'P':n==21?'u':'d'):(n==19?'S':n==21?'d':'U');
  v=positive?((v-64)*100+31)/63:((64-v)*100+32)/64;
  if(!v){display(n>=24?"bALn":"   0");return;}
 }
 char text[5]={label,v>=100?'1':' ',v>=10?'0'+v/10%10:' ','0'+v%10,0};
 display(text);
}
static u32 secondary(u32 k,u32 value){
 u32 a=R.reserved;
 if(!a||R.page||DOWN||k<1||k>2)return 0;
 u32 m=section(),id;
 if(a==1&&m>=1&&m<=3)id=(m-1)*6+2+k;
 else if(a==2&&k==2&&(m==5||m==6))id=m*5+1;
 else return 0;
 knob65(id<<8,value>>4,0,1);
 return 1;
}
