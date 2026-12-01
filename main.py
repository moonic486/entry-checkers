import json,os,sys,time,urllib.request as U
E=os.environ['MAKEFUN_ENV_URL']
F='abcdefgh'
D={'b':((1,1),(-1,1)),'w':((1,-1),(-1,-1)),'B':((1,1),(-1,1),(1,-1),(-1,-1)),'W':((1,1),(-1,1),(1,-1),(-1,-1))}
def sq(i):
    r=i//4
    return F[(i%4)*2+r%2]+str(r+1)
def ix(f,r):
    return r*4+(f-r%2)//2
def fr(s):
    return F.index(s[0]),int(s[1])-1
def post(p,b):
    q=U.Request(E+p,data=json.dumps(b).encode(),headers={'content-type':'application/json'})
    return json.load(U.urlopen(q))
def caps(bd,i,pc,path,out):
    f,r=fr(sq(i))
    for df,dr in D[pc]:
        mf,mr,tf,tr=f+df,r+dr,f+2*df,r+2*dr
        if not(0<=tf<8 and 0<=tr<8 and 0<=mf<8 and 0<=mr<8): continue
        mi=ix(mf,mr); ti=ix(tf,tr)
        if bd[mi]!='.' and bd[mi].lower()!=pc.lower() and bd[ti]=='.':
            nb=bd[:]; nb[i]='.'; nb[mi]='.'
            np=pc
            if pc=='b' and tr==7: np='B'
            elif pc=='w' and tr==0: np='W'
            nb[ti]=np
            if np!=pc: out.append(path+[ti])
            else:
                n0=len(out); caps(nb,ti,np,path+[ti],out)
                if len(out)==n0: out.append(path+[ti])
def gen(bd,side):
    cs=[]
    for i,c in enumerate(bd):
        if c!='.' and c.lower()==side: caps(bd,i,c,[i],cs)
    if cs: return cs
    ms=[]
    for i,c in enumerate(bd):
        if c=='.' or c.lower()!=side: continue
        f,r=fr(sq(i))
        for df,dr in D[c]:
            nf,nr=f+df,r+dr
            if 0<=nf<8 and 0<=nr<8:
                ni=ix(nf,nr)
                if bd[ni]=='.': ms.append([i,ni])
    return ms
def apply(bd,path):
    nb=bd[:]; pc=nb[path[0]]; nb[path[0]]='.'
    for a,b in zip(path,path[1:]):
        fa,ra=fr(sq(a)); fb,rb=fr(sq(b))
        if abs(fb-fa)==2: nb[ix((fa+fb)//2,(ra+rb)//2)]='.'
    fb,rb=fr(sq(path[-1]))
    if pc=='b' and rb==7: pc='B'
    elif pc=='w' and rb==0: pc='W'
    nb[path[-1]]=pc
    return nb
RK=(0,1,2,3,4,5,6,7)
def ev(bd,side):
    s=0
    for i,c in enumerate(bd):
        if c=='.': continue
        r=i//4
        if c=='b': s+=100+r*4
        elif c=='w': s-=100+(7-r)*4
        elif c=='B': s+=150
        else: s-=150
    for i in (0,1,2,3):
        if bd[i]=='b': s+=8
    for i in (28,29,30,31):
        if bd[i]=='w': s-=8
    return s if side=='b' else -s
def order(bd,ms):
    def k(m):
        sc=len(m)*200 if len(m)>2 else 0
        p=bd[m[0]]
        if (p=='b' and m[-1]//4==7) or (p=='w' and m[-1]//4==0): sc+=400
        return -sc
    return sorted(ms,key=k)
CNT=[0]
DEAD=[False]
def neg(bd,side,d,a,b,ply):
    CNT[0]+=1
    if CNT[0]&1023==0 and time.time()>DL: DEAD[0]=True; return ev(bd,side)
    ms=gen(bd,side)
    if not ms: return -9000+ply
    if d<=0: return ev(bd,side)
    best=-1e9
    for m in order(bd,ms):
        v=-neg(apply(bd,m),'w' if side=='b' else 'b',d-1,-b,-a,ply+1)
        if v>best:
            best=v
            if v>a: a=v
            if a>=b: break
        if DEAD[0]: break
    return best
DL=0
def choose(pos,budget):
    global DL
    bd,side=parse(pos)
    ms=gen(bd,side)
    if len(ms)==1: return ms[0]
    best=ms[0]
    DL=time.time()+budget
    for d in (2,4,5,6):
        DEAD[0]=False; CNT[0]=0
        cb=None; cv=-1e9
        for m in order(bd,ms):
            v=-neg(apply(bd,m),'w' if side=='b' else 'b',d-1,-1e9,1e9,1)
            if v>cv: cv=v; cb=m
            if DEAD[0]: break
        if cb is not None and not DEAD[0]: best=cb
        if DEAD[0] or time.time()>DL: break
    return best
def parse(pos):
    a=pos.split()
    return list(a[0]),a[1]
def mv(path):
    return ''.join(sq(i) for i in path)
T0=time.time()
while True:
    g=post('/game',{})
    if g.get('status')=='done': break
    while g.get('status')=='your_move':
        left=g.get('clock_left_ms',15000)
        # 预算：保守用剩余时钟的 1/3，单步上限 1.2 秒
        budget=min(1.2, max(0.15, left/3000.0))
        g=post('/move',{'game':g['game'],'move':mv(choose(g['position'],budget))})
print('done',g,file=sys.stderr)
