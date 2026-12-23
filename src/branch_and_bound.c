// Branch-and-bound, version 3.  Certifies  sup over triangle instances with n = m+1 buyers of OPT/AR <= TARGET.
// Reductions (proved in the write-up): top buyer = TRI(inf); lowest buyer deterministic; best reserve at an atom.
// Box parameters: (v_k,a_k), k=1..m-1, coordinates x=v/(1+v), y=a/(1+a); the lowest buyer's value w is swept in 1-D.
// Bounds on a box (lower corner instance I_lo, L = AR*(I_lo), Psi_lo(x) = x + int_x^inf P2_lo):
//   for w in [lo,hi]:  AR >= Lw = max(L, Psi_lo(lo));
//   (i)  OPT/AR <= 1/Lw + sum_k sbar_{k-1} min(cbar_k/Lw,1) + sbar_{m-1} min(hi/Lw,1)
//   (ii) OPT/AR <= (1 + R_1)/Lw,  R_m = hi,  R_k = max_{a in {alo,ahi}} vhi (a + R_{k+1})/(vhi + a)   [exact sup of OPT over the box]
//   (iii) Lw >= L0  =>  covered by induction on n.
// Integrals are bounded below by midpoint rule minus remainder (f'' >= -K(K-1)/(16 t^2)) or right-endpoint sums.
// Splitting dimension is chosen heuristically (does not affect soundness).
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <time.h>
#define MAXB 7
#define MAXD (2*MAXB)
static FILE*dumpf=NULL; static int m, mm, d, NMAX=128; static double TARGET, L0, HQ=0.01;
typedef struct { double lo[MAXD], hi[MAXD]; } Box;
static int LOGC=0;   // coordinate map: 0: v = x/(1-x);  1: v = exp(x/(1-x)) - 1
static inline double inv(double x){ if(x>=1.0) return INFINITY; double e=x/(1.0-x); if(!LOGC) return e; return e>600.0? 1e260 : expm1(e); }      // lower ends
static inline double invhi(double x){ if(x>=1.0) return INFINITY; double e=x/(1.0-x); if(!LOGC) return e; return e>600.0? INFINITY : expm1(e); }  // upper ends
static int cmpdesc(const void*a,const void*b){ double x=((const double*)a)[0],y=((const double*)b)[0]; return (x<y)-(x>y); }
static int nb; static double B[MAXB][2];
static void set_lower(const double*vlo,const double*alo){ nb=0; for(int k=0;k<mm;k++) if(vlo[k]>0 && alo[k]>0){ B[nb][0]=vlo[k]; B[nb][1]=alo[k]; nb++; } qsort(B,nb,sizeof(B[0]),cmpdesc); }
static double seg_lb(double lo,double hi,int npan){
  if(hi<=lo) return 0; int K=1,k=0; while(k<nb && B[k][0]>=hi){K++;k++;}
  if(k==0) return 0;
  double h=(hi-lo)/npan, c2=K*(K-1)/16.0/24.0*h*h, sum=0;
  for(int p=1;p<=npan;p++){ double tl=lo+h*(p-1), tr=lo+h*p, best=0;
    for(int pass=0;pass<2;pass++){ double t=pass?0.5*(tl+tr):tr;
      double u=1.0/(t+1.0), q0=1.0-u, q1=u, p2=0.0;                    // P[0], P[exactly 1], P[>=2] exceed t: only positive terms are added to p2
      for(int j=0;j<k;j++){ double uj=B[j][1]/(t+B[j][1]); p2+=q1*uj; q1=q1*(1.0-uj)+q0*uj; q0*=(1.0-uj); }
      if(pass){ if(tl<=0) continue; p2-=c2/(tl*tl); }
      if(p2>best) best=p2; }
    sum+=best; }
  return sum*h;
}
static double seg_geo(double lo,double hi,int N){    // same lower bound, panels refined geometrically on long ranges; the far tail is dropped (valid: integrand >= 0)
  if(hi<=lo) return 0; if(lo>0 && hi<=2*lo) return seg_lb(lo,hi,N);
  double sum=0,a=lo; int n2=N/8; if(n2<4)n2=4;
  if(a<=0){ double p=hi<1.0?hi:1.0; sum+=seg_lb(0,p,N); a=p; }
  while(a<hi && a<1e12){ double b=2*a<hi?2*a:hi; sum+=seg_lb(a,b,n2); a=b; }
  return sum;
}
static double ARstar_lb(int N){
  double L=1.0, I=0.0;
  for(int k=0;k<nb;k++){ double r=B[k][0];
    if(k>0 && B[k-1][0]>r) I+=seg_geo(r,B[k-1][0],N);
    double pm=1.0/(r+1.0); for(int j=0;j<=k;j++){ double uj=B[j][1]/(r+B[j][1]); pm+=(1.0-pm)*uj; }   // P[max >= r], accumulated without cancellation
    double ar=r*pm+I; if(ar>L) L=ar; }
  return L*(1.0-1e-9)-1e-10;
}
static double J_at(double x,int N){            // lower bound of int_x^inf P2_lo
  double top=nb>0?B[0][0]:0.0, J=0; if(x>=top) return 0;
  double hi=top; for(int k=1;k<=nb;k++){ double lo2=(k<nb && B[k][0]>x)?B[k][0]:x; if(lo2<hi){ int np=(int)ceil((hi-lo2)/HQ); if(np<1)np=1; if(np>N)np=N; J+=seg_geo(lo2,hi,np);} hi=lo2; if(lo2<=x) break; }
  return J;
}
static double optsup(const double*vhi,const double*alo,const double*ahi,double whi){   // exact sup of OPT-1 over the box
  double R=whi;
  for(int k=mm-1;k>=0;k--){ double best=0;
    for(int e=0;e<2;e++){ double a=e?ahi[k]:alo[k], v=vhi[k], val;
      if(isinf(v)&&isinf(a)) val=INFINITY; else if(isinf(v)) val=a+R; else if(isinf(a)) val=v; else val=v*(a+R)/(v+a);
      if(val>best) best=val; }
    R=best; }
  return R;
}
static long nboxes=0, ncert=0, ninduct=0, nfail=0, nempty=0, nsteps=0; static double minw=1.0, vol_done=0;
static double f_whi, f_wlo;                    // where the sweep failed
static int certify(const double*vlo,const double*vhi,const double*alo,const double*ahi, int N, double w){
  for(int k=0;k+1<mm;k++) if(vhi[k]<vlo[k+1]) { nempty++; return 1; }
  set_lower(vlo,alo);
  double L=ARstar_lb(N);
  if(L>=L0){ ninduct++; return 1; }
  double cbar[MAXB], sbar[MAXB+1]; sbar[0]=1.0;
  for(int k=0;k<mm;k++){
    if(isinf(vhi[k])&&isinf(ahi[k])) cbar[k]=INFINITY; else if(isinf(vhi[k])) cbar[k]=ahi[k]; else if(isinf(ahi[k])) cbar[k]=vhi[k]; else cbar[k]=vhi[k]*ahi[k]/(vhi[k]+ahi[k]);
    sbar[k+1]=sbar[k]*(isinf(vhi[k])?1.0:(isinf(alo[k])?0.0:vhi[k]/(vhi[k]+alo[k]))); }
  double slast=sbar[mm];
  double W=vhi[mm-1], top=nb>0?B[0][0]:0.0, cur=W, J=0.0, dmin=0.2*w; if(dmin<1e-9)dmin=1e-9;
  if(!isinf(W) && W<top) J=J_at(W,N);
  double step=isinf(cur)?0:0.25*cur;
  for(int guard=0;guard<200000;guard++){
    double lo;
    double big=1.001*L0+1e-6;
    if(isinf(cur)) lo=fmax(top,big);
    else { lo=cur-step; if(lo<0)lo=0;
      if(cur>top){ if(cur>big && lo>big) lo=big; if(lo<top) lo=top; }
      else { if(cur>big && lo>big) lo=big; for(int k=0;k<nb;k++) if(B[k][0]<cur){ if(lo<B[k][0]) lo=B[k][0]; break; } } }
    double Jlo=J;
    if(!(cur>top)) { int npan=(int)ceil((cur-lo)/HQ); if(npan<1)npan=1; if(npan>48)npan=48; Jlo=J+seg_geo(lo,cur,npan); }
    double psi=(lo+Jlo)*(1.0-1e-9)-1e-10, Lw=psi>L?psi:L; int ok;
    if(Lw>=L0) ok=1;
    else { double ub=1.0/Lw; for(int k=0;k<mm;k++){ double t=cbar[k]/Lw; if(t>1)t=1; ub+=sbar[k]*t; }
           double t=cur/Lw; if(t>1)t=1; ub+=slast*t;
           if(ub>TARGET && !isinf(cur)){ double ub2=(1.0+optsup(vhi,alo,ahi,cur))/Lw; if(ub2<ub) ub=ub2; }
           ub=ub*(1.0+1e-9)+1e-10; ok=(ub<=TARGET); }
    nsteps++;
    if(ok){ if(psi<=L || lo<=0) return 1;
            J=Jlo; cur=lo; step=(isinf(step)||step==0)?0.25*cur:step*2; if(step>0.25*cur)step=0.25*cur; if(step<dmin)step=dmin; }
    else { f_whi=cur; f_wlo=lo; if(isinf(cur)) return 0; if(step<=dmin) return 0; step*=0.5; if(step<dmin)step=dmin; }
  }
  f_whi=cur; f_wlo=0; return 0;
}
static void corners(const Box*b,double*vlo,double*vhi,double*alo,double*ahi){
  for(int k=0;k<mm;k++){ vlo[k]=inv(b->lo[2*k]); vhi[k]=invhi(b->hi[2*k]); alo[k]=inv(b->lo[2*k+1]); ahi[k]=invhi(b->hi[2*k+1]); } }
