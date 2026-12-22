/* Each knob owns a checked 12-byte ITCM gap. Use the actual Korg
   program value, so a remote edit or a preset recall rearms pickup. */
typedef struct {u8 seen,id; U16 raw,prev,last,origin,target;} Knob;
#define KN(k) ((volatile Knob*)((k)==1?0x4ad0:0x4af0))
static void track65(u32 k,u32 x){
 volatile Knob *p=KN(k);
 p->prev=p->seen?p->raw:x;
 p->raw=x;p->seen=1;
}
static u32 scale65(volatile Knob *p,u32 i,u32 x,u32 y,u32 mode){
   u32 a=p->prev;
   if(mode==1){
    if((p->id!=i||p->last!=y)&&(a<y&&x<y&&y-x>2))return 1024;
    if((p->id!=i||p->last!=y)&&(a>y&&x>y&&x-y>2))return 1024;
    p->id=i;p->last=x;
   }else{
    if(p->id!=i||p->last!=y){
     p->origin=a;p->target=y;p->id=i;
    }
    a=p->origin;y=p->target;
    if(!x||x==1023)p->id=0;
    else if(x<a)x=(x*y+a/2)/a;
    else x=y+((x-a)*(1023-y)+(1023-a)/2)/(1023-a);
    p->last=x;
   }
   return x;
}
ENTRY void knob65(u32 key,u32 x,u32 source,u32 show){
 u32 i=key>>8,mode=pcFlags(GL)>>2;
 /* PROG half-word indices for sound, modulation and wet/dry controls. */
 static const u8 offsets[]={0,30,31,32,33,0,0,45,46,47,48,0,0,51,52,53,54,0,0,72,73,0,0,0,100,101,102,0,0,128,129,130,[38]=162};
 if(mode&&i<sizeof offsets&&offsets[i]&&x<=1023){
  volatile Knob *p=KN(i==1||i==3||i==7||i==9||i==13||i==15||i==19||i==24||i==29||i==38?1:2);
  u32 y=((volatile U16*)0x20004290)[offsets[i]];
  if(y<=1023)x=scale65(p,i,x,y,mode);
  if(x>1023)return;
 }
 CALL(DISPATCH,key,x,source,show);
}
