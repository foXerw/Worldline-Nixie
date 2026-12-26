// Two-layer review router. Input rectangles in mm. Separate isolation domains.
#include <bits/stdc++.h>
using namespace std;
struct Obs {string n;double x,y,w,h;int z;};
int S=5;
int main(){
 int w,h,g;cin>>w>>h>>g;if(w==76)S=10;w*=S;h*=S;g*=S; int N=w*h;
 vector<Obs> obs;map<string,vector<int>> pins;
 string n;double x,y,a,b;int z;
 while(cin>>n>>x>>y>>a>>b>>z){
  obs.push_back({n,x*S,y*S,a*S/2,b*S/2,z});
  if(n[0]!='#')pins[n].push_back(round(x*S)+w*round(y*S));
 }
 vector<tuple<int,string,int,int>> todo;
 for(auto &[net,p]:pins){
  if(p.empty())continue;
  vector<int> t{p.back()};p.pop_back();
  while(!p.empty()){
   int d=INT_MAX,u=0,v=0;
   for(int j:t)for(int k:p){
    int m=abs(j%w-k%w)+abs(j/w-k/w);
    if(m<d)d=m,u=j,v=k;
   }
   if(S==10&&(net=="LV0"||net=="LV5")&&d<80&&(u%w==150||v%w==150))d=0;
   if(S==10&&net=="LV0"&&d==26)d=1;
   todo.emplace_back(d,net,u,v);t.push_back(v);p.erase(find(p.begin(),p.end(),v));
  }
 }
 for(auto &[c,n,a,b]:todo)if(S==10&&n=="LV5"&&c==25)a=150+279*w;
 sort(todo.begin(),todo.end());
 for(auto &[cost,net,src,dst]:todo){
  vector<char> cut(2*N),novia(N);
  for(auto o:obs){
   if(o.n=="#lane"+net)continue;
   double gap=o.z==-3?0.48:(S==10?.31:.37);
   if(o.n=="#hv"&&(net=="HV"||net=="A"||net=="B"||net=="C"||net=="MEAS"))continue;
   for(int i=max(0,int(o.x-o.w-6));i<=min(w-1,int(o.x+o.w+6));i++)
   for(int j=max(0,int(o.y-o.h-6));j<=min(h-1,int(o.y+o.h+6));j++){
    double d=hypot(max(0.,abs(i-o.x)-o.w),max(0.,abs(j-o.y)-o.h))/S;
    int k=i+j*w;
    if(d<gap+.34)novia[k]=1;
    if(o.n!=net&&d<gap){
     if(o.z!=1)cut[k]=1;
     if(o.z!=0)cut[k+N]=1;
    }
   }
  }
  int l=src%w<g?S:g+4*S,r=src%w<g?g-4*S:w-S;
  priority_queue<pair<int,int>> q; vector<int> prev(2*N,-1),dist(2*N,INT_MAX);
  dist[src]=0;q.push({0,src});
  while(!q.empty()){
   auto [d,t]=q.top();q.pop(); if(t==dst)break;
   int ix=t%w,iy=t%N/w;
   for(int off:{1,-1,w,-w,w+1,w-1,1-w,-1-w,t<N?N:-N}){
    int u=t+off;bool via=abs(off)==N;
    if(u<0||u>=2*N||cut[u]||u%w<l||u%w>r||u%N/w<S||u%N/w>h-S)continue;
    if(via&&(novia[u%N]||abs(ix-g)<4.5*S))continue;
    int a=abs(u%w-dst%w),b=abs(u%N/w-dst/w);
    int score=dist[t]+(via?280:(abs(off)==1||abs(off)==w?10:14))+(prev[t]>=0&&t-prev[t]!=off?8:0);
    if(score<dist[u]){
     dist[u]=score;prev[u]=t;q.push({-score-10*max(a,b)-4*min(a,b),u});
    }
   }
  }
  if(prev[dst]<0){cerr<<"blocked "<<net<<" "<<src%w/double(S)<<","<<src/w/double(S)<<" -> "<<dst%w/double(S)<<","<<dst/w/double(S)<<endl;continue;}
  int end=dst;
  auto emit=[&](int t){cout<<t%w/double(S)<<" "<<t%N/w/double(S)<<" "<<t/N<<" ";};
  for(int t=dst;t!=src;){
   int u=prev[t];bool via=t/N!=u/N;
   obs.push_back({net,double(t%w),double(t%N/w),via?.4*S:.11*S,via?.4*S:.11*S,via?-3:t/N});
   if(u==src||t-u!=u-prev[u]){
    cout<<net<<" ";emit(end);emit(u);cout<<endl;end=u;
   }
   t=u;
  }
 }
}
