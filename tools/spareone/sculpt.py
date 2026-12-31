"""The light the finished art is painted with: cel shaded, in flat bands with an ink line. Every flat part is swollen into a rounded form, set on what lies under it,
and the whole figure is then lit at once: a warm key with soft shadow, a cool sky with occlusion, a rim, and skin that lets light through.
portrait.py, relight.py and odd.py all use light() from here."""
import numpy as np
from numba import njit
from scipy.ndimage import gaussian_filter as gf,distance_transform_edt as edt,map_coordinates as mc,zoom
import portrait as p
K,W=p.K,p.W
FLESH=p.FLESH|{'cold','hot','pale','drown'};WET=p.WET;METAL=p.METAL
HARD={'bone','tooth','chalk','bonec','boneh','nail'};WOOL={'black','coat','cloth','brown','clothr','clothy','rag','raghot','violet','steel'}
HIDE={'hide','wood','felt'}
@njit(cache=True,fastmath=True)
def relax(u,m,n,w):
    h,wd=u.shape
    for _ in range(n):
        for c in range(2):
            for y in range(1,h-1):
                for x in range(1+((y+c)&1),wd-1,2):
                    if m[y,x]>0:u[y,x]+=w*((u[y-1,x]+u[y+1,x]+u[y,x-1]+u[y,x+1]+2.)*.25-u[y,x])
def inflate(m,d):
    """height over a mask, in pixels: round in section, however the outline runs"""
    R=d.max();f=max(1,int(R/9));q=m[::f,::f].astype(np.float64);q[0]=q[-1]=0;q[:,0]=q[:,-1]=0
    dd=d[::f,::f]/f;r=R/f;u=np.clip(dd*(2*r-dd),0,None)*.8*q;relax(u,q,34,1.72)
    if f>1:u=mc(u,np.mgrid[:m.shape[0],:m.shape[1]]/f,order=1,mode='nearest')
    z=np.sqrt(np.clip(u,0,None))*f;e=np.sqrt(np.clip(d*(2*R-d),0,None));return np.where(d<2*f,np.minimum(z,e) if f==1 else e*np.clip(z/(e+1e-6),.6,1),z)*m
@njit(cache=True,fastmath=True)
def shade(Z,A,k,kx,ky,kz,nd,ns,rad):
    h,w=Z.shape;ao=np.ones((h,w),np.float32);sh=np.ones((h,w),np.float32);kl=np.hypot(kx,ky);dx,dy,tl=kx/kl,ky/kl,kz/kl
    for y in range(h):
        for x in range(w):
            if A[y,x]<.02:continue
            z=Z[y,x];o=0.;j=((x*7+y*13)%16)/16.
            for a in range(nd):
                t=6.28318*(a+j)/nd;c,s=np.cos(t),np.sin(t);b=0.
                for i in range(1,ns+1):
                    r=rad*(i/ns)**1.7+1.;yy,xx=int(y+s*r),int(x+c*r)
                    if 0<=yy<h and 0<=xx<w and A[yy,xx]>.5:
                        q=(Z[yy,xx]-z)/r
                        if q>0:
                            q=q/np.sqrt(1+q*q)*(1-(r/rad)**2*.7)
                            if q>b:b=q
                o+=b
            ao[y,x]=1-o/nd
            m=0.;r=1.5+j
            while r<k*17:
                yy,xx=int(y+dy*r),int(x+dx*r)
                if not(0<=yy<h and 0<=xx<w):break
                if A[yy,xx]>.5:
                    q=(Z[yy,xx]-z-r*tl-.35*k*.3)/(r*.16+k*.25)
                    if q>m:m=q
                    if m>1:m=1.;break
                r*=1.09;r+=.4
            sh[y,x]=1-m
    return ao,sh
