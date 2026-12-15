#include "logic.h"
#include <cstdio>
#include <cassert>
int main(){
 const uint32_t start=21000;
 printf("day,reminders,minutes_in_window,open_requests\n");
 Cabinet c;
 int t[]={480,1200};
 assert(!c.editGroup(-1,2,"A",t,2,start,5));
 c.automatic[1]=true;
 for(int day=-1;day<=5;day++){
   int hits=0,minutes=0,open=0;
   for(int m=0;m<1440;m++){
     uint32_t now=(start+day)*1440+m;
     bool inRange=day>=0 && day<5;
     int index=!inRange?-1:(m>=480&&m<510)?0:(m>=1200&&m<1230)?1:-1;
     bool edge=inRange && (m==480 || m==1200);
     assert(c.due(now)==index);
     assert(c.shouldOpen(now,now-1)==edge);
     assert(!c.shouldOpen(now,now-2));
     hits+=index>=0 && c.due(now-1)<0;
     minutes+=c.due(now)>=0;
     open+=c.shouldOpen(now,now-1);
   }
   printf("%d,%d,%d,%d\n",day+1,hits,minutes,open);
 }
 Cabinet q=c;
 for(unsigned m=start*1440;m<(start+6)*1440;m++){
   int k=q.due(m);
   if(k<0)continue;
   q.record(k,m,true);
   assert(q.due(m)==-1);
 }
 assert(q.history[9].confirmed&&!q.history[10].box);
 for(int b=1;b<=4;b++){
   for(int minute=0;minute<1440;minute++){
     Cabinet x;assert(!x.editGroup(-1,b,"T",&minute,1,start,1));
     x.automatic[b-1]=true;unsigned n=start*1440+minute;
     assert(x.due(n-1)<0&&x.due(n)==0&&x.due(n+29)==0&&x.due(n+30)<0);
     assert(!x.shouldOpen(n,0)&&x.shouldOpen(n,n-1));
     x.manual=b;assert(!x.shouldOpen(n,n-1));
   }
 }
}
