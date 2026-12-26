"""Build data/figures.json: constellation and asterism lines joining real stars, star clusters, and where the ecliptic enters each IAU constellation.

usage: python3 tools/build_figures.py hyg_v41.csv stellarium_western_index.json constellations.bounds.json data/figures.json

Sources: HYG v4.1 (CC BY-SA); Stellarium western sky culture index.json (CC BY-SA);
IAU boundaries from d3-celestial data/constellations.bounds.json (BSD). See the 'rel' notes in the code for how
'do these stars move together' is decided.
"""
import json,csv,math,sys
W=json.load(open(sys.argv[2]))
H={r['hip']:r for r in csv.DictReader(open(sys.argv[1])) if r['hip']}
P={r['proper']:r for r in H.values() if r['proper']}
M=[[-0.0548755604,-0.8734370902,-0.4838350155],[0.4941094279,-0.4448296300,0.7469822445],[-0.8676661490,-0.1980763734,0.4559837762]]
gal=lambda v:[sum(M[i][j]*v[j] for j in range(3)) for i in range(3)]
LY=3.26156
def star(r):
    d=float(r['dist'])
    if d<=0 or d>=100000:return None
    p=[x*LY for x in gal([float(r['x']),float(r['y']),float(r['z'])])]
    v=[x*977792 for x in gal([float(r['vx']),float(r['vy']),float(r['vz'])])]
    return dict(hip=r['hip'],n=r['proper'],p=p,d=d*LY,m=float(r['mag']),v=v,rv=float(r['rv'] or 0))
# check frame against the stellar agent's p (galRD frame)
stars=[];idx={}
def si(hip):
    hip=str(hip)
    if hip in idx:return idx[hip]
    r=H.get(hip);s=star(r) if r else None
    if not s:idx[hip]=None;return None
    idx[hip]=len(stars);stars.append(s);return idx[hip]
def segs(lines_hip):
    out=[]
    for l in lines_hip:
        for a,b in zip(l,l[1:]):
            i,j=si(a),si(b)
            if i is not None and j is not None:out+=[i,j]
    return out
GROUPNAME=lambda names:'the Ursa Major moving group' if {'Mizar','Merak'}<=set(names) else 'the Hyades star cluster' if 'Ain' in names or 'Chamukuy' in names or 'Prima Hyadum' in names else None
def fmt(x):return f"{round(x,-1) if x<1000 else round(x,-2):,.0f}"
def relate(ids):
    ss=[stars[i] for i in sorted(set(ids))]
    ds=sorted(s['d'] for s in ss);lo,hi=ds[0],ds[-1]
    ok=[s for s in ss if s['d']<=650 and s['rv']!=0]
    par={id(s):id(s) for s in ok}
    def f(x):
        while par[x]!=x:x=par[x]
        return x
    for i in range(len(ok)):
        for j in range(i+1,len(ok)):
            a,b=ok[i],ok[j]
            if math.dist(a['v'],b['v'])<5 and math.dist(a['p'],b['p'])<60:par[f(id(a))]=f(id(b))
    comp={}
    for s in ok:comp.setdefault(f(id(s)),[]).append(s)
    grp=max(comp.values(),key=len) if comp else []
    rng=f"from {fmt(lo)} to {fmt(hi)} light-years away" if hi-lo>=10 else f"about {fmt((lo+hi)/2)} light-years away"
    if len(grp)>=3 or (len(grp)==2 and len(ss)<=3):
        nm=[s['n'] or 'one unnamed star' for s in grp];gn=GROUPNAME(nm);dd=sum(s['d'] for s in grp)/len(grp)
        lst=', '.join(nm[:-1])+' and '+nm[-1]
        rest=' The others are unrelated stars that only line up from here.' if len(grp)<len(ss) else ''
        return f"{lst} travel through space together, about {fmt(dd)} light-years away"+(f": {gn}." if gn else ", so they are probably related.")+rest,[s['hip'] for s in grp]
    if hi/lo>1.5:return f"Not one group: its stars lie {rng}, and most only line up as seen from Earth.",[]
    if len(ok)==len(ss):return f"Its stars lie {rng} but move in different directions, so they are not a family.",[]
    return f"Its stars lie {rng}. Whether they move together cannot be told from the catalogue.",[]
