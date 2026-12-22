// hdr3 in.hdr out.f32 W H vmax clampv : crop the upper part of an RGBE panorama (v 0..vmax), resample, soft-clamp the sun, print where it is
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
static float *img; static int W,H;
int main(int c,char**a){ FILE*f=fopen(a[1],"rb"); char l[512]; while(fgets(l,512,f)&&l[0]!='\n'); fgets(l,512,f); sscanf(l,"-Y %d +X %d",&H,&W); img=malloc((size_t)W*H*12); unsigned char*s=malloc(W*4);
 for(int y=0;y<H;y++){ unsigned char h[4]; if(fread(h,1,4,f)!=4) return 1; if(h[0]!=2||h[1]!=2) return 2; for(int ch=0;ch<4;ch++){ int x=0; while(x<W){ int n=fgetc(f); if(n>128){ n-=128; int v=fgetc(f); if(n<0||v<0||x+n>W) return 3; while(n--) s[ch*W+x++]=v; } else { if(n<=0||x+n>W) return 4; if(fread(s+ch*W+x,1,n,f)!=n) return 5; x+=n; } } }
  for(int x=0;x<W;x++){ int e=s[3*W+x]; float k=e?ldexpf(1.f,e-136):0; for(int q=0;q<3;q++) img[((size_t)y*W+x)*3+q]=s[q*W+x]*k; } }
 int w=atoi(a[3]),h=atoi(a[4]); float vm=atof(a[5]),cl=atof(a[6]); double best=0,sx=0,sy=0,sw=0,mean[3]={0},mw=0; for(int y=0;y<H/2+H/40;y++) for(int x=0;x<W;x++){ float*p=img+((size_t)y*W+x)*3; float v=p[0]+p[1]+p[2]; if(v>best) best=v; }
 double cx=0,cy=0; for(int y=0;y<H/2;y++) for(int x=0;x<W;x++){ float*p=img+((size_t)y*W+x)*3; float v=p[0]+p[1]+p[2]; if(v>best*.5){ double t=2*M_PI*x/W; cx+=cos(t)*v; cy+=sin(t)*v; sy+=y*v; sw+=v; } double cw=sin(M_PI*y/H); for(int q=0;q<3;q++) mean[q]+=fmin(p[q],cl)*cw; mw+=cw; }
 printf("%s sun_u %.4f sun_v %.4f peak %.1f mean %.3f %.3f %.3f\n",a[1],fmod(atan2(cy,cx)/(2*M_PI)+1,1),sy/sw/H,best,mean[0]/mw,mean[1]/mw,mean[2]/mw);
 float*o=malloc((size_t)w*h*12); double fx=(double)W/w, fy=H*vm/h; for(int y=0;y<h;y++) for(int x=0;x<w;x++){ double r[3]={0},n=0; for(int j=(int)(y*fy);j<(int)ceil((y+1)*fy);j++) for(int i=(int)(x*fx);i<(int)ceil((x+1)*fx);i++){ double wy=fmin(j+1,(y+1)*fy)-fmax(j,y*fy),wx=fmin(i+1,(x+1)*fx)-fmax(i,x*fx),g=wx*wy; float*p=img+((size_t)(j<H?j:H-1)*W+(i%W))*3; for(int q=0;q<3;q++) r[q]+=fmin(p[q],cl)*g; n+=g; } for(int q=0;q<3;q++) o[((size_t)y*w+x)*3+q]=r[q]/n; }
 FILE*g=fopen(a[2],"wb"); fwrite(o,12,(size_t)w*h,g); fclose(g); return 0; }
