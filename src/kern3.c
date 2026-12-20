#include <math.h>
#include <complex.h>
static double ip(double v){const double x[4]={.92,.98,1.02,1.08},y[4]={.44,0,0,-.44};
 if(v<=x[0])return y[0]; if(v>=x[3])return y[3]; int i=1; while(v>x[i])i++;
 return y[i-1]+(y[i]-y[i-1])*(v-x[i-1])/(x[i]-x[i-1]);}
/* arrays are T x n x 3, per unit on a 1/3 MVA per-phase base */
int run3(int T,int n,const int*par,const double complex*Zs,const double complex*Zm,const double*C,
 const double*A,const double*P,const double*Q,int vv,double v0,double*vm,double*cur,double*vuf){
 const double complex a=cexp(I*2.0943951023931953), rot[3]={1,conj(a),a};
 int bad=0;
 for(int t=0;t<T;t++){
  double q[600]={0}; double complex V[600],J[600];
  for(int k=0;k<n*3;k++)V[k]=v0*rot[k%3];
  int it;
  for(it=0;it<4000;it++){
   for(int k=0;k<n*3;k++){long i=(long)t*n*3+k; double p=A[i]<C[k]?A[i]:C[k];
     if(vv){double h=sqrt(fmax(C[k]*C[k]-q[k]*q[k],0)); if(h<p)p=h;}
     J[k]=-conj(((p-P[i])+I*(q[k]-Q[i]))/V[k]);}
   for(int k=n-1;k>0;k--)for(int f=0;f<3;f++)J[3*par[k]+f]+=J[3*k+f];
   double dv=0,err=0;
   for(int k=0;k<n;k++){double complex tot=J[3*k]+J[3*k+1]+J[3*k+2];
     for(int f=0;f<3;f++){double complex up=k?V[3*par[k]+f]:v0*rot[f];
       double complex w=up-((Zs[k]-Zm[k])*J[3*k+f]+Zm[k]*tot); double d=cabs(w-V[3*k+f]); if(d>dv)dv=d; V[3*k+f]=w;}}
   if(vv)for(int k=0;k<n*3;k++)if(C[k]>0){double d=ip(cabs(V[k]))*C[k]-q[k]; q[k]+=0.1*d; err=fmax(err,fabs(d)/C[k]);}
   if(dv<1e-7&&err<2e-3&&it>1)break;
  }
  if(it==4000)bad++;
  for(int k=0;k<n;k++){for(int f=0;f<3;f++){long i=(long)t*n*3+3*k+f; vm[i]=cabs(V[3*k+f]); cur[i]=cabs(J[3*k+f]);}
    double complex v1=(V[3*k]+a*V[3*k+1]+a*a*V[3*k+2])/3, v2=(V[3*k]+a*a*V[3*k+1]+a*V[3*k+2])/3;
    vuf[(long)t*n+k]=cabs(v2)/cabs(v1);}
 }
 return bad;}
