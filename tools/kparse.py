# shared helpers: parse simple absolute SVG paths (M L Q C Z), transform, flatten, rasterize
import re, math, colorsys
import numpy as np
from PIL import Image, ImageDraw
TOK=re.compile(r'[MLQCZmlqcz]|-?\d*\.?\d+(?:e-?\d+)?')
def parse(d):
    t=TOK.findall(d); i=0; out=[]; cmd=None
    while i<len(t):
        if t[i].isalpha(): cmd=t[i]; i+=1
        if cmd in 'Zz': out.append(('Z',[])); cmd=None; continue
        n={'M':2,'L':2,'Q':4,'C':6}[cmd.upper()]
        if cmd.islower(): raise ValueError('relative cmd')
        out.append((cmd,[float(x) for x in t[i:i+n]])); i+=n
        if cmd=='M': cmd='L'
    return out
def xf(cmds,m):
    a,b,c,d,e,f=m
    return [(k,[v for j in range(0,len(p),2) for v in (a*p[j]+c*p[j+1]+e, b*p[j]+d*p[j+1]+f)]) for k,p in cmds]
def mul(m1,m2):  # m1*m2 (apply m2 first)
    a,b,c,d,e,f=m1; A,B,C,D,E,F=m2
    return (a*A+c*B, b*A+d*B, a*C+c*D, b*C+d*D, a*E+c*F+e, b*E+d*F+f)
def fmt(cmds,nd=1):
    s=[];
    for k,p in cmds:
        s.append(k+' '.join(('%.*f'%(nd,v)).rstrip('0').rstrip('.') if '.' in ('%.*f'%(nd,v)) else ('%.*f'%(nd,v)) for v in p))
    out=''.join(s)
    return out.replace(' -','-')
def polys(cmds,n=8):
    P=[];cur=[];x=y=0;sx=sy=0
    for k,p in cmds:
        if k=='M':
            if len(cur)>2:P.append(cur)
            cur=[(p[0],p[1])];x,y=p[0],p[1];sx,sy=x,y
        elif k=='L': cur.append((p[0],p[1]));x,y=p[0],p[1]
        elif k=='Q':
            for s in range(1,n+1):
                t=s/n;u=1-t;cur.append((u*u*x+2*u*t*p[0]+t*t*p[2],u*u*y+2*u*t*p[1]+t*t*p[3]))
            x,y=p[2],p[3]
        elif k=='C':
            for s in range(1,n+1):
                t=s/n;u=1-t;cur.append((u**3*x+3*u*u*t*p[0]+3*u*t*t*p[2]+t**3*p[4],u**3*y+3*u*u*t*p[1]+3*u*t*t*p[3]+t**3*p[5]))
            x,y=p[4],p[5]
        elif k=='Z':
            if len(cur)>2:P.append(cur)
            cur=[];x,y=sx,sy
    if len(cur)>2:P.append(cur)
    return P
def bbox(cmds):
    xs=[v for k,p in cmds for v in p[0::2]];ys=[v for k,p in cmds for v in p[1::2]]
    return min(xs),min(ys),max(xs),max(ys)
def raster(cmds,ox,oy,W,H,sc=1.0):
    acc=np.zeros((H,W),bool)
    for poly in polys(cmds):
        im=Image.new('1',(W,H),0);ImageDraw.Draw(im).polygon([((x-ox)*sc,(y-oy)*sc) for x,y in poly],fill=1)
        acc^=np.array(im,bool)
    return acc
def hsl(h):
    h=h.lstrip('#');r,g,b=(int(h[i:i+2],16)/255 for i in (0,2,4))
    H,L,S=colorsys.rgb_to_hls(r,g,b);return H*360,S,L
def split_clusters(c):
    subs=[];cur=[]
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
    return list(grp.values())
def frel(cmds):
    # integer, relative path string; absolute positions rounded first so there is no drift
    s=[];cx=cy=0;sx=sy=0;last=None
    for k,p in cmds:
        if k=='Z':s.append('z');cx,cy=sx,sy;last='z';continue
        q=[int(round(v)) for v in p]
        rel=[]
        for j in range(0,len(q),2):rel+=[q[j]-cx,q[j+1]-cy]
        if k=='M':sx,sy=q[0],q[1]
        cx,cy=q[-2],q[-1]
        cmd=k.lower()
        txt=''
        for v in rel:txt+=(str(v) if (v<0 or not txt) else ' '+str(v))
        if not s: cmd='M'
        s.append((cmd if cmd!=last or cmd in 'mM' else (' ' if not txt.startswith('-') else ''))+txt);last=cmd
    return ''.join(s)
