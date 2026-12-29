/* fpsrv: raw access to the fingerprint sensor over stdin/stdout, GPIO bit-bang (test tool) */
#include <fcntl.h>
#include <linux/gpio.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <unistd.h>
#include <sys/mman.h>
#include <sched.h>
#include <time.h>
static volatile unsigned *g; /* GPIO 32-63: CLK bit 28, CS 29, MOSI 30, MISO 31 */
#define SET g[0x114/4]
#define CLR g[0x118/4]
#define DIN g[0x210/4]
static int out, in;
static void set(unsigned b, unsigned m){ struct gpio_v2_line_values v={b,m}; if(ioctl(out,GPIO_V2_LINE_SET_VALUES_IOCTL,&v)) perror("set"); }
static unsigned get(void){ struct gpio_v2_line_values v={0,3}; ioctl(in,GPIO_V2_LINE_GET_VALUES_IOCTL,&v); return v.bits; }
static int req(int c,const int*l,int n,unsigned long long f,unsigned long long init){ struct gpio_v2_line_request r={0}; for(int i=0;i<n;i++) r.offsets[i]=l[i]; r.num_lines=n; strcpy(r.consumer,"fpsrv"); r.config.flags=f;
 if(f&GPIO_V2_LINE_FLAG_OUTPUT){ r.config.num_attrs=1; r.config.attrs[0].mask=(1<<n)-1; r.config.attrs[0].attr.id=GPIO_V2_LINE_ATTR_ID_OUTPUT_VALUES; r.config.attrs[0].attr.values=init; }
 if(ioctl(c,GPIO_V2_GET_LINE_IOCTL,&r)){ perror("line"); exit(1);} return r.fd; }
static void rd(void*p,int n){ char*q=p; while(n>0){ int k=read(0,q,n); if(k<=0){ set(0,1|16); exit(0);} q+=k; n-=k; } }
static void wr(const void*p,int n){ const char*q=p; while(n>0){ int k=write(1,q,n); if(k<=0) exit(1); q+=k; n-=k; } }
static unsigned char b[1<<20];
int main(int c,char**v){ int o[]={7,60,61,62,89},i[]={63,15}; int chip=open("/dev/gpiochip0",O_RDWR);
 in=req(chip,i,2,GPIO_V2_LINE_FLAG_INPUT,0); out=req(chip,o,5,GPIO_V2_LINE_FLAG_OUTPUT,4|16); usleep(20000); set(1,1); usleep(5000);
 { struct sched_param p={.sched_priority=20}; sched_setscheduler(0,SCHED_FIFO,&p); mlockall(MCL_CURRENT|MCL_FUTURE); int m=open("/dev/mem",O_RDWR|O_SYNC); g=mmap(0,4096,PROT_READ|PROT_WRITE,MAP_SHARED,m,0x10005000); if(g==MAP_FAILED){perror("mem");return 1;} }
 for(;;){ unsigned char op; unsigned n; rd(&op,1); rd(&n,4);
  if(op=='X'){ if(n>sizeof b) return 2; rd(b,n); struct timespec t0,t1; clock_gettime(CLOCK_MONOTONIC,&t0); CLR=1u<<29; (void)DIN;
    for(unsigned k=0;k<n;k++){ unsigned r=0,o=b[k]; for(int j=7;j>=0;j--){ if(o>>j&1){ CLR=1u<<28; SET=1u<<30; } else CLR=3u<<28&~(1u<<29)|1u<<30; SET=1u<<28; r=r<<1|DIN>>31; } b[k]=r; }
    CLR=1u<<28; (void)DIN; SET=1u<<29; (void)DIN; clock_gettime(CLOCK_MONOTONIC,&t1); if(n>1000) fprintf(stderr,"%u bytes in %ld us\n",n,(t1.tv_sec-t0.tv_sec)*1000000L+(t1.tv_nsec-t0.tv_nsec)/1000); wr(b,n); }
  else if(op=='R'){ set(0,1); usleep(n); set(1,1); usleep(2000); wr("k",1);} 
  else if(op=='D'){ usleep(n); }
  else if(op=='I'){ unsigned char g=get()>>1; wr(&g,1);} } }