INK=(13,11,14)
step=lambda v,a,w:np.clip((v-a)/w+.5,0,1)
def cel(C,nx,ny,nz,sd,ao,al,SK,SP,GL,k,smoke=False,key=(1.,.93,.8),sh=(.33,.36,.56)):
    """three flat tones and a hard glint"""
    s=max(.8,k*.16);nx,ny,nz=[gf(q,s) for q in(nx,ny,nz)];l=nx*KEY[0]+ny*KEY[1]+nz*KEY[2];d=np.minimum(l,gf(sd,k*.12)*1.2-.1);w=.05
    lit=step(d,.57,w);hi=step(l*lit,.9,w);deep=step(gf(ao,k*.3),.34,.08)
    c=(C@np.array((.3,.59,.11)))[...,None];C=np.clip(C,0,None);C=C*(1+.38*SK[...,None]);C=C*(1+.9*np.clip(1-c/.07,0,1)*(1-SK[...,None]));c=(C@np.array((.3,.59,.11)))[...,None];C=np.clip(c+(C-c)*1.04,0,None);key,sh=np.array(key),np.array(sh);sk=SK[...,None];sh=sh*(1-sk)+np.array((.46,.30,.42))*sk
    t=sh*(.55+.45*deep[...,None])*(1-lit[...,None])+key*(1+.32*hi[...,None])*lit[...,None];o=C*t*1.5
    r=nx*RIM[0]+ny*RIM[1]+nz*RIM[2];o=o+(step(r,.70,.06)*step(ao,.45,.1))[...,None]*(C*np.array((.6,.9,1.5))*1.1+np.array((.02,.03,.05)))
    hx,hy,hz=KEY[0],KEY[1],KEY[2]+1;nh=(nx*hx+ny*hy+nz*hz)/np.sqrt(hx*hx+hy*hy+hz*hz);g=step(nh,.992-.012*np.clip(SP,0,1),.004)*step(SP,.2,.05)*lit;o=o+g[...,None]*np.array((.8,.78,.72))*np.clip(SP*1.6,0,1)[...,None]
    if smoke:q=np.hypot(X-74,Y-54);w_=step(((74-X)*nx+(54-Y)*ny+9*nz)/(q+9)*np.clip(1-q/30,0,1),.42,.05)*(1-lit*.4);o=o+C*w_[...,None]*np.array((1.5,.55,.16))
    return o
def lines(OW,Z,al,C,k):
    """ink: heavy round the outside, lighter where one thing lies over another, and only where they differ"""
    a=al>.5;d=edt(a);out=np.clip(k*.62-d+.5,0,1)*a if a.any() else 0*al;e=np.zeros(al.shape)
    lc=np.clip(C,0,None)**.45
    for ax in(0,1):
        n=np.roll(OW,-1,ax);m=(OW!=n)&a&np.roll(a,-1,ax);dz=np.abs(np.roll(Z,-1,ax)-Z)/k;dc=np.abs(np.roll(lc,-1,ax)-lc).sum(-1);e[m&((dz>.55)|(dc>.16))]=1
    if e.any():q=edt(e<.5);e=np.clip(k*.27-q+.6,0,1)*a
    return np.maximum(out,e)
lin=lambda c:(np.asarray(c,float)/255)**2.2
KEY=np.array((-.5,-.55,.67));KEY/=np.linalg.norm(KEY);RIM=np.array((.86,-.34,-.1));RIM/=np.linalg.norm(RIM)
T=p.T;X,Y,N=p.X,p.Y,p.N
def warp(seed,sx,sy,k):
    """cloth: long soft folds that wander, and pinch where they meet"""
    a=p.noise(seed,6,6);b=p.noise(seed+1,6,6);n=p.noise(seed+2,sx,sy);yy,xx=np.mgrid[:T,:W].astype(float);n=mc(n,[yy+b*K*2,xx+a*K*k],order=1,mode='nearest');return n
