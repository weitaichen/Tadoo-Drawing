import re
from kparse import *
NAMES='snake giraffe penguin panda parrot monkey hippo pig elephant rabbit whale chicken chick horse moose walrus bear narwhal frog buffalo rhino zebra gorilla duck cow goat owl crocodile sloth dog'.split()
def load(src):
    s=open(src).read()
    assert '<!DOCTYPE' not in s and '<!ENTITY' not in s and '<script' not in s.lower()
    P=[]
    for a in re.findall(r'<path([^>]*)/?>',s):
        d=re.search(r'\sd="([^"]+)"',a).group(1);f=re.search(r'fill="([^"]+)"',a).group(1);op=re.search(r'fill-opacity="([^"]+)"',a)
        c=parse(d);subs=[];cur=[]
        for k,p in c:
            if k=='M' and cur:subs.append(cur);cur=[]
            cur.append((k,p))
        if cur:subs.append(cur)
        bbs=[bbox(x) for x in subs];par=list(range(len(subs)))
        def fd(i):
            while par[i]!=i:i=par[i]
            return i
        for i,A in enumerate(bbs):
            for j in range(i+1,len(bbs)):
                B=bbs[j]
                if A[0]<B[2] and B[0]<A[2] and A[1]<B[3] and B[1]<A[3]:par[fd(i)]=fd(j)
        grp={}
        for i in range(len(subs)):grp.setdefault(fd(i),[]).extend(subs[i])
        for x in grp.values():
            bb=bbox(x);P.append(dict(f=f.upper(),op=float(op.group(1)) if op else 1,c=x,bb=bb,cx=(bb[0]+bb[2])/2,cy=(bb[1]+bb[3])/2))
    RH=(1084-127)/5;an={n:[] for n in NAMES}
    for p in P:
        col=min(4,max(0,round((p['cx']-128)/256)));row=min(5,max(0,round((p['cy']-127)/RH)))
        an[NAMES[row*5+col]].append(p)
    res={}
    for name in NAMES:
        ps=an[name]
        hb=max(ps,key=lambda p:(p['bb'][2]-p['bb'][0])*(p['bb'][3]-p['bb'][1])*(1 if abs((p['bb'][2]-p['bb'][0])-(p['bb'][3]-p['bb'][1]))<40 else .2))
        res[name]=dict(ps=ps,hx=hb['cx'],hy=hb['cy'],hr=((hb['bb'][2]-hb['bb'][0])+(hb['bb'][3]-hb['bb'][1]))/4)
    return res
