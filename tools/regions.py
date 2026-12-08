import math
import numpy as np
from kparse import *
def circ(p):
    best=0
    for poly in polys(p['c']):
        A=abs(sum(x0*y1-x1*y0 for (x0,y0),(x1,y1) in zip(poly,poly[1:]+poly[:1])))/2
        xs=[x for x,_ in poly];ys=[y for _,y in poly];w=max(xs)-min(xs);h=max(ys)-min(ys)
        if w*h>0:best=max(best,A/(math.pi/4*w*h))
    return best
def dil(m):
    import numpy as np
    o=m.copy();o[1:]|=m[:-1];o[:-1]|=m[1:];o[:,1:]|=m[:,:-1];o[:,:-1]|=m[:,1:];return o
def nsub(p):return sum(1 for k,_ in p['c'] if k=='M')
def fam(a,b):
    H1,S1,L1=hsl(a);H2,S2,L2=hsl(b)
    if a==b:return True
    n1,n2=S1<.16 or L1>.9 or L1<.12,S2<.16 or L2>.9 or L2<.12
    if n1 and n2:return abs(L1-L2)<.16 and not((L1>.88)!=(L2>.88) and abs(L1-L2)>.07)
    if n1!=n2:return False
    dh=min(abs(H1-H2),360-abs(H1-H2));return dh<17 and abs(L1-L2)<.22 and abs(S1-S2)<.32

def classify(ps,hx,hy,hr,ox,oy,W,H,Ah,fold=True):
    for p in ps:p['m']=raster(p['c'],ox,oy,W,H);p['a']=int(p['m'].sum());p['hsl']=hsl(p['f'])
    # eyes
    eyes=[]
    for i,p in enumerate(ps):
        H_,S_,L_=p['hsl'];w=p['bb'][2]-p['bb'][0];h=p['bb'][3]-p['bb'][1]
        if L_>.86 and S_<.4 and .05*2*hr<w<.25*2*hr and abs(w-h)<.3*max(w,h) and circ(p)>.8:
            inner=[q for q in ps if q is not p and q['hsl'][2]<.5 and p['bb'][0]-1<=q['cx']<=p['bb'][2]+1 and p['bb'][1]-1<=q['cy']<=p['bb'][3]+1 and (q['bb'][2]-q['bb'][0])<w*.9 and not q.get('role')]
            if inner or nsub(p)==2:
                k=len(eyes);eyes.append(dict(x=p['cx'],y=p['cy'],r=max(w,h)/2));p['eye']=k;p['role']='eyew'
                for q in inner:q['role']='pupil';q['eye']=k
    for p in ps:
        if p.get('role'):continue
        H_,S_,L_=p['hsl']
        if p['op']<1:p['role']='fix'
        elif (L_<.42 and S_<.25 and p['a']<.05*Ah) or p['a']<.004*Ah:p['role']='fix'
    regs=[]
    def mirror_of(p,r):
        mx=2*hx-p['cx'];w=p['bb'][2]-p['bb'][0]
        return any(abs(q['cx']-mx)<.12*hr and abs(q['cy']-p['cy'])<.12*hr and abs((q['bb'][2]-q['bb'][0])-w)<.25*w+3 for q in r['ps'])
    for p in ps:
        if p.get('role'):continue
        best=None
        for ri,r in enumerate(regs):
            if not fam(r['f'],p['f']):continue
            ins=(p['m']&r['u']).sum()/max(1,p['a'])
            big=p['a']>=.3*r['u'].sum()
            exact=any(q['f']==p['f'] for q in r['ps'])
            # shading half of the same shape, an exact-colour piece glued to it, or the mirror twin
            ok=ins>.6 or (exact and mirror_of(p,r)) or (mirror_of(p,r) and ins<.05)
            if ok:
                sc=ins+(.5 if exact else 0)
                if best is None or sc>best[0]:best=(sc,ri)
        if best is None:
            regs.append(dict(f=p['f'],u=p['m'].copy(),ps=[p]));p['r']=len(regs)-1;p['base']=True
        else:
            r=regs[best[1]];ins=(p['m']&r['u']).sum()/max(1,p['a']);p['base']=ins<.92;r['u']|=p['m'];r['ps'].append(p);p['r']=best[1]
    # post-merge: small same-family regions that touch a neighbour join it (smallest first)
    while True:
        cand=None
        for i,A in enumerate(regs):
            aA=A['u'].sum()
            if aA>=.12*Ah:continue
            dA=dil(dil(A['u']))
            for j,B in enumerate(regs):
                if i==j or not fam(A['f'],B['f']):continue
                ov=(dA&B['u']).sum()/max(1,aA)
                if ov>.25 and (cand is None or (aA,-ov)<(cand[0],-cand[1])):cand=(aA,ov,i,j)
        if not cand:break
        _,_,i,j=cand;A,B=regs[i],regs[j]
        for q in A['ps']:q['r']=j;q['base']=True if q['base'] else False
        B['ps']+=A['ps'];B['u']|=A['u'];regs[i]=dict(f=A['f'],u=A['u']&False,ps=[])
    # caps and lower crescents of the head are Kenney's light/shade halves: fold them into the main head region
    hm=None
    iy,ix=int(round(hy-oy)),int(round(hx-ox))
    for j,B in enumerate(regs):
        if B['ps'] and B['u'][iy,ix]:hm=j
    if fold and hm is not None:
        for i,A in enumerate(regs):
            if i==hm or not A['ps'] or not fam(A['f'],regs[hm]['f']):continue
            wide=any((q['bb'][2]-q['bb'][0])>=.45*2*hr and abs(q['cx']-hx)<.18*hr for q in A['ps'])
            touch=(dil(dil(A['u']))&regs[hm]['u']).sum()>0
            if wide and touch:
                B=regs[hm]
                for q in A['ps']:q['r']=hm
                B['ps']+=A['ps'];B['u']|=A['u'];regs[i]=dict(f=A['f'],u=A['u']&False,ps=[])
    keep=[r for r in regs if r['ps']];remap={id(r):k for k,r in enumerate(keep)}
    for k,r in enumerate(keep):
        for q in r['ps']:q['r']=k
    regs=keep
    for r in regs:
        m=max(r['ps'],key=lambda q:q['a']);r['f']=m['f'];r['a']=int(r['u'].sum())
        for q in r['ps']:q['k']=round(q['hsl'][2]-m['hsl'][2],3)
    return regs,eyes