FO=warp(31,2.5,16,2.6);FO=np.tanh(FO*1.1)*.75-np.exp(-(FO*2.2)**2)*.22;CR=warp(41,5,1.7,4.);CR=np.maximum(CR,-.2)
LUM=p.noise(51,5,6);WRK=warp(61,2.2,.42,1.6);WRK=-np.exp(-(WRK*2.6)**2);VEN=np.exp(-(warp(71,1.6,1.9,3.)*7)**2);BLO=p.noise(81,2.2,2.0)
CLOTH={'black':1,'coat':1,'cloth':1,'brown':1,'rag':1}
WARD=[lin(c)/lin((62,68,82)) for c in((62,66,76),(74,58,48),(56,68,60),(88,76,58),(70,54,58),(54,64,82),(82,78,72),(48,46,48))]
STATE=dict(ward=WARD[0],wear=1.,prop=0)
GRV=warp(91,.5,9,1.2);GRH=warp(95,9,.5,1.2);RUS=p.noise(97,1.6,2.6)*.7+p.noise(98,.5,.9)*.5
def albedo(rn,b):
    r=np.array(p.RAMP[rn],float);t=np.clip(.64+b*.42,.12,.94)*(len(r)-1);i=min(int(t),len(r)-2);u=t-i;c=lin(r[i]*(1-u)+r[i+1]*u)
    if rn=='skin':c=c*p.FACE['tint']**1.6
    if rn in FLESH:g=c.mean();c=(c*.8+g*.2)*(1.12,.97,.9)
    if rn in CLOTH:c=c*STATE['ward']*1.25
    return c
def ext(Z,A,s):
    """what lies beneath, carried past its own edge"""
    w=gf(A,s);w2=gf(A,s*4);a=gf(Z*A,s)/(w+1e-6);b=gf(Z*A,s*4)/(w2+1e-6);t=np.clip(w*4,0,1);return np.where(w2>1e-5,a*t+b*(1-t),0)
