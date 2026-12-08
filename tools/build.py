"""Build the character data (kch.json) from Kenney's CC0 vector files.
Usage: python3 tools/build.py [SRC_DIR] [OUT_JSON]   (defaults: tools/src, tools/out/kch.json)
SRC_DIR must hold round.svg (Animal Pack Redux) and the five character_*.svg files (Toon Characters 1);
run tools/fetch_kenney.sh first."""
import sys,re,math,json,os
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
SRC=sys.argv[1] if len(sys.argv)>1 else os.path.join(HERE,'src')
OUTF=sys.argv[2] if len(sys.argv)>2 else os.path.join(HERE,'out','kch.json')
os.makedirs(os.path.dirname(OUTF),exist_ok=True)
from kparse import *
from regions import classify
import toons
HC=-178;HR=92
def T(c,S,tx,ty):return xf(c,(S,0,0,S,tx,ty))
def emit(ps,regs,eyes,Ah):
    # under-region for each eye: topmost colourable path before the eye white that covers the centre
    E=[]
    for k,e in enumerate(eyes):
        under=-1
        for p in ps:
            if p.get('eye')==k and p.get('role')=='eyew':break
            if p.get('role') is None and 'r' in p:
                iy,ix=int(e['y']-p['_oy']),int(e['x']-p['_ox'])
                if 0<=iy<p['m'].shape[0] and 0<=ix<p['m'].shape[1] and p['m'][iy,ix]:under=p['r']
        E.append([round(e['x'],1),round(e['y'],1),round(e['r'],1),under])
    R=[]
    for r in regs:
        a=r['u'].sum()/Ah;R.append([r['f'],1 if a>=.1 else 0,round(float(a),3)])
    P=[]
    for p in ps:
        d=frel(p['c'])
        role=p.get('role')
        if role in('eyew','pupil'):P.append([p.get('g',''),d,p['f'],('w' if role=='eyew' else 'u')+str(p['eye'])])
        elif role=='fix' or 'r' not in p:P.append([p.get('g',''),d,p['f'],''])
        else:
            reg=R[p['r']]
            if reg[2]<.012:P.append([p.get('g',''),d,p['f'],''])   # tiny: keep original colour
            else:P.append([p.get('g',''),d,p['r'],round(p['k'],3),1 if p.get('base') else 0])
    return dict(r=[[f,q] for f,q,_ in R],e=E,p=P)
OUT={}
# ---- animals
import animals_src
for name,v in animals_src.load(os.path.join(SRC,'round.svg')).items():
    S=HR/v['hr'];ps=[]
    for p in v['ps']:
        c=T(p['c'],S,-v['hx']*S,-v['hy']*S+HC);bb=bbox(c);ps.append(dict(f=p['f'],op=p['op'],c=c,bb=bb,cx=(bb[0]+bb[2])/2,cy=(bb[1]+bb[3])/2))
    ox,oy,W,H=-230,HC-230,460,460
    regs,eyes=classify(ps,0,HC,HR,ox,oy,W,H,math.pi*HR*HR)
    for p in ps:p['_ox'],p['_oy']=ox,oy
    o=emit(ps,regs,eyes,math.pi*HR*HR);o['kind']='head';OUT[name]=o
    print(name,len(o['r']),len(o['e']),sum(len(x[1]) for x in o['p']))
# ---- toon people
TN={'girl':'character_femaleAdventurer','boy':'character_maleAdventurer','kid':'character_femalePerson','man':'character_malePerson','robot':'character_robot'}
for name,fn in TN.items():
    L=toons.load(os.path.join(SRC,fn+'.svg'))
    for p in L:
        side='L' if p['M'][0]<0 else 'R'
        p['g']={'leg':'leg'+side,'arm':'arm'+side,'hand':'arm'+side,'body':'body','head':'head'}.get(p['kind'],p['kind'])
    xs=[v for p in L for v in bbox(p['c'])[0::2]];ys=[v for p in L for v in bbox(p['c'])[1::2]]
    y0,y1=min(ys),max(ys);S=292/(y1-y0);bx=48.0
    ps=[]
    for p in L:
        c=T(p['c'],S,-bx*S,-y1*S);bb=bbox(c);ps.append(dict(f=p['f'],op=1,c=c,bb=bb,cx=(bb[0]+bb[2])/2,cy=(bb[1]+bb[3])/2,g=p['g'],kind=p['kind'],M=p['M'],ref=p['ref']))
    hp=[p for p in ps if p['g']=='head'];hx0=min(p['bb'][0] for p in hp);hx1=max(p['bb'][2] for p in hp);hy0=min(p['bb'][1] for p in hp);hy1=max(p['bb'][3] for p in hp)
    hr=(hx1-hx0+hy1-hy0)/4;hx,hy=(hx0+hx1)/2,(hy0+hy1)/2
    ox,oy,W,H=-170,-310,340,330
    regs,eyes=classify(ps,hx,hy,hr,ox,oy,W,H,math.pi*hr*hr,fold=False)
    # people: regions are colour items (light+shade pairs inside one Kenney layer), shared across limbs
    cols=sorted(set(p['f'] for p in ps if p.get('role') is None))
    par={c:c for c in cols}
    def fd(c):
        while par[c]!=c:c=par[c]
        return c
    byref={}
    for p in ps:
        if p.get('role') is None:byref.setdefault(p['ref'],set()).add(p['f'])
    for cs in byref.values():
        cs=sorted(cs)
        for i,a in enumerate(cs):
            for b2 in cs[i+1:]:
                H1,S1,L1=hsl(a);H2,S2,L2=hsl(b2);dh=min(abs(H1-H2),360-abs(H1-H2))
                if (dh<12 and abs(S1-S2)<.3 and abs(L1-L2)<.2) or (S1<.15 and S2<.15 and abs(L1-L2)<.12):par[fd(a)]=fd(b2)
    comps={}
    for c in cols:comps.setdefault(fd(c),[]).append(c)
    keys=list(comps);regs=[]
    import numpy as np
    for key in keys:
        mem=[p for p in ps if p.get('role') is None and fd(p['f'])==key]
        u=np.zeros_like(mem[0]['m'])
        for q in mem:u|=q['m']
        base=max(mem,key=lambda q:q['a'])
        regs.append(dict(f=base['f'],u=u,ps=mem))
        seen=np.zeros_like(u)
        for q in mem:
            q['r']=len(regs)-1;q['k']=round(q['hsl'][2]-base['hsl'][2],3)
            ins=(q['m']&seen).sum()/max(1,q['a']);q['base']=ins<.92;seen|=q['m']
    for p in ps:p['_ox'],p['_oy']=ox,oy
    o=emit(ps,regs,eyes,math.pi*hr*hr);o['kind']='full'
    tp=lambda x,y:[round((x-bx)*S,1),round((y-y1)*S,1)]
    inst={}
    for p in ps:inst.setdefault((p['kind'],p['g']),p['M'])
    o['pv']={g:tp(M[4],M[5]) for (k,g),M in inst.items() if k in('leg','arm')}
    o['hand']={g[-1]:tp(M[4],M[5]) for (k,g),M in inst.items() if k=='hand'}
    o['neck']=[round(hx,1),round(hy1-hr*.25,1)]
    OUT[name]=o
    print(name,len(o['r']),len(o['e']),[r for r in o['r']],o['pv'],o['hand'],o['neck'])
json.dump(OUT,open(OUTF,'w'),separators=(',',':'))
print('bytes',os.path.getsize(OUTF),'->',OUTF)