static int choose_dim(const Box*b){             // heuristic: the split whose worse child has the smallest bound (ii) at the failing w
  double vlo[MAXB],vhi[MAXB],alo[MAXB],ahi[MAXB]; corners(b,vlo,vhi,alo,ahi);
  int wd=0; double w=0; for(int i=0;i<d;i++){ double wi=b->hi[i]-b->lo[i]; if(wi>w){w=wi;wd=i;} }
  if(isinf(f_whi)) return wd; for(int k=0;k<mm;k++) if(isinf(vhi[k])||isinf(ahi[k])) return wd;
  int N=16; set_lower(vlo,alo); double L=ARstar_lb(N), psi=f_wlo+J_at(f_wlo,N), Lw=psi>L?psi:L;
  double O=1.0+optsup(vhi,alo,ahi,f_whi), base=O/Lw, bestscore=1e300; int bd=wd;
  for(int i=0;i<d;i++){ double wi=b->hi[i]-b->lo[i]; if(wi<0.02*w) continue;
    Box c=*b; double mid=0.5*(b->lo[i]+b->hi[i]);
    c.hi[i]=mid; double v2[MAXB],V2[MAXB],a2[MAXB],A2[MAXB]; corners(&c,v2,V2,a2,A2);
    double uA=(1.0+optsup(V2,a2,A2,f_whi))/Lw;                              // child with upper end lowered
    c=*b; c.lo[i]=mid; corners(&c,v2,V2,a2,A2); set_lower(v2,a2);
    double L2=ARstar_lb(N), p2=f_wlo+J_at(f_wlo,N), Lw2=p2>L2?p2:L2;
    double uB=(1.0+optsup(V2,a2,A2,f_whi))/Lw2;                             // child with lower end raised
    double sc=uA>uB?uA:uB; if(sc<bestscore){bestscore=sc;bd=i;} }
  (void)base; return bd;
}
int main(int argc,char**argv){
  m=atoi(argv[1]); mm=m-1; TARGET=atof(argv[2]); L0=atof(argv[3]); double secs=atof(argv[4]);
  double x0lo=atof(argv[5]), x0hi=atof(argv[6]); double WMIN=atof(argv[7]); NMAX=atoi(argv[8]); const char*ck=(argc>9 && argv[9][0])?argv[9]:NULL; int smart=argc>10?atoi(argv[10]):1; LOGC=argc>11?atoi(argv[11]):0;
  d=2*mm;
  size_t cap=1<<20, top=0; Box*st=malloc(cap*sizeof(Box)); double tused=0;
  FILE*f=ck?fopen(ck,"rb"):NULL;
  if(f){ long hdr[6]; double hd[3]; size_t n; if(fread(hdr,sizeof(long),6,f)!=6||fread(hd,sizeof(double),3,f)!=3||fread(&n,sizeof(size_t),1,f)!=1) return 2;
    nboxes=hdr[0];ncert=hdr[1];ninduct=hdr[2];nfail=hdr[3];nempty=hdr[4];nsteps=hdr[5]; vol_done=hd[0]; minw=hd[1]; tused=hd[2];
    while(cap<n+2) cap*=2; st=realloc(st,cap*sizeof(Box)); if(n && fread(st,sizeof(Box),n,f)!=n) return 2; top=n; fclose(f); }
  else { Box root; memset(&root,0,sizeof(root)); for(int i=0;i<d;i++){root.lo[i]=0;root.hi[i]=1;} root.lo[0]=x0lo; root.hi[0]=x0hi; st[top++]=root; }
  if(getenv("DUMP")) dumpf=fopen(getenv("DUMP"),"w");
  clock_t t0=clock();
  while(top>0){
    if((nboxes&0x3FF)==0 && (double)(clock()-t0)/CLOCKS_PER_SEC>secs) break;
    Box b=st[--top]; nboxes++;
    double w=0; int wd=0; for(int i=0;i<d;i++){ double wi=b.hi[i]-b.lo[i]; if(wi>w){w=wi;wd=i;} }
    int N=(int)(0.5/w); if(N<8)N=8; if(N>NMAX)N=NMAX;
    double vlo[MAXB],vhi[MAXB],alo[MAXB],ahi[MAXB]; corners(&b,vlo,vhi,alo,ahi);
    if(certify(vlo,vhi,alo,ahi,N,w)){ if(dumpf) fprintf(dumpf,"%.9g %.9g %.9g %.9g\n",b.lo[0],b.hi[0],b.lo[1],b.hi[1]); ncert++; double vv=1; for(int i=0;i<d;i++) vv*=b.hi[i]-b.lo[i]; vol_done+=vv; continue; }
    if(w<WMIN){ nfail++; continue; }
    if(w<minw)minw=w;
    if(smart) wd=choose_dim(&b);
    double mid=0.5*(b.lo[wd]+b.hi[wd]);
    if(top+2>cap){cap*=2; st=realloc(st,cap*sizeof(Box));}
    Box c1=b,c2=b; c1.hi[wd]=mid; c2.lo[wd]=mid; st[top++]=c1; st[top++]=c2;
  }
  tused+=(double)(clock()-t0)/CLOCKS_PER_SEC;
  if(ck){ f=fopen(ck,"wb"); long hdr[6]={nboxes,ncert,ninduct,nfail,nempty,nsteps}; double hd[3]={vol_done,minw,tused};
    fwrite(hdr,sizeof(long),6,f); fwrite(hd,sizeof(double),3,f); fwrite(&top,sizeof(size_t),1,f); fwrite(st,sizeof(Box),top,f); fclose(f); }
  double rem=0; for(size_t i=0;i<top;i++){ double vv=1; for(int j=0;j<d;j++) vv*=st[i].hi[j]-st[i].lo[j]; rem+=vv; }
  printf("coord=%d ",LOGC); printf("n=%d target=%.6f L0=%.3f: boxes=%ld certified=%ld (induction %ld, empty %ld) uncertified=%ld sweep_steps=%ld stack=%zu vol_done=%.6g vol_left=%.3g min_width=%.2e cpu=%.1fs %s\n",
    m+1,TARGET,L0,nboxes,ncert,ninduct,nempty,nfail,nsteps,top,vol_done,rem,minw,tused, top==0&&nfail==0?"COMPLETE":"INCOMPLETE");
  return 0;
}