def light(f,smoke):
    sh_=(T,W);C=np.zeros((T,W,3));al=np.zeros(sh_);Z=np.zeros(sh_);NX=np.zeros(sh_);NY=np.zeros(sh_);SP=np.zeros(sh_);GL=np.full(sh_,.6);SK=np.zeros(sh_);PL=np.zeros((T,W,3));PR=np.zeros(sh_);OW=np.zeros(sh_,np.int32);HO=np.zeros(sh_)
    dots={}
    for i,q,c in f.px:dots.setdefault(i,[]).append((q,c))
    own=[0]
    def mix(S,a,c,sp,gl,sk):
        for M_,v in((SP,sp),(GL,gl),(SK,sk)):M_[S]=M_[S]*(1-a)+v*a
        C[S]=C[S]*(1-a[...,None])+c*a[...,None];OW[S]=np.where(a>.5,own[0],OW[S]);PR[S]*=1-a;PL[S]*=(1-a)[...,None]
    def paint(items,over):
        m=np.zeros(sh_,bool);co=np.zeros((T,W,3),np.float32)
        for q,c in items:
            c=lin(c)
            for a,b in q:
                x,y=int(round(a*K)),int(round(b*K))
                if 0<=y<T and 0<=x<W:m[y:y+K,x:x+K]=1;co[y:y+K,x:x+K]=c
        if not m.any():return
        ys,xs=np.nonzero(m);g=4*K;S=np.s_[max(0,ys.min()-g):ys.max()+g,max(0,xs.min()-g):xs.max()+g];m=m[S];co=co[S]
        er=edt(m)>1.15*K
        if er.any():op=edt(~er)<=1.2*K;m=op|(m&~(edt(~op)<=.8*K))
        cw=(co.sum(-1)>0).astype(float);v=gf(cw,K*.2);v2=gf(cw,K);c=np.stack([np.where(v>.02,gf(co[...,i]*1.,K*.2)/(v+1e-6),gf(co[...,i]*1.,K)/(v2+1e-6)) for i in range(3)],-1)
        fm=gf(m.astype(float),K*.38);q=np.clip(fm*2.5-.72,0,1);A=al[S]
        if not over:q=q*A
        lu=c.mean(-1);li=np.clip(lu*9-.25,0,1);H=np.sqrt(np.clip(fm*1.6-.3,0,1));up=gf(H*(li*1.1-(1-li)*.35),max(1,.07*K))*K;gy,gx=np.gradient(up);k=np.clip(fm*2,0,1);j=1-q*li;big=q*li*(er.any());Z[S]=Z[S]*(1-big)+ext(Z[S],(A>.5).astype(float),1.6*K)*big;NX[S]=NX[S]*j-gx*k;NY[S]=NY[S]*j-gy*k;Z[S]+=up*li*.9
        wet=((c[...,0]>.09)&(c[...,1]<.05)&(c[...,2]<.05)).astype(float);o_=OW[S].copy();mix(S,q*.95,c,.1+.4*wet,.5-.34*wet,0*wet);al[S]=np.maximum(A,q)
        if not er.any():OW[S]=np.where(A>.5,o_,OW[S])
    def mids(i):
        for k,o in f.mid:
            if k==i:pre(o)
    def pre(o):
        a=np.zeros(sh_);c=np.zeros((T,W,3));(p.sphere if o[0]=='eye' else p.cig)(c,a,*o[1:]);PL[:]=PL*(1-a[...,None])+c;PR[:]=PR*(1-a)+a;np.maximum(al,a,out=al)
        if o[0]=='eye':x,y,r=o[1:4];Z[:]=np.where(a>.5,Z+np.sqrt(np.clip(r*r-(X-x)**2-(Y-y)**2,0,None))*K*.55,Z)
        else:Z[:]=np.where(a>.5,Z+K,Z)
    mids(0)
    for i,(m,sh,rn) in enumerate(f.L):
        m=m[:T];own[0]=i+1
        if m.any():
            ys,xs=np.nonzero(m);g=5*K;y0,y1,x0,x1=max(0,ys.min()-g),min(T,ys.max()+g),max(0,xs.min()-g),min(W,xs.max()+g);S=np.s_[y0:y1,x0:x1];M=m[S].astype(float);b=float(np.median((sh[:T][S]-.62)[m[S]]))
            flesh=rn in FLESH;d=edt(M);R=d.max()/K;cut=ys.max()>=T-2
            s=max(.5,min(.34*R,.5 if flesh or rn in HARD else .3 if STATE['prop'] else 1.)*K);B=gf(M,s,mode='nearest');a=np.clip((B-.5)*s*2.2+.5,0,1);mm=B>.5
            if not mm.any():mm=m[S];a=gf(M,.6)
            pad=np.pad(mm,((0,6*K if cut else 1),(1,1)),mode='edge' if cut else 'constant');d=edt(pad);h=inflate(pad.astype(float),d)[:mm.shape[0],1:-1]
            if cut and mm.shape!=h.shape:h=h[:mm.shape[0]]
            A=al[S];cov=(A*mm).sum()/mm.sum();t=lambda k:N[k][S];over=SK[S]*(1-PR[S]);fl=(over*mm).sum()/mm.sum()
            if flesh and fl>.8:
                # carve it, or raise it, out of the flesh already there
                Zs=ext(Z[S],(A>.5).astype(float),.35*K)
                if b<-.2:w=gf(M,max(1,min(.55*R,1.1)*K));dl=-w*min(1.5,-b*1.7)*min(R,2.8)*K*1.05;aw=np.clip(w*1.2,0,1)
                else:w=gf(h,max(.8,min(.3*R,.45)*K));dl=w*(1.9 if b>.02 and R>1.7 else .85 if R>1.4 else .7);aw=np.clip(gf(M,.4*K)*1.5,0,1)
                Zn=Zs+dl;gy,gx=np.gradient(gf(Zn,.05*K));z2=np.where((A>.5)&(aw>.02),Zn,Z[S]);e=np.clip(gf((aw>.02).astype(float),K*.3)*2-1,0,1)*over
                NX[S]=NX[S]*(1-e)-gx*e;NY[S]=NY[S]*(1-e)-gy*e;Z[S]=z2
                q=(np.clip(gf(M,max(1.,min(.5*R,.95)*K))*(1.25 if R>1 else 1.8),0,1)*over*min(.8,-b*1.3) if b<-.2 else np.clip(gf(M,.6*K)*1.2,0,1)*over*.3);c=albedo(rn,b*.35);
                if b<-.3:c=c*(.66,.52,.52)
                elif b>.12:c=c*(1.1,.86,.8)
                q=np.clip((gf(q,.1*K)-.3)*K*.9,0,1)*.5*over
                C[S]=C[S]*(1-q[...,None])+c*q[...,None];al[S]=np.maximum(A,a)
            else:
                Zs=ext(Z[S],(A>.5).astype(float),1.6*K) if cov>.02 else 0*h
                if cov>.72 and R>1.1:th=(1.1+.22*R)*K;h=th*(1-np.exp(-h/th*1.5))
                elif cov>.72:h=h*.8
                else:h=h*(.86 if rn in WOOL else .95);Zs=Zs*(.35 if cov<.4 else .7)
                pr=STATE['prop'] and not flesh and rn not in WET and rn not in('black','rag','raghot')
                if pr and R>1.2:th=(.5+.16*R)*K;h=th*(1-np.exp(-h/th*2.6))
                dt=0*h
                if rn in WOOL and rn not in METAL and R>2:
                    v=np.clip(d[:mm.shape[0],1:-1]/K/2.2,0,1);lo=np.clip((Y[S]-38)/40,.35,1);dt=(FO[S]*1.05*lo+CR[S]*.42)*v*min(1,R/6)*STATE['wear'];dt=dt+t('grain')*.018
                elif flesh:dt=t('skin')*.05+t('pore')*.035+t('lump')*.1*min(1,R/2)+WRK[S]*.12*min(1,R/2)
                elif rn in WET:dt=t('lump')*.12
                elif rn=='fur':dt=t('fibre')*.22
                elif rn in HIDE:dt=t('lump')*.06+t('blot')*.12+t('grain')*.02
                elif rn in METAL:dt=t('blot')*.05
                else:dt=t('blot')*.05+t('grain')*.012
                dt=dt*0+(gf(FO[S]*1.35*lo+CR[S]*.22,.35*K)*v*min(1,R/6)*STATE['wear'] if rn in WOOL and rn not in METAL and R>2 else 0);Zn=Zs+h+dt*K;gy,gx=np.gradient(gf(Zn,.6));e=a;NX[S]=NX[S]*(1-e)-gx*e;NY[S]=NY[S]*(1-e)-gy*e;Z[S]=np.where(mm,Zn+.2*K,Z[S])
                c=np.broadcast_to(albedo(rn,b),h.shape+(3,)).copy()
                if pr:
                    g=(GRV if y1-y0>x1-x0 else GRH)[S]
                    if rn in HIDE:c=c*np.array((.62,.66,.74))*np.where(g<-1.05,.55,np.where(g>1.2,1.3,1.))[...,None];Q=gf(Zn,.6)
                    else:
                        w=np.clip((gf(RUS[S],.25*K)-.62)*K*.8,0,1)*(.95 if rn in METAL else .7);c=c*(.62,.6,.58)*(1-w[...,None])+lin((112,58,30))*w[...,None];Q=gf(Zn,.6)
                    gy,gx=np.gradient(Q);NX[S]=NX[S]*(1-a)-gx*a;NY[S]=NY[S]*(1-a)-gy*a
                if 0:z=np.clip(BLO[S],-1.6,1.6);v=VEN[S]*.16;c=c*np.stack([1+.03*z-v,1-.085*z-v*.8,1-.07*z-v*.3],-1)
                if rn in WOOL and rn not in METAL and R>2:
                    # worn pale where it rubs, dark where it does not
                    pass
                sp,gl=(.034,.46) if flesh else (.6,.16) if rn in WET else (.9,.3) if rn in METAL else (.12,.3) if rn in HARD else (.07,.45) if rn in HIDE else (.035,.7)
                mix(S,a,c,sp,gl,1. if flesh else .5 if rn in WET else 0);al[S]=np.maximum(A,a)
        if i+1 in dots:paint(dots[i+1],False)
        mids(i+1)
    if f.acc:
        by={}
        for x,y,c in f.acc:by.setdefault(tuple(c),[]).append((x,y))
        paint([(q,c) for c,q in by.items()],True)
    for o in f.hi:pre(o)
    # ---------- all of it at once
    q=1/np.sqrt(NX*NX+NY*NY+1);nx,ny,nz=NX*q,NY*q,q;Zf=gf(Z,.6);ao,sd=shade(Zf.astype(np.float32),al.astype(np.float32),float(K),*KEY,12,7,11.*K)
    sg=gf(al,1);sd=gf(sd*al,K*.18)/(gf(al,K*.18)+1e-6);ao=gf(ao*al,K*.12)/(gf(al,K*.12)+1e-6);ao=np.clip(ao,0,1)**1.5
    l=nx*KEY[0]+ny*KEY[1]+nz*KEY[2];wr=np.clip((l+.3)/1.3,0,1)**1.3;df=np.clip(l,0,1)*(1-SK)+wr*SK
    key=(df*sd)[...,None]*np.array((1.,.86,.68))*2.7
    if STATE.get('ink'):cel.ow=OW
    out=cel(C,nx,ny,nz,sd,ao,al,SK,SP,GL,float(K),smoke)
    out=np.clip(out,0,1);im=255*out**(1/2.2)
    ink=lines(OW,Z,al,C,float(K));k=(ink*.96*(1-(.9*PR if STATE.get('ink') else 0)))[...,None];im=im*(1-k)+np.array(INK)*k
    im=im*(1-PR[...,None])+np.clip(PL*(1.1 if not STATE.get('ink') else np.array((1.0,.93,.78))),0,255)
    if getattr(f,'veil',None):
        v=f.mask(f.veil)[:T];n=np.clip(1-np.minimum(np.abs(((X+Y)*1.05)%1.9-.95),np.abs(((X-Y)*1.05)%1.9-.95))*5.5,0,1)*.6*v;b=.3*v*al;im*=(1-b)[...,None];im[:]=im*(1-n[...,None])+np.array((13,12,15.))*n[...,None];np.maximum(al,n,out=al)
    if getattr(f,'jar',None):
        x0,y0,x1,y1=f.jar;q=np.hypot(np.maximum(np.abs(X-(x0+x1)/2)-(x1-x0)/2+6,0),np.maximum(np.abs(Y-(y0+y1)/2)-(y1-y0)/2+6,0))-6;m=np.clip(-q*K+.5,0,1);u=(X-x0)/(x1-x0)*2-1;fr=np.clip(1+q/3.2,0,1)**2.2*m
        lq=m*np.clip((Y-20-.25*N['lump'])*K*.5,0,1);t=lq[...,None];im=im*(1-t)+(im*np.array((.6,.74,.52))+np.array((12,30,18))*(1.1-u*.5+.2*N['blot'])[...,None])*t;c=np.array((14,32,22.))*(1.2-u*.5+.2*N['blot'])[...,None];w=(lq*(1-al))[...,None]*.8;im=np.where(al[...,None]<.5,c,im);al=np.maximum(al,lq*.8)
        sf=np.exp(-((Y-20.3-.25*N['lump'])/.35)**2)*m;hl=np.exp(-((u+.72)/.07)**2)*np.clip((Y-17)/4,0,1)*np.clip((52-Y)/8,0,1)*.75+np.exp(-((u-.8)/.04)**2)*np.clip((Y-24)/6,0,1)*np.clip((58-Y)/6,0,1)*.35
        g=np.clip(fr*.55+sf*.4+hl*m,0,.95);im=im*(1-g[...,None])+np.array((186,214,200))*(.55+.5*hl)[...,None]*g[...,None];al=np.maximum(al,np.maximum(g,m*.12))
    if getattr(f,'beam',None):
        x0,y0=f.beam;u=np.clip((X-x0)/38,0,1);q=np.exp(-((Y-y0)/(2+(X-x0).clip(0)*.2))**2*1.4)*(X>x0)*(1-u)**1.2*.75;im=im*(1-q[...,None])+np.array((250,226,160))*q[...,None];al=np.maximum(al,q)
    return im,al
