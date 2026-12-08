import sys,re,math,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kparse import *
import xml.etree.ElementTree as ET
SV='{http://www.w3.org/2000/svg}';XL='{http://www.w3.org/1999/xlink}href'
def mat(t):
    v=[float(x) for x in re.findall(r'[-\d.e]+',t or 'matrix(1,0,0,1,0,0)')];return tuple(v) if len(v)==6 else (1,0,0,1,0,0)
def load(fn):
    s=open(fn).read();assert '<!DOCTYPE' not in s and '<!ENTITY' not in s and '<script' not in s.lower()
    root=ET.fromstring(s);defs={el.attrib.get('id'):el for el in root.find(SV+'defs')}
    poses=root.find('.//'+SV+'g[@id="poses"]');out=[]
    for g in poses:
        M=mat(g.attrib.get('transform'))
        if not(0<=M[4]<96 and 0<=M[5]<128):continue
        for gi in g:
            M2=mul(M,mat(gi.attrib.get('transform')))
            for u in gi.iter(SV+'use'):
                ref=u.attrib[XL][1:];M3=mul(M2,mat(u.attrib.get('transform')));el=defs[ref]
                kind=ref.split('_0_')[0]
                paths=[el] if el.tag==SV+'path' else list(el.iter(SV+'path'))
                for p in paths:
                    f=p.attrib.get('fill','#000');
                    if f.startswith('url'):continue
                    M4=mul(M3,mat(p.attrib.get('transform')))
                    for cc in split_clusters(xf(parse(p.attrib['d']),M4)):out.append(dict(kind=kind,ref=ref,M=M,f=f.upper(),c=cc))
    return out
if __name__=='__main__':
    for fn in sys.argv[1:]:
        L=load(fn);print(fn.split('/')[-1],len(L),sorted(set((p['kind'],round(p['M'][4],1),round(p['M'][0])) for p in L)))
