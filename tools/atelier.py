"""atelier.py : formes simples -> OBJ. Unites : pixels (16 = 1 bloc). L'avant d'un objet regarde le nord (z=0). Faces dans le sens direct vues de dehors."""
import math,os,numpy as np
G=16.0
class Forme:
    def __init__(s): s.f=[]                      # (matiere, [(x,y,z)...], uv ou None)
    def q(s,m,p,uv=None): s.f.append((m,[tuple(map(float,a)) for a in p],uv))
    def boite(s,x0,y0,z0,x1,y1,z1,m,sauf='',b=0):
        """sauf : faces omises parmi h(aut) d(essous) n s e(st) o(uest) ; b : arete adoucie du dessus et des cotes"""
        if x1<x0: x0,x1=x1,x0
        if y1<y0: y0,y1=y1,y0
        if z1<z0: z0,z1=z1,z0
        if b:
            X=[x0,x0+b,x1-b,x1]; Z=[z0,z0+b,z1-b,z1]; Y=y1-b
            if 'd' not in sauf: s.q(m,[(X[1],y0,z0),(X[2],y0,z0),(x1,y0,Z[1]),(x1,y0,Z[2])]); s.q(m,[(X[1],y0,z0),(x1,y0,Z[2]),(X[2],y0,z1),(X[1],y0,z1)]); s.q(m,[(X[1],y0,z0),(X[1],y0,z1),(x0,y0,Z[2]),(x0,y0,Z[1])])
            bas=[(X[2],z0),(X[1],z0),(x0,Z[1]),(x0,Z[2]),(X[1],z1),(X[2],z1),(x1,Z[2]),(x1,Z[1])]; hau=[(X[2],Z[1]),(X[1],Z[1]),(X[1],Z[1]),(X[1],Z[2]),(X[1],Z[2]),(X[2],Z[2]),(X[2],Z[2]),(X[2],Z[1])]
            nom='n?o?s?e?'
            for i in range(8):
                a,c=bas[i],bas[(i+1)%8]; e,g=hau[i],hau[(i+1)%8]
                if nom[i] in sauf: continue
                s.q(m,[(a[0],y0,a[1]),(c[0],y0,c[1]),(c[0],Y,c[1]),(a[0],Y,a[1])])
                if e==g: s.q(m,[(a[0],Y,a[1]),(c[0],Y,c[1]),(e[0],y1,e[1])])
                else: s.q(m,[(a[0],Y,a[1]),(c[0],Y,c[1]),(g[0],y1,g[1]),(e[0],y1,e[1])])
            s.q(m,[(X[1],y1,Z[2]),(X[2],y1,Z[2]),(X[2],y1,Z[1]),(X[1],y1,Z[1])]); return
        F={'d':[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)],'h':[(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)],'n':[(x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0)],
           's':[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],'o':[(x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)],'e':[(x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1)]}
        for k,p in F.items():
            if k not in sauf: s.q(m,p)
    def tour(s,cx,cz,prof,m,n=10,bas=False,haut=True,y=0):
        """solide de revolution, prof=[(r,y)...] de bas en haut"""
        C=[(math.cos(2*math.pi*(i+.5)/n),math.sin(2*math.pi*(i+.5)/n)) for i in range(n)]
        P=lambda r,h,c:(cx+r*c[0],y+h,cz+r*c[1])
        for (r0,h0),(r1,h1) in zip(prof,prof[1:]):
            for i in range(n):
                a,b=C[i],C[(i+1)%n]
                if r0<1e-6: s.q(m,[P(0,h0,a),P(r1,h1,a),P(r1,h1,b)])
                elif r1<1e-6: s.q(m,[P(r0,h0,b),P(r0,h0,a),P(0,h1,a)])
                else: s.q(m,[P(r0,h0,b),P(r0,h0,a),P(r1,h1,a),P(r1,h1,b)])
        for ok,(r,h),sens in((bas,prof[0],1),(haut,prof[-1],-1)):
            if ok and r>1e-6:
                p=[P(r,h,c) for c in C][::sens]
                for i in range(1,n-1,2): s.q(m,[p[0]]+p[i:i+3])
    def cyl(s,cx,y0,cz,r,h,m,n=10,r2=None,bas=False,haut=True): s.tour(cx,cz,[(r,y0),(r if r2 is None else r2,y0+h)],m,n,bas,haut)
    def tube(s,pts,r,m,n=6,ferme=False,bouts=True):
        P=np.array(pts,float); k=len(P); A=[]
        d=np.array([(P[(i+1)%k]-P[i-1]) if ferme else P[min(i+1,k-1)]-P[max(i-1,0)] for i in range(k)]); d/=np.linalg.norm(d,axis=1)[:,None]
        u=np.cross(d[0],[0,1,0] if abs(d[0][1])<.9 else [1,0,0]); u/=np.linalg.norm(u)
        for i in range(k):
            u=u-d[i]*(u@d[i]); u/=np.linalg.norm(u); v=np.cross(d[i],u); A.append([P[i]+r*(math.cos(2*math.pi*(j+.5)/n)*u+math.sin(2*math.pi*(j+.5)/n)*v) for j in range(n)])
        for i in range(k if ferme else k-1):
            for j in range(n): a,b=A[i],A[(i+1)%k]; s.q(m,[a[j],a[(j+1)%n],b[(j+1)%n],b[j]])
        if bouts and not ferme:
            for a,z in((A[0][::-1],0),(A[-1],1)):
                for i in range(1,n-1,2): s.q(m,[a[0]]+a[i:i+3])
    def profil(s,pts,x0,x1,m,bouts=''):
        """profil (z,y) ferme, tourne dans le sens direct vu depuis l'est (+x), tire de x0 a x1"""
        n=len(pts); 
        for i in range(n): (za,ya),(zb,yb)=pts[i],pts[(i+1)%n]; s.q(m,[(x0,ya,za),(x0,yb,zb),(x1,yb,zb),(x1,ya,za)][::1])
        import mapbox_earcut as E
        t=E.triangulate_float64(np.array(pts,float),np.array([n])).reshape(-1,3)
        for c,x in(('o',x0),('e',x1)):
            if c in bouts:
                for a in t:
                    p=[(x,pts[i][1],pts[i][0]) for i in a]; no=np.cross(np.subtract(p[1],p[0]),np.subtract(p[2],p[0]))[0]; s.q(m,p if (no>0)==(c=='e') else p[::-1])
    def image(s,m,x0,y0,x1,y1,z,face='n',uv=(0,0,1,1)):
        """un panneau peint ; face n : regarde le nord, l'image se lit de face"""
        u0,v0,u1,v1=uv; U=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
        s.q(m,[(x1,y0,z),(x0,y0,z),(x0,y1,z),(x1,y1,z)] if face=='n' else [(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],U)
    def plat(s,m,x0,z0,x1,z1,y,uv=(0,0,1,1)): u0,v0,u1,v1=uv; s.q(m,[(x0,y,z1),(x1,y,z1),(x1,y,z0),(x0,y,z0)],[(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
    def texte(s,t,police,h,m,cx=8,y=0,z=0,ep=1,mc=None,lisse=2,cible=None):
        """lettres en relief qui regardent le nord ; rend [(centre x, faces)] si cible est une liste"""
        from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties
        import mapbox_earcut as E
        fp=FontProperties(fname=police); x=0; L=[]; esp=TextPath((0,0),'n',size=100,prop=fp).get_extents().width*.18; H=TextPath((0,0),'H',size=100,prop=fp).get_extents().height; k=h/H
        for c in t:
            if c==' ': x+=esp*k*3.2; continue
            p=TextPath((0,0),c,size=100,prop=fp); 
            e=p.get_extents(); p=p.interpolated(1); pol=[]
            for v in p.to_polygons(closed_only=True):
                v=np.array(v[:-1]); garde=[v[0]]
                for a in v[1:]:
                    if np.linalg.norm(a-garde[-1])>lisse*1.6: garde.append(a)
                if len(garde)>2: pol.append((np.array(garde)-[e.x0,0])*k+[x,0])
            L.append((x+e.width*k/2,pol)); x+=e.width*k+esp*k*1.0
        larg=x-esp*k
        for xc,pol in L:
            F=Forme(); aire=lambda p:.5*np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1])
            ar=[aire(p) for p in pol]; big=np.sign(ar[int(np.argmax(np.abs(ar)))])
            ext=[p for p,a in zip(pol,ar) if np.sign(a)==big]; tr=[p for p,a in zip(pol,ar) if np.sign(a)!=big]
            X=lambda u:cx+larg/2-u           # vu du nord, la gauche est a l'est
            from matplotlib.path import Path
            for e_ in ext:
                ts=[q for q in tr if Path(e_).contains_point(q.mean(0)) or Path(e_).contains_point(q[0])]; R=[e_]+ts; A=np.concatenate(R); T=E.triangulate_float64(A,np.cumsum([len(r) for r in R])).reshape(-1,3)
                for a in T:
                    p=A[a]; 
                    if aire(p)<0: p=p[::-1]
                    F.q(m,[(X(u),y+v,z) for u,v in p])
                for r in R:
                    si=aire(r)*(1 if r is e_ else -1); r=r if si>0 else r[::-1]
                    if r is not e_ and r is not e_[::-1]: pass
                    trou=not any(r is w or np.array_equal(r,w) or np.array_equal(r,w[::-1]) for w in [e_])
                    n=len(r)
                    for i in range(n):
                        a,b=r[i],r[(i+1)%n]; 
                        if trou: a,b=b,a
                        F.q(mc or m,[(X(a[0]),y+a[1],z+ep),(X(b[0]),y+b[1],z+ep),(X(b[0]),y+b[1],z),(X(a[0]),y+a[1],z)])
            if cible is None: s.f+=F.f
            else: cible.append((X(xc),F.f))
        return larg
    def pose(s,o,dx=0,dy=0,dz=0,rot=0,k=1,c=(8,8)):
        """ajoute o, tourne de rot degres autour de l'axe vertical c, agrandi k, deplace"""
        a=math.radians(rot); co,si=math.cos(a),math.sin(a)
        for m,p,uv in o.f: s.f.append((m,[(c[0]+k*((x-c[0])*co-(z-c[1])*si)+dx,k*y+dy,c[1]+k*((x-c[0])*si+(z-c[1])*co)+dz) for x,y,z in p],uv))
        return s
    def triangles(s): return sum(len(p)-2 for _,p,_ in s.f)
    def ecrire(s,chemin,mtl):
        V,T,L={},{},[]; cur=None
        for m,p,uv in sorted(s.f,key=lambda f:f[0]):
            q=[p[0]]
            for a in p[1:]:
                if max(abs(a[i]-q[-1][i]) for i in range(3))>1e-4: q.append(a)
            if uv is None and len(q)>1 and max(abs(q[0][i]-q[-1][i]) for i in range(3))<1e-4: q.pop()
            if len(q)<3: continue
            if uv is None:
                n=np.cross(np.subtract(q[1],q[0]),np.subtract(q[-1],q[0])); a=int(np.argmax(np.abs(n))); i,j=((2,1),(0,2),(0,1))[a]
                w=np.array([[c[i]/G,c[j]/G] for c in q]); w-=np.floor(w.min(0)+1e-6); e=w.max(0); w/=np.maximum(e,1); uv=w
            if m!=cur: L.append('usemtl '+m); cur=m
            t=[]
            for c,u in zip(q,uv): a=tuple(round(k/G,4) for k in c); b=tuple(round(float(k),4) for k in u); t.append(f'{V.setdefault(a,len(V)+1)}/{T.setdefault(b,len(T)+1)}')
            L.append('f '+' '.join(t))
        os.makedirs(os.path.dirname(chemin),exist_ok=True)
        g=lambda k:('%.4f'%k).rstrip('0').rstrip('.') or '0'
        open(chemin,'w',newline='\n').write(f'mtllib {mtl}\n'+''.join('v '+' '.join(map(g,v))+'\n' for v in V)+''.join('vt '+' '.join(map(g,v))+'\n' for v in T)+'\n'.join(L)+'\n')
def verifie(f):
    """rend la part de faces dont l'envers est visible : utile pour reperer un sens inverse sur un solide convexe"""
    c=np.mean([np.mean(p,0) for _,p,_ in f.f],0); bad=0
    for m,p,_ in f.f:
        n=np.cross(np.subtract(p[1],p[0]),np.subtract(p[2],p[0])); bad+=(np.mean(p,0)-c)@n<0
    return bad,len(f.f)
if __name__=='__main__':
    for nom,fn in(('boite',lambda f:f.boite(0,0,0,16,16,16,'a')),('boite b',lambda f:f.boite(0,0,0,16,16,16,'a',b=1)),('tour',lambda f:f.tour(8,8,[(0,0),(4,2),(5,6),(0,9)],'a')),('cyl',lambda f:f.cyl(8,0,8,4,6,'a',bas=True)),('tube',lambda f:f.tube([(0,0,0),(0,9,0),(0,16,0)],1,'a')),('profil',lambda f:f.profil([(0,0),(0,8),(8,8),(8,0)],0,16,'a','eo')),('texte I',lambda f:f.texte('I','C:/Windows/Fonts/arial.ttf',10,'a'))):
        f=Forme(); fn(f); print(nom,verifie(f),'triangles',f.triangles())
