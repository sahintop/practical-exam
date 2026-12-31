#!/usr/bin/env python3
"""Look up and change streets in app/map.json. Needs only Python 3.

  map.py find NAME                       list the pieces of a street (id, limit, start, end, length)
  map.py limit 50 ID [ID ...]            set the speed limit (0 = unknown, drawn grey)
  map.py route ID [ID ...]               mark pieces as exam route (full colour)
  map.py unroute ID [ID ...]             take them off the route (pale colour)
  map.py add "NAME" 30 LAT,LNG LAT,LNG [...]   draw a new street through these points
  map.py remove ID [ID ...]              delete pieces
  map.py import FILE.json LAT,LNG        replace the whole map with another area (see README)

Ids are positions in the file: they change after add, remove or import, so run find again.
Afterwards run tools/build_browser.py to refresh app/open-in-browser.html."""
import json,math,re,sys
from pathlib import Path
APP=Path(__file__).resolve().parent.parent/'app';F=APP/'map.json'
SIZE=5000
def centre():
    t=(APP/'index.html').read_text(encoding='utf-8');return float(re.search(r'const LA=([-\d.]+)',t)[1]),float(re.search(r',LO=([-\d.]+)',t)[1])
def metres(la,lo,c):return (lo-c[1])*math.cos(math.radians(c[0]))*111320,(c[0]-la)*111250
def degrees(x,y,c):return f'{c[0]-y/111250:.6f},{c[1]+x/(math.cos(math.radians(c[0]))*111320):.6f}'
def pack(P):
    o=[];a=b=0
    for x,y in P:
        x,y=round(x*2),round(y*2)
        if o and (x,y)==(a,b):continue
        o+=[x-a,y-b];a,b=x,y
    return o
def unpack(q):
    x=y=0;o=[]
    for n in range(0,len(q),2):x+=q[n];y+=q[n+1];o.append((x/2,y/2))
    return o
def read():return json.loads(F.read_text(encoding='utf-8'))
def save(D):F.write_text('[\n'+',\n'.join(json.dumps(r,separators=(',',':'),ensure_ascii=False) for r in D)+'\n]\n',encoding='utf-8')
def names(D):return next(r for r in D if r[0]=='n')
def point(s):
    a,b=s.split(',');return float(a),float(b)
def road(D,k):
    k=int(k)
    if not 0<=k<len(D) or D[k][0]!='r':sys.exit(f'{k} is not a road id')
    return D[k]
def show(D,k):
    r=D[k];P=unpack(r[4]);c=centre();n=names(D)[1:]
    print(k,n[r[3]] if r[3]>=0 else '(no name)',f'limit {r[2] or "unknown"}',degrees(*P[0],c),'to',degrees(*P[-1],c),f'{sum(math.dist(a,b) for a,b in zip(P,P[1:])):.0f} m','ROUTE' if len(r)>5 else '')
CLASS={'motorway':7,'trunk':6,'primary':5,'secondary':4,'tertiary':3,'unclassified':2,'residential':2,'living_street':1,'pedestrian':1,'service':0}
def limit(t):
    m=re.match(r'\d+',t.get('maxspeed',''))
    if m:return int(m[0])
    return 0
def clip(P):
    """parts of the line inside the square"""
    out=[];cur=[]
    for p in P:
        if max(abs(p[0]),abs(p[1]))<=SIZE:cur.append(p)
        else:
            if len(cur)>1:out.append(cur)
            cur=[]
    if len(cur)>1:out.append(cur)
    return out
def importer(file,at):
    c=point(at);N=['n'];ix={};areas=[];rails=[];roads=[]
    for e in json.loads(Path(file).read_text(encoding='utf-8'))['elements']:
        t=e.get('tags',{});g=e.get('geometry')
        if e['type']!='way' or not g:continue
        P=[metres(q['lat'],q['lon'],c) for q in g];h=t.get('highway','').replace('_link','')
        water=t.get('natural')=='water';green=t.get('leisure')=='park' or t.get('landuse')=='forest' or t.get('natural')=='wood'
        if h in CLASS:
            s=t.get('name','');n=-1
            if s:
                if s not in ix:ix[s]=len(N)-1;N.append(s)
                n=ix[s]
            for q in clip(P):
                q=pack(q)
                if len(q)>3:roads.append(['r',CLASS[h],limit(t),n,q])
        elif t.get('railway') in('rail','light_rail','subway','tram'):rails+=[['t',pack(q)] for q in clip(P)]
        elif (water or green) and P[0]==P[-1]:
            q=[(max(-SIZE,min(SIZE,x)),max(-SIZE,min(SIZE,y))) for x,y in P]
            if any(max(abs(x),abs(y))<SIZE for x,y in q):areas.append(['a',int(water),pack(q)])
    if not roads:sys.exit('no roads found around this point, nothing was changed')
    save([N]+areas+rails+roads);p=APP/'index.html';h=p.read_text(encoding='utf-8')
    h=re.sub(r'const LA=[-\d.]+,LO=[-\d.]+',f'const LA={c[0]},LO={c[1]}',h,count=1);h=re.sub(r'const WORKS=\[.*?\];\n','const WORKS=[];\n',h,count=1);p.write_text(h,encoding='utf-8')
    print(f'{len(roads)} road pieces, {sum(1 for r in roads if not r[2])} without a limit. Start point is now {at}. Old pins are still in pins.json: set it to [] to begin empty.')
def main(a):
    if not a or a[0] not in('find','limit','route','unroute','add','remove','import'):sys.exit(__doc__)
    c,*a=a
    if c=='import':return importer(*a)
    D=read()
    if c=='find':
        n=names(D)[1:];w=' '.join(a).lower();K=[k for k,r in enumerate(D) if r[0]=='r' and r[3]>=0 and w in n[r[3]].lower()]
        for k in K:show(D,k)
        if not K:print('no street with this name')
        return
    if c=='add':
        s,v,*P=a;n=names(D);q=pack([metres(*point(p),centre()) for p in P])
        if len(q)<4:sys.exit('give at least two different points')
        if s not in n[1:]:n.append(s)
        D.append(['r',2,int(v),n[1:].index(s),q]);save(D);return show(D,len(D)-1)
    if c=='remove':
        K={int(k) for k in a}
        for k in K:road(D,k)
        save([r for k,r in enumerate(D) if k not in K]);return print('removed',len(K))
    if c=='limit':v,*a=a;v=int(v)
    for k in a:road(D,k)
    for k in a:
        r=road(D,k)
        if c=='limit':r[2]=v
        else:del r[5:];r+=[1] if c=='route' else []
        show(D,int(k))
    save(D)
main(sys.argv[1:])