def ball(im,al,x,y,r,iris,look):
    """an eye in five flat colours"""
    aa=lambda q:np.clip(q*K+.5,0,1)[...,None];d=np.hypot(X-x,Y-y);m=np.clip((r-d)*K+.5,0,1);c=np.zeros((T,W,3))+np.array((236,228,206.));c=c*(1-aa(np.hypot(X-x+r*.42,Y-y+r*.42)-r*1.12)*np.array((.42,.40,.24)))
    if r>4:v=(np.clip(d/r-.6,0,1)>0)*(np.abs(np.sin(np.arctan2(Y-y,X-x)*5+N['lump']*.8))<.07);c=np.where(v[...,None],np.array((168,40,36.)),c)
    k=r*(.58 if r>3 else .62);lx,ly=x+look[0]*(1 if r>3 else 1),y+look[1];e=np.hypot(X-lx,Y-ly);ir=np.array(iris,float)
    for q,cc in((k,ir*.35),(k*.84,ir*.8),(k*.46,np.array((8,6,9.)))):t=aa(q-e);c=c*(1-t)+cc*t
    t=aa(k*.8-e)*aa(e-k*.46)*aa((Y-ly)-k*.1);c=c*(1-t)+np.clip(ir*1.25+18,0,255)*t
    t=aa(r*.19-np.hypot(X-x+r*.3,Y-y+r*.34));c=c*(1-t)+255*t;t=aa(r*.09-np.hypot(X-x-r*.28,Y-y-r*.3));c=c*(1-t)+255*t
    t=aa(d-r+max(.28,r*.09));c=c*(1-t)+np.array(INK)*t;im[:]=im*(1-m[...,None])+c*m[...,None];np.maximum(al,m,out=al)