NAMES=dict(And="Andromeda",Aqr="Aquarius",Aql="Aquila",Ara="Ara",Ari="Aries",Aur="Auriga",Boo="Boötes",Cnc="Cancer",CMa="Canis Major",CMi="Canis Minor",Cap="Capricornus",Cas="Cassiopeia",Cen="Centaurus",Cep="Cepheus",Cet="Cetus",CrA="Corona Australis",CrB="Corona Borealis",Crv="Corvus",Crt="Crater",Cyg="Cygnus",Del="Delphinus",Dra="Draco",Equ="Equuleus",Eri="Eridanus",Gem="Gemini",Her="Hercules",Hya="Hydra",Leo="Leo",Lep="Lepus",Lib="Libra",Lup="Lupus",Lyr="Lyra",Oph="Ophiuchus",Ori="Orion",Peg="Pegasus",Per="Perseus",PsA="Piscis Austrinus",Psc="Pisces",Sge="Sagitta",Sgr="Sagittarius",Sco="Scorpius",Ser="Serpens",Tau="Taurus",Tri="Triangulum",UMa="Ursa Major",UMi="Ursa Minor",Vir="Virgo",Cru="Crux",Car="Carina",Pup="Puppis",Vel="Vela")
def zodiac(path):
    import json,math
    B=json.load(open(path))
    E=math.radians(23.4392911)
    polys=[]
    for f in B['features']:
        g=f['geometry'];rings=g['coordinates'] if g['type']=='Polygon' else [r for p in g['coordinates'] for r in p]
        for r in (rings if g['type']=='Polygon' else rings):
            u=[list(r[0])]
            for x,y in r[1:]:
                px=u[-1][0]
                while x-px>180:x-=360
                while x-px<-180:x+=360
                u.append([x,y])
            polys.append((f['id'],u))
    def inside(ra,dec,r):
        c=False;n=len(r)
        for i in range(n):
            x1,y1=r[i];x2,y2=r[(i+1)%n]
            if (y1>dec)!=(y2>dec):
                x=x1+(dec-y1)*(x2-x1)/(y2-y1)
                if x>ra:c=not c
        return c
    def which(ra,dec):
        for cid,r in polys:
            for rr in (ra,ra-360,ra+360):
                if inside(rr,dec,r):return cid
    def lon2radec(l):
        l=math.radians(l);x=math.cos(l);y=math.sin(l)*math.cos(E);z=math.sin(l)*math.sin(E)
        ra=math.degrees(math.atan2(y,x));return (ra if ra<=180 else ra-360),math.degrees(math.asin(z))
    out=[];prev=None
    for k in range(36000):
        l=k/100;c=which(*lon2radec(l))
        if c!=prev:out.append([l,c]);prev=c
    return out
    
ZOD="Ari Tau Gem Cnc Leo Vir Lib Sco Sgr Cap Aqr Psc".split()
P48="And Aqr Aql Ara Ari Aur Boo Cnc CMa CMi Cap Cas Cen Cep Cet CrA CrB Crv Crt Cyg Del Dra Equ Eri Gem Her Hya Leo Lep Lib Lup Lyr Oph Ori Peg Per PsA Psc Sge Sgr Sco Ser Tau Tri UMa UMi Vir Cru".split()
wl={c['id'].split()[-1]:c for c in W['constellations']}
def hiplines(ab):
    return [[h for h in l if isinstance(h,int)] for l in wl[ab]['lines']]
out={"_about":"Constellation figures (lines: Stellarium western sky culture, CC BY-SA; stars: HYG v4.1, CC BY-SA, Hipparcos distances) for the 48 figures of Ptolemy with Argo as one ship, plus Crux, and nine asterisms. 'rel' is computed from HYG positions and space velocities: stars within 650 ly with a radial velocity whose motions agree within 5 km/s and positions within 60 ly are called a group. Zodiac: J2000 ecliptic longitudes where the ecliptic enters each IAU constellation (boundaries from d3-celestial, BSD licence).","con":{},"ast":{}}
for ab in P48+['Argo']:
    parts=['Car','Pup','Vel'] if ab=='Argo' else [ab]
    L=[l for p in parts for l in hiplines(p)];sg=segs(L)
    ids=set(sg);cen=[sum(stars[i]['p'][k] for i in ids)/len(ids) for k in range(3)]
    rel,g=relate(list(ids))
    out['con'][ab]={"seg":sg,"c":[round(x,1) for x in cen],"z":1 if ab in ZOD else 0,"rel":rel,"n":"Argo Navis" if ab=='Argo' else NAMES[ab]}
