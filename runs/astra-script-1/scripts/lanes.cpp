#include <cstdio>
#include <cstdlib>
#include <vector>
#include <cmath>
#include <queue>
#include <algorithm>
#include <string>
#include <unordered_map>
#include <iostream>
#include <iomanip>
#include <random>
#include <sstream>
using namespace std;
#ifndef PITCH
#define PITCH 40
#endif
constexpr int S=PITCH, W=33*S+1, H=31*S+1, N=W*H;
constexpr int di[]={1,1+W,W,W-1,-1,-1-W,-W,1-W};
constexpr float inf=1.e7;
struct Cell {
    int fix=0;
    short used=0,soft=0;
    float history=0;
    float push=0;
};
Cell layer[3][N];
struct State {
    int tick=0;
    int prev=0;
    float cost=0;
};
State state[N];
int tick=0;
static inline int px(int i){return i%W;}
static inline int py(int i){return i/W;}
static inline int idx(double x,double y){return lround(y*S)*W+lround(x*S);}
static float metric(int x,int y) { return (max(x,y)+.41421356f*min(x,y))/S;}
struct Path{
    int l=0;
    vector<int> p;
    float val=inf,raw=0;
};
struct Request{
    string name;
    int id,src,dst;
    float weight[3],base;
    Path path;
};
vector<Request> requests;
unordered_map<string,int> ids;
int code(string name){
 if(name.size()>=5 && name.substr(name.size()-5)=="_edge") name=name.substr(0,name.size()-5);
 int &id=ids[name];
 if(!id)id=(int)ids.size();
 return id;
}
template<class F> void stamp(double x0,double y0,double x1,double y1,double r, F f){
    double dx=x1-x0,dy=y1-y0,len2=dx*dx+dy*dy;
    if(abs(dy)>abs(dx)){
      if(dy<0){swap(x1,x0);swap(y1,y0);dx=-dx;dy=-dy;}
      int h=min(H-1,int((y1+r)*S));
      for(int y=max(0,int((y0-r)*S));y<=h;y++){
        double yy=double(y)/S;
        double x=x0+dx*clamp((yy-y0)/dy,0.,1.);
        int last=min(W-1,int((x+r*1.5)*S));
        for(int i=max(0,int((x-r*1.5)*S));i<=last;i++){
          double a=double(i)/S-x0,b=yy-y0;
          double t=clamp((a*dx+b*dy)/len2,0.,1.);
          a-=dx*t;b-=dy*t;double d=a*a+b*b;
          if(d<=r*r) f(y*W+i,sqrt(d));
        }
      }
    }else{
      if(dx<0){swap(x1,x0);swap(y1,y0);dx=-dx;dy=-dy;}
      int w=min(W-1,int((x1+r)*S));
      for(int x=max(0,int((x0-r)*S));x<=w;x++){
        double xx=double(x)/S;
        double y=y0+(dx>1e-8?dy*clamp((xx-x0)/dx,0.,1.):0);
        int last=min(H-1,int((y+r*1.5)*S));
        for(int j=max(0,int((y-r*1.5)*S));j<=last;j++){
          double a=xx-x0,b=double(j)/S-y0;
          double t=(len2>1.e-12)?clamp((a*dx+b*dy)/len2,0.,1.):0;
          a-=dx*t;b-=dy*t;double d=a*a+b*b;
          if(d<=r*r)f(j*W+x,sqrt(d));
        }
      }
    }
}
void fixedobs(int id,int l,double x,double y,double X,double Y,double r){
 stamp(x,y,X,Y,r+.24,[&](int i,double d){
  for(int a=0;a<3;a++) if(l<0||a==l){
    Cell &c=layer[a][i];
    if(d<r-1.e-6)c.fix=(!c.fix||c.fix==id)?id:-1;
    if(d<r+.21)c.push=max(c.push,float(.17*max(0.,1.-(d-r)/.21)));
  }
 });
}
double space=.235;
void update(Path &p,int sign) {
 for(int j=1;j<(int)p.p.size();j++){
  int s=p.p[j-1],t=p.p[j];
  stamp(double(px(s))/S,double(py(s))/S,double(px(t))/S,double(py(t))/S,.50,[&](int i,double d){
   Cell &c=layer[p.l][i];if (d<space-1.e-5)c.used+=sign;
   if(d<.40)c.soft+=sign;
  });
 }
}
float kink=.41;
struct Node {
    float f,g;
    int i,dir;
    bool operator<(const Node& q)const{return f>q.f || (f==q.f && g<q.g);}
};
Path search(Request &req,int l,float bound,float barrier,float hw,bool reverse){
    const int src=reverse?req.dst:req.src,dst=reverse?req.src:req.dst,id=req.id;
    const int tx=px(dst),ty=py(dst);
    const float w=req.weight[l];
    const float tax=l==0?1.2:0;
    auto h=[&](int i){return metric(abs(px(i)-tx),abs(py(i)-ty))*w;};
    Path res;
    if(w>100 || h(src)+tax>=bound)return res;
    ++tick;
    Cell *a=layer[l];
    priority_queue<Node> q;
    q.push({h(src)+tax,tax,src,8});
    state[src]={tick,0,tax};
    while(!q.empty()){
        Node nd=q.top();q.pop();
        if(nd.g>state[nd.i].cost+.0001f)continue;
        if(nd.f>=bound+.002)break;
        if(nd.i==dst){
            res.l=l;res.val=nd.g;
            int k=dst,pre=0;
            while(k){
              int j=state[k].prev;
              if(!j||k-j!=pre)res.p.push_back(k);
              pre=k-j;k=j;
            }
            if(!reverse)std::reverse(res.p.begin(),res.p.end());
            return res;
        }
        for(int d=0;d<8;d++){
            int next=nd.i+di[d];
            State &st=state[next];
            if(st.tick==tick && st.cost<nd.g+1.f/S-.00001)continue;
            Cell &c=a[next];
            if(c.fix&&c.fix!=id) continue;
            if(c.used && barrier>500)continue;
            int bend=abs(nd.dir-d);bend=nd.dir==8?0:min(bend,8-bend);
            if(bend>2)continue;
            float cost=nd.g+(bend==1?kink:(bend>1?3.5f*kink:0.f));
            float obs=c.history+(c.used?barrier:0)+(c.soft?.13f:0.f)+c.push;
            cost+=(w+obs)*((d&1)?1.41421356f/S:1.f/S);
            if(st.tick==tick && st.cost<=cost+.00001f)continue;
            float e=cost+h(next)*hw;
            if(e>=bound+.003)continue;
            st={tick,nd.i,cost};
            q.push({e,cost,next,d});
        }
    }
    return res;
}
Path resolve(Request &req, float barrier,float hw,bool rev){
    Path p;
    vector<int> order{2,1,0};
    stable_sort(order.begin(),order.end(),[&](int x,int y){return req.weight[x]<req.weight[y];});
    for(int l:order){
        Path z=search(req,l,p.val,barrier,hw,rev);
        if(z.val<p.val)p=std::move(z);
    }
    return p;
}
void dump(){
  for(auto &req:requests){
    auto &p=req.path;
    cout<<req.name<<" "<<p.l+2;
    for(int i:p.p)cout<<" "<<fixed<<setprecision(4)<<double(px(i))/S<<","<<double(py(i))/S;
    cout<<"\n";
  }
  cout.flush();
}
int main(int argc,char**argv){
 int rounds=argc>1?atoi(argv[1]):20;
 mt19937 gen(argc>2?atoi(argv[2]):55);
 if(argc>3)kink=atof(argv[3]);
 if(argc>4)space=atof(argv[4]);
 for(int i=0;i<N;i++)for(int l=0;l<3;l++)if(min({px(i),py(i),W-1-px(i),H-1-py(i)})<.345*S)layer[l][i].fix=-1;
 string token,name; double x,y,X,Y,r;int l;
 while(cin>>token){
   if(token=="f"){
     cin>>name>>l>>x>>y>>X>>Y>>r;
     fixedobs(code(name),l<0?-1:l-2,x,y,X,Y,r);
   }else if(token=="s"){
     Request u;cin>>u.name>>x>>y>>X>>Y>>u.weight[0]>>u.weight[1]>>u.weight[2];
     u.id=code(u.name);u.src=idx(x,y);u.dst=idx(X,Y);
     u.base=metric(abs(px(u.src)-px(u.dst)),abs(py(u.src)-py(u.dst)));
     requests.push_back(u);
   }
 }
 vector<int> order;
 for(int i=0;i<requests.size();i++)order.push_back(i);
 for(int pass=0;pass<=rounds;pass++){
    if(pass)shuffle(order.begin(),order.end(),gen);
    float barrier=(pass==rounds)?1.e5:2.4+.88*pass;
    float wh=pass==rounds?1.018:1.04;
    for(int i:order){
      Request &req=requests[i];
      update(req.path,-1);
      auto p=resolve(req,barrier,wh,pass&&gen()%2);
      if(!p.p.empty())req.path=std::move(p);
      else if(pass==rounds||pass==0)cerr<<"unrouted "<<req.name<<"\n";
      update(req.path,1);
    }
    int conflicts=0;
    double total=0;
    for(auto &req:requests){
      Path &p=req.path;update(p,-1);
      int hits=0;
      for(int j=1;j<p.p.size();j++){
        int i=p.p[j-1],t=p.p[j];
        int step=(t-i)/max(abs(px(t)-px(i)),abs(py(t)-py(i)));
        total+=metric(abs(px(t)-px(i)),abs(py(t)-py(i)));
        for(;;i+=step){
          if(layer[p.l][i].used){
             hits++;
             if(hits%4==1)stamp(double(px(i))/S,double(py(i))/S,double(px(i))/S,double(py(i))/S,.23,[&](int q,double d){layer[p.l][q].history+=.54*(1.-d/.23);});
          }
          if(i==t)break;
        }
      }
      if(hits||p.p.empty()){conflicts++;if(pass==rounds)cerr<<" conflict "<<req.name<<" "<<hits;}
      update(p,1);
    }
    cerr<<"iter "<<pass<<" conflicts "<<conflicts<<" len "<<total<<"\n";
    if(!conflicts){
       for(int l=0;l<3;l++)for(int i=0;i<N;i++)layer[l][i].history=0;
       for(int round=0;round<2;round++){
         for(auto i:order){
          auto &req=requests[i];update(req.path,-1);
          Path p=resolve(req,1.e5,1.008,false),q=resolve(req,1.e5,1.008,true);
          if(q.val<p.val)p=std::move(q);
          if(!p.p.empty())req.path=std::move(p);
          update(req.path,1);
         }
       }
       dump();return 0;
    }
 }
 dump();return 1;
}