def stub(im,al,x0,y0,x1,y1):
    L=np.hypot(x1-x0,y1-y0);u=((X-x0)*(x1-x0)+(Y-y0)*(y1-y0))/L;v=((Y-y0)*(x1-x0)-(X-x0)*(y1-y0))/L;b=lambda h,o=0:np.clip((h-np.abs(v))*K+.5,0,1)*np.clip((u+o)*K+.5,0,1)*np.clip((L+o-u)*K+.5,0,1)
    m=b(1.25,.3);n=b(.92)[...,None];c=np.where((u<3.4)[...,None],(222,150,62.),(244,238,222.));c=np.where((v>.25)[...,None],c*np.array((.72,.7,.8)),c);c=np.where((u>L-1.8)[...,None],np.where((v>.2)[...,None],(206,54,20.),(255,140,44.)),c);c=np.array(INK)*(1-n)+c*n;im[:]=im*(1-m[...,None])+c*m[...,None];np.maximum(al,m,out=al)
p.sphere=ball;p.cig=stub
def dress(i):
    c=np.random.default_rng(i*13+3);STATE['ward']=WARD[c.integers(len(WARD))]

def pose(img,i,k=1.):
    """nobody stands to attention: a hip out, a shoulder down, the head to one side. img is a whole figure, K pixels to the unit"""
    c=np.random.default_rng(i*17+11);sg=c.choice((-1,1));h,w=img.shape[:2];y,x=np.mgrid[:h,:w].astype(np.float32)/K
    ss=lambda a,b,v:np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1))
    A,B,C_=c.uniform(1.6,3.4)*sg*k,c.uniform(1.2,3.2)*sg*k,c.uniform(.03,.09)*-sg*k
    lean=A*np.sin(np.clip((228-y)/150,0,1.25)*np.pi*.8)
    dy=B*np.clip((x-60)/34,-1.3,1.3)*ss(26,52,y)*(1-ss(96,150,y))
    t=C_*(1-ss(40,56,y));xs,ys=x-60,y-46;sx=60+xs*np.cos(t)+ys*np.sin(t);sy=46-xs*np.sin(t)+ys*np.cos(t)
    mx,my=((sx-lean)*K).astype(np.float32),((sy-dy)*K).astype(np.float32)
    import cv2;q=img.astype(np.float32);q[...,:3]*=q[...,3:]/255;q=cv2.remap(q,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT);q=np.clip(q,0,255);q[...,:3]=np.clip(q[...,:3]*255/np.maximum(q[...,3:],1),0,255);return q.astype(np.uint8)