AS={'Big Dipper':'BDr',"Orion's Belt":'OrB','Summer Triangle':'STr','Winter Hexagon':'WHx','Great Square of Pegasus':'GSP','Teapot':'Tea','Sickle':'Sic','Northern Cross':'NCr'}
wa={a['id'].split()[-1]:a for a in W['asterisms']}
for k,v in AS.items():
    sg=segs(wa[v]['lines']);ids=set(sg);cen=[sum(stars[i]['p'][q] for i in ids)/len(ids) for q in range(3)];rel,g=relate(list(ids))
    out['ast'][k]={"seg":sg,"c":[round(x,1) for x in cen],"rel":rel}
sg=out['con']['Cru']['seg'];out['ast']['Southern Cross']={"seg":sg,"c":out['con']['Cru']['c'],"rel":out['con']['Cru']['rel']}
for k in out['ast']:print(k,'|',out['ast'][k]['rel'])
for k in ['Ori','UMa','Tau','Cru','Sco','Leo']:print(k,'|',out['con'][k]['rel'])
# clusters (cluster distance from Gaia DR2: Pleiades 136 pc, Hyades 47.5 pc). Run fix_distances.py after this: it puts the Pleiades at one distance
def clus(names,dly):
    ids=[si(P[n]['hip']) for n in names if n in P];ids=[i for i in ids if i is not None]
    u=[sum(stars[i]['p'][k] for i in ids) for k in range(3)];L=math.hypot(*u)
    return {"m":ids,"c":[round(x/L*dly,1) for x in u],"names":[stars[i]['n'] for i in ids]}
KNOWN={  # memberships from Hipparcos studies: de Zeeuw et al. 1999 (AJ 117, 354); Brown, de Geus and de Zeeuw 1994 (A&A 289, 101)
 "Orion's Belt":"All three belong to the Orion OB1 association: hot young stars born from the same gas cloud, about 1,200 light-years away (Brown et al. 1994). The distances drawn here, from older measurements, are uncertain.",
 "Ori":"Its belt and sword stars belong to the Orion OB1 association, born from the same gas cloud about 1,200 light-years away (Brown et al. 1994). Betelgeuse and Bellatrix are much nearer, so the figure is not one group.",
 "Southern Cross":"Acrux, Mimosa and Imai belong to the Scorpius–Centaurus association, stars born together about 300 to 400 light-years away (de Zeeuw et al. 1999). Gacrux is a much nearer star that only lines up with them.",
 "Cru":"Acrux, Mimosa and Imai belong to the Scorpius–Centaurus association, stars born together about 300 to 400 light-years away (de Zeeuw et al. 1999). Gacrux is a much nearer star that only lines up with them.",
 "Sco":"Antares and most of the bright stars of the scorpion's head belong to the Scorpius–Centaurus association, stars born together about 470 light-years away (de Zeeuw et al. 1999). The tail stars are unrelated.",
 "Cen":"Several of its bright blue stars belong to the Scorpius–Centaurus association, the nearest group of young massive stars (de Zeeuw et al. 1999). Alpha Centauri, 4.4 light-years away, is unrelated.",
 "Lup":"Many of its bright stars belong to the Scorpius–Centaurus association, the nearest group of young massive stars (de Zeeuw et al. 1999).",
 "Per":"Mirfak is the brightest member of the Alpha Persei cluster, about 570 light-years away (de Zeeuw et al. 1999). Algol and the other stars are unrelated."}
for k,t in KNOWN.items():
    (out['ast'] if k in out['ast'] else out['con'])[k]['rel']=t
out['clu']={"Pleiades":clus(['Alcyone','Atlas','Electra','Maia','Merope','Taygeta','Pleione','Celaeno','Asterope','Sterope I','Sterope II'],443.6),
            "Hyades":clus(['Ain','Prima Hyadum','Secunda Hyadum','Chamukuy','Hyadum I','Hyadum II'],154.9)}
print(out['clu'])
out['zod']=zodiac(sys.argv[3])
out['stars']=[[s['n'],round(s['p'][0],1),round(s['p'][1],1),round(s['p'][2],1),round(s['d']),round(s['m'],1)] for s in stars]
json.dump(out,open(sys.argv[4],'w'),separators=(',',':'),ensure_ascii=False)
print(len(stars),'stars')
