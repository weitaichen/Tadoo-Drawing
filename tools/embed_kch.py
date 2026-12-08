"""Put a rebuilt kch.json into index.html (replaces the one-line `const KCH=...;`).
Usage: python3 tools/embed_kch.py [KCH_JSON] [INDEX_HTML]"""
import sys,os,json
HERE=os.path.dirname(os.path.abspath(__file__))
src=sys.argv[1] if len(sys.argv)>1 else os.path.join(HERE,'out','kch.json')
dst=sys.argv[2] if len(sys.argv)>2 else os.path.join(HERE,'..','index.html')
data=json.dumps(json.load(open(src)),separators=(',',':'),ensure_ascii=False)
html=open(dst,encoding='utf-8').read();a=html.index('const KCH=');b=html.index('\n',a)
html=html[:a]+'const KCH='+data+';'+html[b:]
open(dst,'w',encoding='utf-8').write(html);print('embedded',len(data),'chars into',dst)
