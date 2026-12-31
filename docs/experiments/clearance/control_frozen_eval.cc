#include "mind/think.cpp"
#include <cstdio>
using namespace mind;
int main(int argc,char** argv) {
 FILE* f=std::fopen(argv[1],"rb"); if (!f) return 1;
 float now; int w; Moment a; Self s;
 while(std::fread(&now,sizeof now,1,f)==1) {
  if(!std::fread(&w,sizeof w,1,f)||!std::fread(&a,sizeof a,1,f)||!std::fread(&s,sizeof s,1,f)) return 2;
  SpaceBall b;bool ok=space_ball(a,s,w,b);
  std::printf("%.6f me=%d dest=(%.3f,%.3f) ok=%d us=%d t=%.3f at=(%.3f,%.3f) them=%d t=%.3f at=(%.3f,%.3f) p=%.6f block=%.6f",now,s.me,a.tx[w],a.ty[w],ok,b.ours,b.to_us,b.us.x,b.us.y,b.theirs,b.to_them,b.them.x,b.them.y,b.wins,b.block);
#ifdef NEW_CONTROL
  const float total=b.wins*(b.control_us+(1-b.control_us)*b.after_us.wins)+(1-b.wins)*(1-b.control_them)*b.after_them.wins;
  std::printf(" control=(%.5f,%.5f) recovery=(%.5f,%.5f) final=%.6f",b.control_us,b.control_them,b.after_us.wins,b.after_them.wins,total);
  std::printf(" reb_us=(%d,%.3f,%.3f,%.3f;%d,%.3f,%.3f,%.3f)",b.after_us.ours,b.after_us.to_us,b.after_us.us.x,b.after_us.us.y,b.after_us.theirs,b.after_us.to_them,b.after_us.them.x,b.after_us.them.y);
#endif
  std::puts("");
 }
 std::fclose(f);
}
