"""Build data/craft_orbits.json from JPL Horizons osculating elements.  usage: python3 tools/build_craft_orbits.py data/craft_orbits.json hz/"""
import math,json,sys,os
D=math.pi/180
def kep(a,e,i,O,w,M):
    M=(M+math.pi)%(2*math.pi)-math.pi;E=M if e<.8 else math.pi*(1 if M>=0 else -1)
    for _ in range(60):
        d=(E-e*math.sin(E)-M)/(1-e*math.cos(E));E-=d
        if abs(d)<1e-12:break
    xp=a*(math.cos(E)-e);yp=a*math.sqrt(1-e*e)*math.sin(E)
    cw,sw,cO,sO,ci,si=math.cos(w),math.sin(w),math.cos(O),math.sin(O),math.cos(i),math.sin(i)
    return[(cw*cO-sw*sO*ci)*xp+(-sw*cO-cw*sO*ci)*yp,(cw*sO+sw*cO*ci)*xp+(-sw*sO+cw*cO*ci)*yp,sw*si*xp+cw*si*yp]
def rows(f,stop=None):
    out=[];on=False
    for l in open(f):
        if l.startswith('$$SOE'):on=True;continue
        if l.startswith('$$EOE'):break
        if on:
            c=[x.strip() for x in l.split(',')];jd=float(c[0])
            if stop and jd>stop:break
            ec,qr,inc,om,w,tp,n,ma,ta,a=map(float,c[2:12]);out.append([jd,a,ec,inc,om,w,ma,n])
    return out
def pos(r,jd):
    jd0,a,e,i,O,w,M,N=r[:8];return kep(a,e,i*D,O*D,w*D,(M+N*(jd-jd0))*D)
def thin(R,tol,center):
    keep=[R[0]]
    for k in range(1,len(R)):
        p=pos(keep[-1],R[k][0]);q=pos(R[k],R[k][0])
        if math.dist(p,q)>tol:keep.append(R[k-1] if R[k-1] is not keep[-1] else R[k])
    # verify
    worst=0;j=0
    for r in R:
        while j+1<len(keep) and keep[j+1][0]<=r[0]:j+=1
        worst=max(worst,math.dist(pos(keep[j],r[0]),pos(r,r[0])))
    return [[round(r[0],1)]+[float('%.9g'%x) for x in r[1:8]]+[center] for r in keep],worst
H=sys.argv[2] if len(sys.argv)>2 else 'hz/'  # folder of Horizons ELEMENTS CSV files (PSP.el, JUNOC.el, JUNO.el, EC.el, JUICE.el, LUCY.el, PSYC.el)
spec={"PSP":[("PSP",1e-4,0,None)],"JUNO":[("JUNOC",2e-4,0,None),("JUNO",1.5e-5,1,None)],
 "EC":[("EC",2e-4,0,2462560.5)],"JUICE":[("JUICE",2e-4,0,2463000.5)],"LUCY":[("LUCY",2e-4,0,None)],"PSYC":[("PSYC",2e-4,0,None)]}
out={"_about":"Osculating orbital elements from JPL Horizons (queried 2026-12-22), heliocentric or (center 1) jovicentric, ecliptic J2000, thinned so that propagating each row forward until the next stays within the stated tolerance of Horizons. Row: [JD TDB, a AU, e, i deg, node deg, arg peri deg, mean anomaly deg, mean motion deg/day, center]."}
for k,segs in spec.items():
    allr=[]
    for f,tol,c,stop in segs:
        R=rows(os.path.join(H,f+'.el'),stop);T,wst=thin(R,tol,c);allr+=T;print(k,f,len(R),'->',len(T),'worst %.2e AU'%wst,'last',R[-1][0])
    out[k]=allr
json.dump(out,open(sys.argv[1],'w'),separators=(',',':'))
