#include <algorithm>
#include <array>
#include <cmath>
#include <climits>
#include <iostream>
#include <iomanip>
#include <string>
#include <queue>
#include <vector>
#include <map>
using namespace std;
constexpr int scale=40, W=33*scale+1,H=31*scale+1,N=W*H;
constexpr int dx[]={1,1,0,-1,-1,-1,0,1},dy[]={0,1,1,1,0,-1,-1,-1};
struct Pt{ double x,y; };
struct Obj { string n; int z; Pt a,b; double r; bool box; };
struct Trial {int z=0; double cost=1e7; vector<Pt> pts; };
struct Node {int f,g,p;bool operator<(const Node&o)const{return f>o.f||(f==o.f&&g<o.g);}};
vector<Obj> obs;
unsigned char weight[N],viafade[N];
int cost[N],pred[N];
int turnpen;
double extra;
void raster(const Obj&o){
    auto [x1,y1]=o.a;auto [x2,y2]=o.b;
    double vx=x2-x1,vy=y2-y1,len=vx*vx+vy*vy;
    double r=o.r+.0635+extra;
    double b=r+.25;
    int X1=max(0,int((min(x1,x2)-b)*scale)),X2=min(W-1,int((max(x1,x2)+b)*scale));
    int Y1=max(0,int((min(y1,y2)-b)*scale)),Y2=min(H-1,int((max(y1,y2)+b)*scale));
    for(int j=Y1;j<=Y2;++j)for(int i=X1;i<=X2;++i){
        double x=i/double(scale)-x1,y=j/double(scale)-y1;
        double t=len==0?0:clamp((vx*x+vy*y)/len,0.,1.);
        double u=o.box?max({0.,-x,x-vx}):x-vx*t;
        double v=o.box?max({0.,-y,y-vy}):y-vy*t;
        double d=sqrt(u*u+v*v)-r;
        int penalty=d<-.00001?255:d<.033?4:d<.065?2:d<.129?1:0;
        auto& m=weight[j*W+i];
        if(m<penalty)m=penalty;
    }
}
int indexOf(Pt a){return int(round(a.y*scale))*W+int(round(a.x*scale));}
Pt xy(int p){return {double(p%W)/scale,double(p/W)/scale};}
Pt cross(Pt a,int d,Pt b,int e){
    int det=dx[d]*dy[e]-dy[d]*dx[e];
    if(!det)return a;
    double t=((b.x-a.x)*dy[e]-(b.y-a.y)*dx[e])/det;
    return {a.x+dx[d]*t,a.y+dy[d]*t};
}
Trial solve(const string&net,int z,Pt a,Pt b){
    int s=indexOf(a),t=indexOf(b),ex=t%W,ey=t/W;
    fill_n(weight,N,0);
    for(auto&o:obs)if((o.z<0||o.z==z)&&o.n!=net)raster(o);
    if(weight[s]==255||weight[t]==255)return {};
    int margin=14;
    fill_n(cost,N,INT_MAX);
    priority_queue<Node> q;
    q.push({0,0,s}); cost[s]=0;pred[s]=8;
    while(!q.empty()){
        auto [f,g,p]=q.top();q.pop();
        if(g!=cost[p])continue;
        if(p==t)break;
        int x=p%W,y=p/W;
        for(int d=0;d<8;++d){
            int i=x+dx[d],j=y+dy[d],h=i+j*W;
            if(i<margin||i>=W-margin||j<margin||j>=H-margin||weight[h]==255)continue;
            int k=abs(d-pred[p]);k=min(k,8-k);
            int add=(pred[p]==8||k==0)?0:k==1?turnpen:turnpen*4;
            int ng=g+(d%2?141:100)+add+weight[h]*8;
            if(ng>=cost[h])continue;
            pred[h]=d;cost[h]=ng;
            int A=abs(ex-i),B=abs(ey-j);
            int heur=100*max(A,B)+41*min(A,B);
            q.push({ng+heur,ng,h});
        }
    }
    if(cost[t]==INT_MAX)return {};
    vector<int> dirs;vector<Pt> v;
    for(int p=t;p!=s;){
        int d=pred[p];
        if(!dirs.size()||dirs.back()!=d){dirs.push_back(d);v.push_back(xy(p));}
        p-=dx[d]+W*dy[d];
    }
    v.push_back(xy(s));reverse(v.begin(),v.end());reverse(dirs.begin(),dirs.end());
    int m=dirs.size();
    if(m>1){
        v[0]=a;v[m]=b;
        v[1]=cross(a,dirs[0],v[2],dirs[1]);
        if(m>2)v[m-1]=cross(b,dirs[m-1],v[m-2],dirs[m-2]);
    }
    double length=0;
    for(int i=1;i<=m;++i)length+=hypot(v[i].x-v[i-1].x,v[i].y-v[i-1].y);
    return {z,length+.6*(m-1)+cost[t]/40000.,v};
}
int main(){
    cout<<fixed<<setprecision(5);
    int no;
    cin>>no;
    while(no--){
        Obj o;cin>>o.n>>o.z>>o.a.x>>o.a.y>>o.b.x>>o.b.y>>o.r>>o.box;obs.push_back(o);
    }
    string n,opt;Pt a,b;
    while(cin>>n>>a.x>>a.y>>b.x>>b.y>>opt){
        Trial best;
        for(int it=0;it<2&&best.z==0;it++){
            extra=it?.006:.019;turnpen=it?1390:1800;
            int j=0;
            for(char ch:opt){
                int z=ch-'0';
                Trial cand=solve(n,z,a,b);
                cand.cost+=j++*1.35;
                if(cand.z&&cand.cost<best.cost)best=cand;
            }
        }
        cout<<n<<" "<<best.z;
        for(auto p:best.pts)cout<<" "<<p.x<<" "<<p.y;cout<<endl;
        for(int i=1;i<(int)best.pts.size();i++)obs.push_back({n,best.z,best.pts[i-1],best.pts[i],.1635,false});
    }
}
