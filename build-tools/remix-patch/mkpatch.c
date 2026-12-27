/* mkpatch SRC DST OPS LIT -- block matches of DST in SRC or earlier DST: ops are (u32 lit, u32 len, u32 from) little endian;
 * from < srclen: the source, otherwise srclen + place in DST */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
static uint8_t*rd(const char*p,size_t*n){FILE*f=fopen(p,"rb");fseek(f,0,2);*n=ftell(f);rewind(f);uint8_t*b=malloc(*n+64);fread(b,1,*n,f);fclose(f);return b;}
#define W 32
#define HB 23
static uint32_t h(const uint8_t*p){uint64_t x=0;for(int i=0;i<W;i+=8){uint64_t v;memcpy(&v,p+i,8);x=(x^v)*0x9E3779B97F4A7C15ull;x^=x>>29;}return x>>(64-HB);}
int main(int c,char**v){size_t ns,nd;uint8_t*s=rd(v[1],&ns),*d=rd(v[2],&nd);size_t n=ns+nd;uint8_t*a=malloc(n+64);memcpy(a,s,ns);memcpy(a+ns,d,nd);
 int32_t*t=malloc(sizeof(int32_t)<<HB);memset(t,255,sizeof(int32_t)<<HB);
 for(size_t i=0;i+W<=ns;i+=4)t[h(a+i)]=i;
 FILE*o=fopen(v[3],"wb"),*l=fopen(v[4],"wb");size_t i=ns,lit=ns,ins=ns,nl=0,no=0;
 while(i<n){ while(ins+W<=i){t[h(a+ins)]=ins;ins+=4;}
  size_t bl=0,bf=0; if(i+W<=n){ size_t same=i-ns<ns?i-ns:n; if(same<n&&!memcmp(a+same,a+i,W)){bf=same;while(i+bl<n&&a[bf+bl]==a[i+bl]&&bf+bl<ns)bl++;}
   int32_t p=t[h(a+i)]; if(p>=0&&!memcmp(a+p,a+i,W)){size_t k=0;while(i+k<n&&a[p+k]==a[i+k]&&((size_t)p>=ns||p+k<ns)&&k<0x7fffffff)k++;if(k>bl){bl=k;bf=p;}}}
  if(bl>=W){ while(i>lit&&bf>0&&bf!=ns&&a[bf-1]==a[i-1]){bf--;i--;bl++;}
   uint32_t e[3]={i-lit,bl,bf};fwrite(e,12,1,o);fwrite(a+lit,1,i-lit,l);nl+=i-lit;no++;i+=bl;lit=i;} else i++; }
 uint32_t e[3]={n-lit,0,0};fwrite(e,12,1,o);fwrite(a+lit,1,n-lit,l);nl+=n-lit;printf("ops %zu literal %zu of %zu\n",no,nl,nd);}
