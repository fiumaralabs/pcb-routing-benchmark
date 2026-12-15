// Point search for an octilinear centreline, in millimetres. Reads obstacle coordinates only.
#include <iostream>
#include <vector>
#include <cmath>
#include <queue>
#include <algorithm>
#include <array>
using namespace std;
constexpr int scale=40, X=33*scale+1,Y=31*scale+1,M=X*Y,L=4;
int layer[L]={0,3,5,2};
int dir[8]={1,1+X,X,X-1,-1,-1-X,-X,1-X};
float cost[L*M],best[L*M],vcost[M];
int prevp[L*M];signed char direction[L*M];
int px(int i){return (i%M)%X;}
int py(int i){return i%M/X;}
inline float square(float x){return x*x;}
struct Event{float f,g; int i; bool operator<(const Event& b)const{return f>b.f;}};
int main(){
 ios::sync_with_stdio(false);cin.tie(nullptr);
 float r,via,ax,ay,bx,by,bend,penalty,weight;
 int from,to,active;
 if(!(cin>>r>>via>>ax>>ay>>from>>bx>>by>>to>>active>>bend>>penalty>>weight))return 1;
 int a=lround(ay*scale)*X+lround(ax*scale),b=lround(by*scale)*X+lround(bx*scale);
 r*=.5;
 for(int k=0;k<L;k++)for(int i=0;i<M;i++){
  int edge=min({px(i),py(i),X-1-px(i),Y-1-py(i)});
  cost[k*M+i]=edge<(.26+r)*scale?1e6f:1;
  vcost[i]=edge<.43*scale?1e6f:via;
 }
 int mask,kind,same;float x0,y0,x1,y1,radius,c;
 while(cin>>kind>>mask>>x0>>y0>>x1>>y1>>radius>>c>>same){
  // kind 0 - rounded rectangle core, 1 - line, 2 - via, 3 - keepout
  float dx=x1-x0,dy=y1-y0,len=max(1e-12f,square(dx)+square(dy));
  float pad=radius+.62f;
  int i0=max(0,(int)floor((min(x0,x1)-pad)*scale)),i1=min(X-1,(int)ceil((max(x0,x1)+pad)*scale));
  int j0=max(0,(int)floor((min(y0,y1)-pad)*scale)),j1=min(Y-1,(int)ceil((max(y0,y1)+pad)*scale));
  for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++){
   float x=i/(float)scale,y=j/(float)scale;
   float gap;
   if(kind==1||kind==2){
    float u=clamp(((x-x0)*dx+(y-y0)*dy)/len,0.f,1.f);
    gap=sqrt(square(x-x0-u*dx)+square(y-y0-u*dy))-radius;
   }else{
    gap=sqrt(square(max({0.f,x0-x,x-x1}))+square(max({0.f,y0-y,y-y1})))-radius;
   }
   int q=j*X+i;
   float miss=gap-((kind==2? .28f : (same && kind==0 ? .215f : (kind==3?.155f:.15f+max(.128f,c)))));
   if(!same||kind!=1){
    if(miss<0)vcost[q]=1e6;
    else if(miss<.15)vcost[q]=max(vcost[q],via+(.15f-miss)*2.f);
   }
   if(same)continue;
   float tg=gap-r-(kind==3?.01f:max(c,kind==2?.126f:.1015f));
   if(tg>=.18f)continue;
   float add=tg<0?1e6f:1+penalty*square((.18f-tg)/.18f);
   for(int k=0;k<L;k++)if((mask>>layer[k])&1)cost[q+k*M]=max(cost[q+k*M],add);
  }
 }
 auto score=[&](int i)->float{
  int dx=abs(px(i)-px(b)),dy=abs(py(i)-py(b));
  return weight*(max(dx,dy)+.41421356f*min(dx,dy))/scale+((to>>layer[i/M])&1?0.f:via);
 };
 priority_queue<Event> heap;
 fill_n(best,M*L,1e8f);
 for(int k=0;k<L;k++)if((from>>layer[k])&1){
  int i=a+k*M;
  heap.push({score(i),0.f,i});best[i]=0;prevp[i]=-1;direction[i]=-1;
 }
 int end=-1;
 while(!heap.empty()){
  auto t=heap.top();heap.pop();int i=t.i,q=i%M;
  if(best[i]<t.g)continue;
  if(q==b&&((to>>layer[i/M])&1)){end=i;break;}
  int d=direction[i];
  for(int j=0;j<8;j++){
   int u=i+dir[j];if(cost[u]>=1e5)continue;
   int angle=d<0?0:min(abs(j-d),8-abs(j-d));if(angle>2)continue;
   float newcost=t.g+(i/M==3?1.90f:1)*cost[u]*(j%2?1.41421356f:1.f)/scale+(angle==0?0:angle==1?bend:5*bend);
   if(newcost+1e-5f>=best[u])continue;
   best[u]=newcost;prevp[u]=i;direction[u]=j;
   heap.push({newcost+score(u),newcost,u});
  }
  if(vcost[q]<1e5&&d>=0)for(int k=0;k<L;k++){
   if(!(active>>layer[k]&1)||k==i/M)continue;
   int u=q+k*M;float newcost=t.g+vcost[q];
   if(newcost>=best[u]||cost[u]>1e5)continue;
   prevp[u]=i;best[u]=newcost;direction[u]=-1;
   heap.push({newcost+score(u),newcost,u});
  }
 }
 if(end<0){cout<<"[]\n";return 0;}
 vector<int> p;
 for(int u=end;u!=-1;u=prevp[u]){
  if(u==end||prevp[u]<0||direction[u]!=direction[p.back()])p.push_back(u);
 }
 reverse(p.begin(),p.end());
 cout<<"[";bool first=true;
 for(int i:p){
  if(!first)cout<<",";first=false;
  cout<<"["<<px(i)/(float)scale<<","<<py(i)/(float)scale<<","<<layer[i/M]<<"]";
 }cout<<"]\n";
}
