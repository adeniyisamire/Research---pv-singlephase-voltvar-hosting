#include <math.h>
#include <complex.h>
static double interp(double v,const double*x,const double*y,int m){
 if(v<=x[0])return y[0]; if(v>=x[m-1])return y[m-1];
 int i=1; while(v>x[i])i++; return y[i-1]+(y[i]-y[i-1])*(v-x[i-1])/(x[i]-x[i-1]);}
/* mode: 0 none, 1 fixed pf, 2 volt-var, 3 volt-var+volt-watt. returns non-converged step count */
int run(int T,int n,const int*par,const double*zr,const double*zi,const double*C,const double*A,
 const double*P,const double*Q,int mode,double v0,double pf,const double*vvx,const double*vvy,
 double*vm,double*cur,double*pout,double*qout){
 int bad=0; double tn=tan(acos(pf));
 for(int t=0;t<T;t++){
  double q[200]={0},lim[200]; double complex V[200],J[200];
  for(int k=0;k<n;k++){lim[k]=1;V[k]=v0;}
  int it;
  for(it=0;it<3000;it++){
   double p[200],dv=0;
   for(int k=0;k<n;k++){int i=t*n+k; double v=A[i]<lim[k]*C[k]?A[i]:lim[k]*C[k];
     if(mode>=2){double h=sqrt(fmax(C[k]*C[k]-q[k]*q[k],0)); if(h<v)v=h;}
     if(mode==1){if(pf*C[k]<v)v=pf*C[k]; q[k]=-v*tn;}
     p[k]=v; J[k]=-conj(((v-P[i])+I*(q[k]-Q[i]))/V[k]);}
   for(int k=n-1;k>0;k--)J[par[k]]+=J[k];
   for(int k=0;k<n;k++){double complex w=(k?V[par[k]]:v0)-(zr[k]+I*zi[k])*J[k];
     double d=cabs(w-V[k]); if(d>dv)dv=d; V[k]=w;}
   double err=0;
   if(mode>=2)for(int k=0;k<n;k++)if(C[k]>0){double v=cabs(V[k]);
     double d=interp(v,vvx,vvy,4)*C[k]-q[k]; q[k]+=0.15*d; err=fmax(err,fabs(d)/C[k]);
     if(mode==3){double nl= v<=1.06?1.0:(v>=1.10?0.2:1.0-0.8*(v-1.06)/0.04); double e=nl-lim[k]; lim[k]+=0.05*e; err=fmax(err,fabs(e));}}
   if(dv<1e-7&&err<2e-3&&it>1){
     for(int k=0;k<n;k++){vm[t*n+k]=cabs(V[k]);cur[t*n+k]=cabs(J[k]);pout[t*n+k]=p[k];qout[t*n+k]=q[k];}
     break;}
  }
  if(it==3000){bad++; for(int k=0;k<n;k++){vm[t*n+k]=cabs(V[k]);cur[t*n+k]=cabs(J[k]);pout[t*n+k]=A[t*n+k];qout[t*n+k]=q[k];}}
 }
 return bad;}
