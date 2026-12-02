import json,os,sys,urllib.request as u,urllib.error as E
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit(1)
NB=22000
ND=0
TT={}
K=[0]*32
F="abcdefgh"
D=[]
for s in range(32):
 r=s>>2;f=(s&3)*2+(r&1);d=[]
 for dr,df in((1,-1),(1,1),(-1,-1),(-1,1)):
  r1=r+dr;f1=f+df
  if 0<=r1<8 and 0<=f1<8:
   a=r1*4+(f1>>1);r2=r1+dr;f2=f1+df
   d.append((a,r2*4+(f2>>1) if 0<=r2<8 and 0<=f2<8 else -1,dr))
 D.append(d)
MR=[(7-(s>>2))*4+(((s&3)*2+((s>>2)&1))>>1) for s in range(32)]
SN=[F[(s&3)*2+((s>>2)&1)]+str((s>>2)+1) for s in range(32)]
PM=[(4,2,4,8,12,20,32,0)[s>>2] for s in range(32)]
PK=(0,0,0,0,0,2,2,0,0,4,6,4,0,6,10,6,0,6,10,6,0,4,6,4,0,2,2,0,0,0,0,0)
class AB(Exception):pass
def cap(b,sd,s,pa,tk,out):
 p=b[s];a=0
 for x,l,dr in D[s]:
  if l<0 or b[l] or not b[x] or (b[x]>2)!=(sd==0):continue
  if p&1 and (dr>0)!=(sd==0):continue
  n=bytearray(b);n[l]=p;n[s]=0;n[x]=0
  if (p==1 and l>=28) or (p==3 and l<4):
   n[l]=p+1;out.append((pa+(l,),bytes(n),len(tk)+1));a=1
  elif cap(bytes(n),sd,l,pa+(l,),tk+(x,),out):a=1
  else:out.append((pa+(l,),bytes(n),len(tk)+1));a=1
 return a
def gen(b,sd):
 out=[]
 for s,p in enumerate(b):
  if p and (p>2)==bool(sd):cap(b,sd,s,(s,),(),out)
 if out:return out
 for s,p in enumerate(b):
  if p and (p>2)==bool(sd):
   for x,l,dr in D[s]:
    if b[x]:continue
    if p&1 and (dr>0)!=(sd==0):continue
    n=bytearray(b);n[x]=p;n[s]=0
    if p==1 and x>=28:n[x]=2
    if p==3 and x<4:n[x]=4
    out.append(((s,x),bytes(n),0))
 return out
def ev(b,sd):
 v=0
 for s,p in enumerate(b):
  if p==1:v+=100+PM[s]
  elif p==2:v+=200+PK[s]
  elif p==3:v-=100+PM[MR[s]]
  elif p==4:v-=200+PK[MR[s]]
 return v if sd==0 else -v
def CR(b,sd,pa):return b[pa[0]]&1 and ((sd==0 and pa[-1]>=28) or (sd==1 and pa[-1]<4))
def qs(b,sd,al,be,ply):
 global ND;ND+=1
 if ND>NB:raise AB
 mv=gen(b,sd)
 if not mv:return -9999+ply
 st=ev(b,sd)
 if st>=be:return be
 if st>al:al=st
 for pa,nb,nc in mv:
  if not nc and not CR(b,sd,pa):continue
  v=-qs(nb,sd^1,-be,-al,ply+1)
  if v>al:al=v
  if al>=be:return be
 return al
def sr(b,sd,dep,al,be,ply):
 global ND;ND+=1
 if ND>NB:raise AB
 if dep<=0:return qs(b,sd,al,be,ply)
 mv=gen(b,sd)
 if not mv:return -9999+ply
 k=(b,sd);e=TT.get(k);bm=None
 if e and e[0]>=dep:
  if e[2]==0:return e[1]
  if e[2]==1 and e[1]>al:al=e[1]
  if e[2]==2 and e[1]<be:be=e[1]
  if al>=be:return e[1]
  bm=e[3]
 mv.sort(key=lambda m:(m[0]!=bm,m[0]!=K[ply*2] and m[0]!=K[ply*2+1],-m[2]))
 a0=al;best=-99999;bp=None;bn=0
 for pa,nb,nc in mv:
  v=-sr(nb,sd^1,dep-1,-be,-al,ply+1)
  if v>best:best=v;bp=pa;bn=nc
  if v>al:al=v
  if al>=be:
   if not bn and bp!=K[ply*2]:K[ply*2+1]=K[ply*2];K[ply*2]=bp
   break
 TT[k]=(dep,best,2 if best<=a0 else 1 if best>=be else 0,bp)
 if len(TT)>300000:TT.clear()
 return best
def txt(pa):return ''.join(SN[s] for s in pa)
def choose(pos,legal):
 global ND
 f=pos.split();b=bytes('.bBwW'.index(c) for c in f[0]);sd=0 if f[1]=='b' else 1
 mv=gen(b,sd)
 if not mv:return legal[0]
 mv.sort(key=lambda m:(-m[2],not CR(b,sd,m[0])))
 best=mv[0][0];ND=0
 for d in range(1,13):
  try:
   cur=None;al=-99999
   for pa,nb,nc in mv:
    v=-sr(nb,sd^1,d-1,-99999,-al,1)
    if v>al:al=v;cur=pa
   if cur is not None:best=cur
  except AB:break
 t=txt(best)
 if t not in legal:
  print("WARN move not in legal:",t,"legal:",legal,file=sys.stderr)
  return legal[0]
 return t
def post(path,body):
 req=u.Request(U+path,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 try:
  with u.urlopen(req) as r:return json.load(r)
 except E.HTTPError as e:sys.exit(f"{path}: HTTP {e.code} {e.read().decode(errors='replace')}")
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})
 print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
