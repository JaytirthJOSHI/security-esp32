#include <bits/stdc++.h>
using namespace std; struct Pt{double x,y;int n;}; struct Part{string r;bool fx;double x,y;int rot;double b[4],g[4];vector<Pt>p;};
mt19937 rg; double U(){return uniform_real_distribution<>(0,1)(rg);}
Pt rt(double x,double y,int a){a=((a%360)+360)%360; if(a==90)return{y,-x,0}; if(a==180)return{-x,-y,0}; if(a==270)return{-y,x,0}; return{x,y,0};}
vector<Part>P; int nn,gnd; vector<vector<int>> np;
void box(const Part&p,double*q){Pt a=rt(p.b[0],p.b[1],p.rot),b=rt(p.b[2],p.b[3],p.rot);q[0]=p.x+min(a.x,b.x);q[2]=p.x+max(a.x,b.x);q[1]=p.y+min(a.y,b.y);q[3]=p.y+max(a.y,b.y);}
double M=0.25; vector<array<double,4>> KO={{0,52,10,84},{69.5,74.5,100,94.5},{9,20.9,21,23.6}};
double ov(double*a,double*b,double m){double w=min(a[2],b[2])-max(a[0],b[0])+m,h=min(a[3],b[3])-max(a[1],b[1])+m;return w>0&&h>0?w*h+0.6*min(w,h):0;}
double pen(int i){double a[4],b[4],s=0;box(P[i],a);for(int j=0;j<(int)P.size();j++)if(j!=i){box(P[j],b);s+=ov(a,b,M);}
 auto&g=P[i].g;s+=5*(max(0.,g[0]-a[0])+max(0.,g[1]-a[1])+max(0.,a[2]-g[2])+max(0.,a[3]-g[3])); if(!P[i].fx)for(auto&k:KO){double q[4]={k[0],k[1],k[2],k[3]};s+=ov(a,q,0);} return s;}
double hp(int n){double x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;for(int i:np[n])for(auto&q:P[i].p)if(q.n==n){Pt t=rt(q.x,q.y,P[i].rot);double X=P[i].x+t.x,Y=P[i].y+t.y;x0=min(x0,X);x1=max(x1,X);y0=min(y0,Y);y1=max(y1,Y);}return x1-x0+y1-y0;}
int main(int c,char**v){rg.seed(atoi(v[1]));double secs=atof(v[2]);ifstream f("geom.txt");int n;f>>n>>nn>>gnd;P.resize(n);np.resize(nn);
 for(int i=0;i<n;i++){auto&p=P[i];int k;f>>p.r>>p.fx>>p.x>>p.y>>p.rot;for(double&q:p.b)f>>q;for(double&q:p.g)f>>q;f>>k;p.p.resize(k);for(auto&q:p.p){f>>q.x>>q.y>>q.n;if(q.n!=gnd&&(np[q.n].empty()||np[q.n].back()!=i))np[q.n].push_back(i);}}
 vector<int>mv;for(int i=0;i<n;i++)if(!P[i].fx){mv.push_back(i);auto&g=P[i].g;P[i].x=g[0]+U()*(g[2]-g[0]);P[i].y=g[1]+U()*(g[3]-g[1]);P[i].rot=90*(rg()%4);}
 vector<set<int>>pn(n);for(int i=0;i<n;i++)for(auto&q:P[i].p)if(q.n!=gnd)pn[i].insert(q.n);
 auto L=[&](int i){double s=0;for(int k:pn[i])s+=hp(k)*(np[k].size()<=4?1.5:0.7);return s;};
 auto t0=chrono::steady_clock::now();double T0=60,T=T0,W=3;long it=0;
 while(1){if(it%512==0){double e=chrono::duration<double>(chrono::steady_clock::now()-t0).count()/secs;if(e>1)break;T=T0*pow(0.0008,e);W=3+40*e*e;}it++;
  int i=mv[rg()%mv.size()];
  if(U()<0.2){int j=mv[rg()%mv.size()];if(i==j)continue;auto C=[&]{set<int>s=pn[i];s.insert(pn[j].begin(),pn[j].end());double q=0;for(int k:s)q+=hp(k)*(np[k].size()<=4?1.5:0.7);return q+W*(pen(i)+pen(j));};double a=C();swap(P[i].x,P[j].x);swap(P[i].y,P[j].y);double d=C()-a;if(d>0&&U()>exp(-d/T)){swap(P[i].x,P[j].x);swap(P[i].y,P[j].y);}continue;}
  auto o=P[i];double a=L(i)+W*pen(i);if(U()<0.25)P[i].rot=90*(rg()%4);else{double s=0.3+25*sqrt(T/T0);P[i].x+=(U()*2-1)*s;P[i].y+=(U()*2-1)*s;}
  double d=L(i)+W*pen(i)-a;if(d>0&&U()>exp(-d/T))P[i]=o;}
 double O=0,H=0;for(int i:mv)O+=pen(i);for(int k=0;k<nn;k++)if(k!=gnd&&!np[k].empty())H+=hp(k);
 ofstream g(string("place")+v[1]+".txt");for(auto&p:P)g<<p.r<<" "<<round(p.x*20)/20<<" "<<round(p.y*20)/20<<" "<<p.rot<<"\n";
 printf("seed %s overlap %.2f length %.0f\n",v[1],O,H);
 M=0.13;for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){double a[4],b[4];box(P[i],a);box(P[j],b);double q=ov(a,b,0);if(q>0.02)printf("  hit %s %s %.2f\n",P[i].r.c_str(),P[j].r.c_str(),q);}}
