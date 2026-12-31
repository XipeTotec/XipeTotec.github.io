"""What stands along both sides of the road in the seven places, built in metres with real depth and then lit.
Run: python3 walls.py [place ...]   writes img/place/left0-6.webp (72 by 9 metres) and right0-6.webp (112 by 26)."""
import os,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import cv2
from sculpt import shade,step,INK
from scipy.ndimage import distance_transform_edt as edt
OUT='../../img/place/';F32=np.float32
lin=lambda c:((np.asarray(c,F32)/255)**2.2).astype(F32)
FOG=[(50,58,66),(46,60,58),(92,78,68),(38,62,54),(74,50,74),(22,18,16),(76,62,62)]
def gf(a,s):return cv2.GaussianBlur(np.asarray(a,F32),(0,0),max(s,.3),borderType=cv2.BORDER_REPLICATE)
def noise(seed,h,w,sx,sy):
    """soft noise that meets itself at the sides"""
    fx,fy=max(1,int(sx/2.5)),max(1,int(sy/2.5));a=np.random.default_rng(seed).normal(0,1,(h//fy+9,max(4,w//fx))).astype(F32);p=min(a.shape[1],int(sx/fx*4)+2);a=np.concatenate([a[:,-p:],a,a[:,:p]],1);a=cv2.GaussianBlur(a,(0,0),sigmaX=max(.3,sx/fx),sigmaY=max(.3,sy/fy))
    a=a[4:-4,p:-p];a=cv2.resize(np.concatenate([a,a[:,:1]],1),(w+int(w/a.shape[1])+1,h),interpolation=cv2.INTER_CUBIC)[:,:w];return a/(a.std()+1e-6)
def fbm(seed,h,w,s,k=1,o=5):
    r=0
    for i in range(o):r=r+noise(seed+i,h,w,max(.5,s/2**i),max(.5,s*k/2**i))*.55**i
    return r/r.std()
FN=lambda n,s:ImageFont.truetype(FONTS[n],s)
import subprocess
FONTS={k:subprocess.run(['fc-match','-f','%{file}',v],capture_output=True,text=True).stdout for k,v in dict(sans='Anton',serif='Crimson Text:bold',slab='Archivo Black').items()}
class Yard:
    def __init__(s,wm,hm,S,seed):
        s.S=S;s.w,s.h=int(wm*S),int(hm*S);s.wm,s.hm=wm,hm;q=(s.h,s.w);s.seed=seed
        s.Z=np.zeros(q,F32);s.A=np.zeros(q,F32);s.C=np.zeros(q+(3,),F32);s.E=np.zeros(q+(3,),F32);s.G=np.full(q,.0,F32);s.I=np.zeros(q,F32);s.O=np.zeros(q,np.int32);s.n=0;s.R=np.random.default_rng(seed)
        n=lambda i,a,b:noise(seed*100+i,*q,a*S,b*S);s.N=dict(blot=n(1,.5,.5),big=n(2,3,2),mid=n(3,.09,.09),fine=noise(seed*100+4,*q,.7,.7),gh=n(5,.7,.018),gv=n(6,.018,.7),streak=n(7,.035,1.1),streak2=n(8,.12,1.7))
    def put(s,m,ox,oy,z,c,gl=0,tex=.12,over=True,e=None,mode='set',ink=1):
        """m: coverage 0..1 at pixel (ox,oy); z: height in metres, number or array"""
        s.n+=1
        for sh in(0,-s.w,s.w):
            x0,y0=max(0,ox+sh),max(0,oy);x1,y1=min(s.w,ox+sh+m.shape[1]),min(s.h,oy+m.shape[0])
            if x1<=x0 or y1<=y0:continue
            a=np.s_[y0:y1,x0:x1];b=np.s_[y0-oy:y1-oy,x0-ox-sh:x1-ox-sh];M=m[b];z_=z[b] if isinstance(z,np.ndarray) else np.float32(z)
            if not over:M=M*(z_>s.Z[a])
            k=M[...,None];cc=c[b] if isinstance(c,np.ndarray) and c.ndim==3 else lin(c);v=1.;s.I[a]=np.where(M>.5,ink,s.I[a]);s.O[a]=np.where(M>.5,s.n,s.O[a])
            s.C[a]=s.C[a]*(1-k)+cc*v*k;s.E[a]*=1-k;s.Z[a]=np.where(M>.5,z_,s.Z[a]);s.A[a]=np.maximum(s.A[a],M);s.G[a]=s.G[a]*(1-M)+gl*M
            if e is not None:s.E[a]+=(e[b] if isinstance(e,np.ndarray) else lin(e))*k
    def px(s,x,y):return int(round(x*s.S)),int(round((s.hm-y)*s.S))
    def box(s,x0,y0,x1,y1,z,c,**k):
        a,b=s.px(x0,y1);d,e=s.px(x1,y0);d=max(d,a+1);e=max(e,b+1);gr=k.pop('grain',0);m=np.ones((e-b,d-a),F32);z=np.full(m.shape,z,F32)
        bv=k.pop('bevel',.02)*s.S
        if bv>.7 and min(m.shape)>4:
            i=np.minimum(np.arange(m.shape[1]),np.arange(m.shape[1])[::-1])[None]+.5;j=np.minimum(np.arange(m.shape[0]),np.arange(m.shape[0])[::-1])[:,None]+.5;z=z-(1-np.clip(np.minimum(i,j)/bv,0,1))**2*bv/s.S
        if gr:g=s.N['gh' if gr=='h' else 'gv'];Y=np.arange(b,e)%s.h;X=(np.arange(a,d)+int(x0*977))%s.w;g=g[np.ix_(Y,X)].clip(-2,1.6);z=z+g*.006;c=lin(c)*np.where(g<-.95,.62,np.where(g>1.25,1.25,1.))[...,None]
        s.put(m,a,b,z,c,**k)
    def poly(s,p,z,c,rnd=0,flat=1.,**k):
        q=np.array([s.px(*a) for a in p]);g=3;ox,oy=q.min(0)-g;w,h=q.max(0)-q.min(0)+2*g+1;im=np.zeros((h,w),np.uint8);cv2.fillPoly(im,[(q-(ox,oy)).astype(np.int32)],255,lineType=cv2.LINE_AA);m=im.astype(F32)/255;Z=np.full(m.shape,z,F32)
        if rnd:
            d=cv2.distanceTransform((im>127).astype(np.uint8),cv2.DIST_L2,5);r=min(rnd*s.S,d.max()+1);Z+=np.sqrt(np.clip(1-(1-np.minimum(d/r,1))**2,0,1))*r/s.S*flat
        s.put(m,int(ox),int(oy),Z,c(m.shape,ox,oy) if callable(c) else c,**k)
    def tube(s,p,z,c,sq=1.,**k):
        """p: (x,y,r) along a line that may bend"""
        p=np.array(p,float);r=p[:,2].max()+3/s.S;x0,y1=s.px(p[:,0].min()-r,p[:,1].min()-r);x1,y0=s.px(p[:,0].max()+r,p[:,1].max()+r);H=np.full((y1-y0,x1-x0),-9,F32);m=np.zeros_like(H)
        for a,b in zip(p,p[1:]):
            R=max(a[2],b[2])+2/s.S;u0,v1=s.px(min(a[0],b[0])-R,min(a[1],b[1])-R);u1,v0=s.px(max(a[0],b[0])+R,max(a[1],b[1])+R);u0,u1,v0,v1=max(u0-x0,0),u1-x0,max(v0-y0,0),v1-y0
            if u1<=u0 or v1<=v0:continue
            Y,X=np.mgrid[v0:v1,u0:u1].astype(F32);X=(X+x0+.5)/s.S;Y=s.hm-(Y+y0+.5)/s.S;X=X[:H.shape[0]-v0,:H.shape[1]-u0];Y=Y[:H.shape[0]-v0,:H.shape[1]-u0];d=b[:2]-a[:2];L=d@d+1e-9;t=np.clip(((X-a[0])*d[0]+(Y-a[1])*d[1])/L,0,1);q=np.hypot(X-a[0]-t*d[0],Y-a[1]-t*d[1]);r_=a[2]+(b[2]-a[2])*t;S_=np.s_[v0:v0+X.shape[0],u0:u0+X.shape[1]]
            H[S_]=np.maximum(H[S_],np.where(q<r_+1/s.S,np.sqrt(np.clip(r_*r_-q*q,0,None))*sq,-9));m[S_]=np.maximum(m[S_],np.clip((r_-q)*s.S+.5,0,1))
        s.put(m,x0,y0,z+np.maximum(H,0),c,**k)
    def text(s,t,x,y,hh,z,c,font='sans',w=None,**k):
        f=FN(font,int(hh*s.S*1.34));b=f.getbbox(t);im=Image.new('L',(b[2]-b[0]+8,b[3]-b[1]+8));ImageDraw.Draw(im).text((4-b[0],4-b[1]),t,font=f,fill=255);q=im.height/im.width;W=min(w or 99,im.width*hh/(im.height-8))
        im=im.resize((max(2,int(W*s.S)),max(2,int(hh*s.S))),Image.LANCZOS);m=np.asarray(im).astype(F32)/255;a,b=s.px(x-W/2,y+hh/2);wear=1.;k.setdefault('ink',0);s.put(m*wear,a,b,z,c,tex=.1,**k)
    def disc(s,x,y,r,z,c,dome=0,**k):
        a,b=s.px(x-r,y+r);n=int(2*r*s.S)+2;Y,X=np.mgrid[:n,:n]+.5;d=np.hypot(X/s.S-r,Y/s.S-r);s.put(np.clip((r-d)*s.S+.5,0,1).astype(F32),a,b,(z+np.sqrt(np.clip(1-(d/r)**2,0,1))*r*dome).astype(F32),c,**k)
    def brick(s,x0,y0,x1,y1,z,c,bw=.33,bh=.11,seed=0,mort=(78,72,66),var=.2):
        a,b=s.px(x0,y1);d,e=s.px(x1,y0);Y,X=np.mgrid[b:e,a:d].astype(F32);yy=(s.hm-Y/s.S)/bh;j=np.floor(yy);xx=X/s.S/bw+(j%2)*.5;i=np.floor(xx);fx,fy=xx-i,yy-j;q=np.minimum(np.minimum(fx,1-fx)*bw,np.minimum(fy,1-fy)*bh)*s.S;r=np.random.default_rng(seed+5).random((97,89)).astype(F32);R=r[(i.astype(int))%97,(j.astype(int))%89];n=s.N['mid'][b:e,np.arange(a,d)%s.w];k=np.clip((q-.45+n*.22)/.9,0,1)
        sh=np.clip((s.N['blot'][b:e,np.arange(a,d)%s.w]+.6*s.N['mid'][b:e,np.arange(a,d)%s.w]-.35)*3,0,1);cc=lin(c)*np.where((R>.88)&(sh>.5),.72,np.where((R<.1)&(sh>.5),1.3,1.))[...,None];k=np.clip((q-.15)/.9,0,1);cc=cc*(1-.62*(1-k)*(.12+.88*sh))[...,None];s.put(np.ones(q.shape,F32),a,b,z,cc.astype(F32),ink=0)
    # ---------- pieces
    def window(s,x,y0,y1,w,st,fr=(96,92,84),stone=(120,114,104),z=0):
        r=s.R;s.box(x-w/2-.12,y1,x+w/2+.12,y1+.2,z+.05,stone);s.box(x-w/2,y0,x+w/2,y1,z-.24,(14,17,22),gl=1)
        a,b=s.px(x-w/2,y1);d,e=s.px(x+w/2,y0);hh,ww=e-b,d-a;Y,X=np.mgrid[:hh,:ww].astype(F32);Y/=hh;X/=ww
        if st in('lit','dim'):
            k=1. if st=='lit' else .32;g=np.exp(-((X-.5)**2*3+(Y-.2)**2*2.2))*k;cu=.55+.45*np.clip((np.abs(X-.5)-.16)*-9+.5,0,1);fo=.85+.15*np.sin(X*46);em=lin((255,176,74))*(g*np.where(np.abs(X-.5)>.2,cu*fo*.6,1))[...,None]*1.15
            if st=='lit' and r.random()<.4:
                f=(np.hypot((X-.5)*ww/hh*2.4,(Y-.55)*2.4)<.24)|((Y>.68)&(np.abs(X-.5)<.2-.3*(.8-Y).clip(0)));em=em*(1-.93*gf(f.astype(F32),1.2))[...,None]
            s.put(np.ones((hh,ww),F32),a,b,z-.24,(40,26,14),e=em.astype(F32),gl=.6)
        else:
            re=np.clip(1-np.abs(X+Y*.8-.75)*3.4,0,1)*.5+np.clip(1-np.abs(X+Y*.8-1.25)*7,0,1)*.4+(1-Y)*.25;s.put(np.ones((hh,ww),F32),a,b,z-.24,(lin((14,18,24))+lin((96,120,146))*(re*.42)[...,None]).astype(F32),gl=1,tex=.05)
        if st=='broken':
            cx,cy=x+r.uniform(-.2,.2)*w,(y0+y1)/2+r.uniform(-.2,.2);n=11;p=[(np.clip(cx+np.cos(t)*q,x-w/2+.05,x+w/2-.05),np.clip(cy+np.sin(t)*q*1.2,y0+.05,y1-.05)) for t,q in zip(np.linspace(0,6.28,n,endpoint=False),r.uniform(.14,.5,n)*w)];s.poly(p,z-.4,(5,5,7),tex=0)
        t=.055
        for q in((x-w/2,y0,x-w/2+t,y1),(x+w/2-t,y0,x+w/2,y1),(x-w/2,y1-t,x+w/2,y1),(x-w/2,y0,x+w/2,y0+t*1.3),(x-w/2,(y0+y1)/2-t*.6,x+w/2,(y0+y1)/2+t*.6),(x-t*.35,y0,x+t*.35,y1)):s.box(*q,z-.17,fr,tex=.2)
        s.box(x-w/2-.14,y0-.12,x+w/2+.14,y0,z+.13,stone)
        if st=='board':
            for i in range(4):
                y=y0+.18+i*(y1-y0-.3)/3.4;t=r.uniform(-.05,.05);s.poly([(x-w/2-.08,y-t),(x+w/2+.08,y+t),(x+w/2+.08,y+t+.2),(x-w/2-.08,y-t+.2)],z+.05+.01*(i%2),(104,78,54),rnd=.03,flat=.5,tex=.25)
                for q in(-1,1):s.disc(x+q*(w/2+.02),y+.1+q*t,.018,z+.09,(30,28,28))
    def shut(s,x0,y0,x1,y1,z,c):
        a,b=s.px(x0,y1);d,e=s.px(x1,y0);y=(np.arange(e-b)/s.S/.1)%1;p=np.sqrt(np.clip(1-(y*2-1)**2,0,1))*.035;s.put(np.ones((e-b,d-a),F32),a,b,(z+np.repeat(p[:,None],d-a,1)*0).astype(F32),(lin(c)*np.repeat(np.where(y<.22,.3,np.where(y<.45,1.25,1.))[:,None],d-a,1)[...,None]).astype(F32),gl=.25)
    def rust(s,x0,y0,x1,y1,k=1):
        a,b=s.px(x0,y1);d,e=s.px(x1,y0);a_=np.s_[max(0,b):e,max(0,a):min(s.w,d)];n=np.clip(s.N['blot'][a_]*.6+s.N['streak'][a_]*.6-.5,0,1)*k;s.C[a_]=s.C[a_]*(1-n[...,None])+lin((96,50,26))*n[...,None];s.G[a_]*=1-n
    def paper(s,x,y,w,h,z,t=0):
        c=[(168,158,132),(150,140,118),(140,120,96),(132,52,44)][s.R.integers(4)];s.poly([(x-w/2-t,y-h/2),(x+w/2-t,y-h/2+t),(x+w/2+t,y+h/2),(x-w/2+t,y+h/2-t)],z,c,tex=.2)
        for i in range(int(h/.1)-1):s.box(x-w*.34,y+h/2-.1-i*.1,x+w*s.R.uniform(.1,.36),y+h/2-.075-i*.1,z+.001,(60,50,44))
    # ---------- the light
    def light_ink(s,name,pl,accent=None,kd=(.5,-.62,.55),q=82):
        """solid blacks where the light does not reach, hatching where it gives out, a brush line that is never one width"""
        accent=accent or ((1.,.62,.2),(.56,.86,.34),(1.,.62,.2),(.40,.88,.46),(.95,.20,.12),(1.,.60,.20),(.95,.18,.11))[pl];TINT=((.62,.86,.92),(.66,.88,.82),(1.0,.90,.72),(.60,.92,.84),(.80,.84,.90),(.96,.82,.64),(.84,.92,.90))[pl];EXP=(1.42,1.5,1.12,1.7,1.35,1.75,.95)[pl]
        S=s.S;N=s.N;A=s.A;h,w=s.h,s.w;kd=np.array(kd);kd/=np.linalg.norm(kd);n=lambda i,a,b=None:noise(s.seed*100+i,h,w,a*S,(b or a)*S);sat=lambda v,W:np.clip(v/W+.5,0,1)
        wx,wy=n(51,.16),n(52,.16);X,Y=np.meshgrid(np.arange(w,dtype=F32),np.arange(h,dtype=F32));amp=.011*S;mx,my=X+wx*amp,Y+wy*amp;re=lambda a:cv2.remap(a.astype(F32),mx,my,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE)
        Z=re(s.Z)*S;O=re(s.O).astype(int);A=re(A);I=re(s.I);C=np.dstack([re(s.C[...,i]) for i in range(3)]);E=np.dstack([re(s.E[...,i]) for i in range(3)])
        gy,gx=np.gradient(gf(Z,S*.03));inv=1/np.sqrt(gx*gx+gy*gy+1);l=-gx*inv*kd[0]-gy*inv*kd[1]+inv*kd[2]
        ao,sd=shade(gf(Z,.5),A,float(S)*.12,*kd,10,6,float(S)*.7);d=np.minimum(l,gf(sd,S*.012)*1.1);wide=n(53,.45)
        big=n(54,1.6,1.1);yy=s.hm-Y/S;top=s.hm if s.wm==72 and pl in(0,5,6) else 99;fall=np.clip(1-(top-yy)/1.5,0,1)+np.clip(1-yy/(.9 if s.wm==72 else 2.2),0,1)*.75
        cov=np.clip((.42-d)/.3,0,1);oc=gf(ao,S*.03);cov=np.maximum(cov,np.clip((.66-oc)/.28,0,1));cov=np.maximum(cov,np.clip(big*.22+fall*1.0-.12,0,.95)*(fall>0));cov=np.maximum(cov,np.clip(big*.4-.55,0,.45));blk=np.maximum(sat(.14-d,.04),sat(.38-oc+wide*.02,.05));blk=np.maximum(blk,sat(big*.12+fall-.86,.05))
        per=.085*S;dry=n(55,.02,.09)*.14;wv=n(56,.7)*.35
        def hat(c,a):t=np.abs(((X*np.cos(a)+Y*np.sin(a))/per+wv)%1-.5)*2;return sat(c*.9+dry-t,.24)
        ink=np.maximum(hat(cov,-.95),hat((cov-.6)*2,.5))*(cov>.06);ink=np.maximum(ink,blk)
        lum=(C@np.array((.3,.59,.11),F32))[...,None];C=np.clip(lum+(C-lum)*.62,0,None);sh=sat(.5-d,.04)[...,None];moon=np.array(TINT,F32);o=C*(moon*(1-sh)*1.05+(np.array((.24,.36,.42),F32)*.55+moon*.45*.42)*sh)
        # what the weather has done: stains that run, spatter, scratches, plaster gone
        st=sat(N['streak']*.6+N['streak2']*.7-1.05,.1);o=o*(1-.42*st)[...,None];sp=sat(n(57,.022)+N['blot']*.6-2.2,.15);o=o*(1-.62*sp)[...,None];ru=sat(N['streak']*.7+n(58,.8,.6)*.7-1.5,.1)[...,None];o=o*(1-ru*.6)+lin((88,54,36))*ru*.42;sc=sat(n(59,.012,.35)+N['big']*.4-2.1,.2);o=o+(sc*.035)[...,None]
        e=E.max(-1);em=np.clip(E/(e[...,None]+1e-5),0,1);lit=sat(e-.06,.03)[...,None];hot=sat(e-.34,.05)[...,None];ac=np.array(accent,F32);o=o*(1-lit)+ac*(.30+.52*hot)*(.55+.45*(E@np.array((.3,.59,.11),F32)>.02)[...,None])*lit;ink=ink*(1-lit[...,0]*.85)
        if e.max()>0:b=gf(cv2.copyMakeBorder(np.ascontiguousarray(e*1.),0,0,150,150,cv2.BORDER_WRAP),.55*S)[:,150:-150];p1=sat(b-.035,.012);p2=sat(b-.11,.02);o=o+(C*ac*(1.1*p1+1.7*p2)[...,None])*(1-lit);ink=ink*(1-.45*p2)
        ed=np.zeros(A.shape,bool);lc=np.clip(s.C,0,None)**.45;lc=np.dstack([re(lc[...,i]) for i in range(3)]);m=A>.5;zz=Z/S
        for ax in(0,1):
            nn=np.roll(O,-1,ax);ma=np.roll(m,-1,ax);ed|=(nn!=O)&(m|ma)&(np.maximum(I,np.roll(I,-1,ax))>0)&((np.abs(np.roll(zz,-1,ax)-zz)>.028)|(np.abs(np.roll(lc,-1,ax)-lc).sum(-1)>.2)|(m!=ma))
        deepedge=np.zeros(A.shape,bool)
        for ax in(0,1):deepedge|=(np.abs(np.roll(zz,-1,ax)-zz)>.12)&m
        u=np.clip(.85+wide*.4,.2,1.8);ln=sat(.0115*S*u-edt(~ed)+.4,1.1);l2=sat(.026*S*u-edt(~deepedge)+.2,1.1) if deepedge.any() else 0;ink=np.maximum(np.maximum(ink,ln),l2)
        A=np.maximum(gf(A,.6),ln*(gf(A,1)>.05));o=np.clip(o*EXP,0,1);im=255*o**(1/2.2);k=(ink*.97)[...,None];im=im*(1-k)+np.array((12,12,14),F32)*k;im=im*(1+n(60,.018)*.03)[...,None]
        W_,H_=(4320,540) if s.wm==72 else (2688,624);pm=np.dstack([im*A[...,None],A*255]).astype(F32);pm=cv2.resize(pm,(W_,H_),interpolation=cv2.INTER_AREA);a=pm[...,3:]/255;im=np.where(a>.004,pm[...,:3]/np.maximum(a,.004),12.)
        os.makedirs('../../img/ink',exist_ok=True);Image.fromarray(np.dstack([np.clip(im,0,255),pm[...,3]]).astype('u1')).save('../../img/ink/'+name+'.webp',quality=q,method=5,alpha_quality=92);print(name,os.path.getsize('../../img/ink/'+name+'.webp')//1024,'KB',flush=True)
    def light(s,name,pl,key=(.62,.72,.92),kd=(-.52,-.62,.6),amb=.5,ex=1.,wet=0,cav=1.,q=76):
        if os.environ.get('INKED'):return s.light_ink(name,pl)
        S=s.S;N=s.N;A=s.A;Z=s.Z*S;kd=np.array(kd,float);kd/=np.linalg.norm(kd)
        gy,gx=np.gradient(gf(Z,S*.03));inv=1/np.sqrt(gx*gx+gy*gy+1);nx,ny,nz=-gx*inv,-gy*inv,inv
        ao,sd=shade(gf(Z,.5),A,float(S)*.11,*kd,10,6,float(S)*.62);l=nx*kd[0]+ny*kd[1]+nz*kd[2];f=lin(FOG[pl])*9;C=s.C
        lit=step(np.minimum(l,gf(sd,1)*1.1),.46,.05);hi=step(l,.86,.04)*lit;deep=step(gf(ao,1.2),.42,.08);y=np.arange(s.h,dtype=F32)[:,None]/s.h
        st=step(N['streak']*.6+N['streak2']*.6-.2*s.G,.95,.12);C=C*(1-.3*st)[...,None];C=C*(1-.22*step(N['big']+(y-.75)*3,.9,.05))[...,None]
        key=np.array(key,F32);t=(f*.5+.10)*amb*1.5*(.5+.5*deep[...,None]);o=C*(t*(1-lit[...,None])+(key*1.75+f*.25)*lit[...,None]+hi[...,None]*key*.7)
        g_=step(nx*-.25+ny*-.3+nz*.92,.992,.006)*(s.G>.5)*lit;o+=g_[...,None]*key*.10
        e=s.E;b=0
        if e.max()>0:
            for r,k in((.05,.5),(.22,.42),(.8,.34)):b=b+gf(cv2.copyMakeBorder(np.ascontiguousarray(e),0,0,120,120,cv2.BORDER_WRAP),r*S)[:,120:-120]*k
            o=o+e*np.array((1.15,.95,.72),F32)*1.1+b*.12;bl=b.max(-1);o=o+C*b/(bl[...,None]+1e-5)*(.5*step(bl,.05,.012)+.8*step(bl,.16,.03))[...,None]
        o=np.clip(o*ex*1.12,0,1);im=255*np.clip(o,0,1)**(1/2.2);g=im@np.array((.3,.59,.11),F32);w=np.clip(e.max(-1)*3,0,1)[...,None];sa=.88+.12*w;im=(g[...,None]+(im-g[...,None])*sa)*(.86+.1*w)
        ed=np.zeros(A.shape,bool);lc=np.clip(s.C,0,None)**.45
        for ax in(0,1):
            n=np.roll(s.O,-1,ax);d=(n!=s.O)&((np.roll(A,-1,ax)>.5)|(A>.5))&(np.maximum(s.I,np.roll(s.I,-1,ax))>0);ed|=d&((np.abs(np.roll(s.Z,-1,ax)-s.Z)>.028)|(np.abs(np.roll(lc,-1,ax)-lc).sum(-1)>.2)|((A>.5)!=(np.roll(A,-1,ax)>.5)))
        lw=1.25 if s.wm==72 else 1.1;k=np.clip(lw-edt(~ed)+.7,0,1).astype(F32)[...,None]*.93;im=im*(1-k)+np.array(INK,F32)*k;A=np.maximum(A,k[...,0]*(gf(A,1)>.05))
        al=A.copy()
        if e.max()>0 and A.min()<.5:gl=np.clip(b.max(-1)*2.2,0,.8);gc=255*np.clip(b/(b.max(-1,keepdims=True)+1e-6),0,1)**(1/2.2);im=np.where((A<.5)[...,None],gc,im);al=np.maximum(A,gl)
        W,H=(4320,540) if s.wm==72 else (2688,624);pm=np.dstack([im*al[...,None],al*255]).astype(F32);pm=cv2.resize(pm,(W,H),interpolation=cv2.INTER_AREA);a=pm[...,3:]/255;im=np.where(a>.004,pm[...,:3]/np.maximum(a,.004),im.mean((0,1)));im=im+(im-gf(im,.9))*.2
        Image.fromarray(np.dstack([np.clip(im,0,255),pm[...,3]]).astype('u1')).save(OUT+name+'.webp',quality=q,method=5,alpha_quality=92);print(name,os.path.getsize(OUT+name+'.webp')//1024,'KB',flush=True)
BR=[(112,62,46),(94,88,84),(124,72,50),(88,60,56),(104,86,66),(82,80,86),(120,58,44),(98,74,60)]
def shop(s,x,w,name,lit,col,tc):
    r=s.R;s.box(x+.25,0,x+w-.25,3.4,.1,col,tex=.1);s.box(x+.15,2.72,x+w-.15,3.36,.26,col,bevel=.03);s.box(x+.05,3.36,x+w-.05,3.52,.42,col,bevel=.05);s.box(x+.15,2.64,x+w-.15,2.72,.3,(60,54,48))
    s.text(name,x+w/2,3.04,.44,.275,tc,w=w-1.6)
    for q in(.25,5.95,w-.7):s.box(x+q,0,x+q+.42,2.64,.2,col,bevel=.03);s.box(x+q+.08,.5,x+q+.34,2.4,.17,tuple(v*.8 for v in col))
    a,b=x+.75,x+5.85;s.box(a,0,b,.62,.16,col,bevel=.03)
    for i in range(4):q=(b-a)/4;s.box(a+i*q+.12,.12,a+(i+1)*q-.12,.5,.12,tuple(v*.75 for v in col))
    s.box(a,.62,b,.72,.27,tuple(v*1.2 for v in col))
    if lit:
        A,B=s.px(a,2.6);D,E=s.px(b,.72);hh,ww=E-B,D-A;Y,X=np.mgrid[:hh,:ww].astype(F32);Y/=hh;X/=ww;g=.42+.75*np.exp(-((X-.27)**2*22+(Y-.12)**2*4))+.75*np.exp(-((X-.75)**2*22+(Y-.12)**2*4));em=lin((255,172,72))*g[...,None]*.8;s.put(np.ones((hh,ww),F32),A,B,-.5,(60,40,24),e=em.astype(F32),gl=.4)
        for sy in(.95,1.52):
            s.box(a,sy-.06,b,sy,-.3,(34,22,14));q=a+.12
            while q<b-.2:
                bw=r.uniform(.12,.26);bh=r.uniform(.18,.42);k=r.integers(4);c=[(60,28,18),(38,30,24),(90,48,30),(52,40,46)][k] if name!="CANDY STO'" else [(196,80,120),(150,40,60),(110,150,120),(190,150,90)][k]
                if k%2:s.box(q,sy,q+bw,sy+bh*.8,-.28,c,e=tuple(v*.45 for v in c));s.box(q+bw*.3,sy+bh*.8,q+bw*.7,sy+bh,-.28,c)
                else:s.box(q,sy,q+bw,sy+bh*.7,-.27,c,e=tuple(v*.4 for v in c))
                q+=bw+r.uniform(.02,.12)
        for k in(.27,.75):s.tube([(a+(b-a)*k,2.6,.012),(a+(b-a)*k,2.44,.012)],-.3,(20,18,16));s.disc(a+(b-a)*k,2.38,.08,-.3,(255,230,180),dome=1,e=(255,226,160))
        for i in range(4):q=a+(b-a)*i/3;s.box(q-.035,.72,q+.035,2.64,.12,col)
        s.box(a,2.16,b,2.22,.12,col)
    else:
        s.shut(a,.72,b,2.6,.06,(92,92,90));s.rust(a,.72,b,2.6,.9);s.box(a,.7,b,.8,.12,(70,68,66))
        if r.random()<.7:s.paper(r.uniform(a+1,b-1),1.7,.5,.66,.11,.02)
    d=x+6.5;s.box(d,0,d+1.55,2.62,-.12,(24,22,22));s.box(d+.16,.06,d+1.39,2.12,-.02,tuple(v*.72 for v in col),bevel=.03);s.box(d+.3,.2,d+.72,.9,-.05,tuple(v*.6 for v in col),bevel=.03);s.box(d+.84,.2,d+1.26,.9,-.05,tuple(v*.6 for v in col),bevel=.03)
    s.box(d+.3,1.08,d+1.26,1.96,-.07,(24,30,38),gl=1,**(dict(e=(200,118,44)) if lit else {}));s.box(d+.74,1.08,d+.81,1.96,-.03,tuple(v*.72 for v in col));s.box(d+.16,2.2,d+1.39,2.56,-.08,(20,24,30),gl=1,**(dict(e=(226,140,56)) if lit else {}));s.disc(d+1.24,1.0,.045,.04,(190,140,60),dome=1,gl=1);s.box(d,0,d+1.55,.1,.3,(96,92,88))
    if lit:s.text('OPEN',d+.78,1.52,.17,-.05,(40,20,16),w=.7)
    for y in(1.95,1.4,.95):
        if r.random()<.8:s.paper(x+6.16,y,.3,.4,.24,r.uniform(-.02,.03))
def bill(s,x,w,k):
    s.box(x+.5,.35,x+w-.5,3.42,.1,(70,60,52),bevel=.04);a,b,c,d=x+.64,.48,x+w-.64,3.3;A,B=s.px(a,d);D,E=s.px(c,b);hh,ww=E-B,D-A;Y,X=np.mgrid[:hh,:ww].astype(F32);t=np.arctan2(Y-hh*.42,X-ww/2);q=np.clip(np.sin(t*11)*6+.5,0,1);C=(lin((104,46,36))*(1-q[...,None])+lin((74,32,28))*q[...,None] if os.environ.get('INKED') else lin((150,22,18))*(1-q[...,None])+lin((112,14,14))*q[...,None]);C=C*(1-.4*np.clip(s.N['blot'][B:E,A:D],0,1))[...,None];s.put(np.ones((hh,ww),F32),A,B,.13,C.astype(F32),tex=.12)
    m=x+w/2;cr=(214,200,168)
    if k:
        n=30;s.poly([(m+1.45*np.cos(t),2.15+.62*np.sin(t)*abs(np.sin(t))**.35) for t in np.linspace(0,6.283,n)],.132,cr);s.disc(m,2.15,.5,.133,(24,16,16));s.disc(m,2.15,.36,.134,(150,22,18));s.disc(m,2.15,.17,.135,(18,12,12));s.disc(m-.14,2.3,.06,.136,cr);s.text('WE SEE YOU',m,.95,.52,.133,cr,w=w-2.2)
    else:
        s.disc(m,2.35,.62,.132,cr);s.box(m-.36,1.62,m+.36,2.1,.132,cr)
        for q in(-.24,.24):s.disc(m+q,2.36,.17,.134,(24,14,14))
        s.poly([(m-.07,2.0),(m+.07,2.0),(m,2.18)],.134,(24,14,14));[s.box(m-.3+i*.12,1.6,m-.27+i*.12,1.86,.134,(24,14,14)) for i in range(6)];s.text('KEEP QUIET',m,.88,.5,.133,cr,w=w-2.2)
    for q in(.9,w-.9):s.tube([(x+q,3.42,.03),(x+q,3.75,.03),(x+q,3.8,.03)],.4,(30,30,32));s.disc(x+q,3.6,.11,.4,(255,220,150),dome=.6,e=(240,170,80))
    for i in range(5):y=s.R.uniform(.6,3);s.poly([(c,y),(c-s.R.uniform(.1,.4),y+.1),(c,y+.35)],.16,(120,108,90),tex=.2)
def left0():
    s=Yard(72,9,90,1)
    if os.environ.get('INKED'):BR[:]=[(96,72,60),(78,88,88),(104,74,58),(70,76,74),(92,88,70),(66,80,82),(98,68,56),(84,82,74)]
    names=[('NO BREAD',0,(70,64,46),(206,176,96)),('LAUNDRY',0,(48,72,72),(176,200,190)),('CANTEEN',1,(78,64,34),(230,190,104)),None,("CANDY STO'",1,(86,44,66),(240,170,190)),('PAWN',1,(44,58,44),(222,180,92)),None,('TOBACCO',1,(74,40,30),(232,196,130))];sts='dark broken' .split() if 0 else 'dark broken dark broken board dark dim board dark dark dim lit dark board broken'.split();nb=0
    for i in range(8):
        x=i*9;s.brick(x,0,x+9,9,0,BR[i],seed=i);c=(116,110,100)
        for q in(0,8.6):s.brick(x+q,0,x+q+.4,8.5,.13,tuple(v*.92 for v in BR[i]),seed=i+20)
        s.box(x,0,x+9,.3,.18,(84,82,78),bevel=.03);s.box(x,3.5,x+9,3.72,.16,c,bevel=.03);s.box(x,8.42,x+9,8.6,.2,c);s.box(x,8.6,x+9,8.84,.42,c,bevel=.05);[s.box(x+.1+j*.36,8.42,x+.26+j*.36,8.6,.36,c) for j in range(25)];s.box(x,8.84,x+9,9,.36,tuple(v*.8 for v in c))
        for y0,y1 in((4.1,5.7),(6.45,8.0)):
            for j in range(4):s.window(x+1.45+j*2.03,y0,y1,1.04,sts[(s.R.integers(len(sts)))],fr=[(110,104,94),(70,78,74),(96,70,54)][i%3],stone=c)
        if names[i] and os.environ.get('INKED'):n,l,co,tc=names[i];l=int(i==7);co=[(64,72,58),(50,74,76),(84,66,46),0,(78,58,54),(54,66,54),0,(82,52,40)][i];tc=(186,176,146);shop(s,x,9,n,l,co,tc)
        elif names[i]:n,l,co,tc=names[i];shop(s,x,9,n,l,co,tc)
        else:bill(s,x,9,nb==0);nb+=1
        s.tube([(x+8.96,8.7,.07),(x+8.96,.1,.07)],.2,(54,58,60),gl=.3);[s.box(x+8.84,y,x+9.08,y+.07,.3,(48,50,52)) for y in(1.6,3.9,6.2)]
        for j in range(3):q=x+s.R.uniform(.6,8.4);s.tube([(q,9,.01),(q+s.R.uniform(-1.4,1.4),8.9,.012)],.4,(18,18,20))
    s.light('left0',0,ex=1.05,wet=1)
def towers(pl,seed):
    s=Yard(112,26,48,seed);r=s.R;x=0;col=[(92,92,94),(84,80,76),(98,94,88)] if pl==0 else [(104,86,80),(88,78,76),(110,96,88)]
    while x<108:
        w=min([15,21,18,24,12][r.integers(5)],112-x);n=int(r.integers(5,8));H=1.6+n*2.6+.9
        if w<7:break
        c=col[r.integers(3)];g=r.choice((.6,1.2,2.2));w-=g;s.box(x,0,x+w,H,0,c,tex=.16);N_=int(w/2.7);dx=w/N_
        for i in range(N_+1):s.box(x+i*dx-.05,0,x+i*dx+.05,H,-.05,tuple(v*.7 for v in c))
        for j in range(n):
            y=1.9+j*2.6;s.box(x,y+2.2,x+w,y+2.3,-.05,tuple(v*.66 for v in c))
            for i in range(N_):
                q=x+(i+.5)*dx;st='lit' if r.random()<.07 else 'dim' if r.random()<.06 else 'broken' if r.random()<.1 else 'dark';s.window(q,y+.35,y+1.8,1.35,st,fr=(80,80,80),stone=tuple(min(255,v*1.1) for v in c))
                if r.random()<.1:s.box(q-.9,y-.1,q+.9,y+.55,.5,tuple(v*.9 for v in c));s.box(q-.9,y+.5,q+.9,y+.6,.56,(60,62,64))
        s.box(x,0,x+w,1.5,.12,tuple(v*.55 for v in c));[s.box(x+2+k*6,0,x+3.3+k*6,1.45,.0,(26,24,24)) for k in range(int(w/6))];s.box(x-.05,H-.5,x+w+.05,H,.25,tuple(v*1.12 for v in c),bevel=.1)
        for _ in range(2):q=x+r.uniform(1,w-2.6);s.box(q,H,q+1.5,H+.9,-.2,tuple(v*.7 for v in c))
        if r.random()<.55 or pl==6:
            q=x+r.uniform(2,w-3);t=min(25.6,H+r.uniform(3,7));s.poly([(q-.8,H),(q+.8,H),(q+.6,t),(q-.6,t)],-.1,(110,70,56),rnd=.8);s.box(q-.7,t-1.1,q+.7,t-.5,.5,(150,34,26));s.disc(q,t+.02,.16,.6,(255,60,40),e=(255,40,24))
        if r.random()<.5:q=x+r.uniform(1,w-1);s.tube([(q,H,.05),(q,min(25.8,H+3),.03)],0,(40,40,42));[s.tube([(q-.7,H+1.4+k*.5,.025),(q+.7,H+1.4+k*.5,.025)],0,(40,40,42)) for k in range(3)]
        x+=w+g
    s.light('right%d'%pl,pl,ex=.9,q=74)
def ground(s,c,h,seed,amp=.18,tuft=None,z=.25):
    n=fbm(seed,1,s.w,s.S*1.2,1,4)[0]*amp+h;Y=s.hm-(np.arange(s.h)[:,None]+.5)/s.S;d=n[None]-Y;m=np.clip(d*s.S+.5,0,1);b=int(s.h-(h+amp*4)*s.S);b=max(0,b);Z=(z+np.sqrt(np.clip(d/h,0,1))*.7+.05*fbm(seed+9,s.h,s.w,s.S*.25,.5,4)*(d>0)).astype(F32);s.put(m[b:].astype(F32),0,b,Z[b:],c,tex=.25)
    if tuft:
        for _ in range(int(s.wm*tuft[1])):x=s.R.uniform(0,s.wm);y=n[int(x*s.S)%s.w]-.08;[s.tube([(x+q*.05,y,.016),(x+q*.09,y+.2,.012),(x+q*.2,y+s.R.uniform(.3,.5),.003)],.6,tuft[0],tex=.3) for q in(-1.5,-.6,.2,1)]
def tree(s,x,y,h,a=1.57,r=.24,z=-.2,c=(58,54,50),d=0):
    R=s.R;p=[(x,y,r)];n=5
    for i in range(n):a+=R.uniform(-.2,.2);x+=np.cos(a)*h/n;y+=np.sin(a)*h/n;p.append((x,y,r*(1-.42*(i+1)/n)))
    s.tube(p,z,c,tex=.3)
    if d<5:
        for q in((-1,1) if R.random()<.75 else(-1,0,1)):tree(s,x,y,h*R.uniform(.6,.78),a+q*R.uniform(.32,.75),r*.56,z+R.uniform(-.04,.04),c,d+1)
def stone(s,x,w,h,z,k,c=(110,116,108)):
    y0=.2
    if k==0:s.poly([(x-w/2,y0),(x+w/2,y0),(x+w/2,h-w/2)]+[(x+w/2*np.cos(t),h-w/2+w/2*np.sin(t)) for t in np.linspace(0,3.14,16)]+[(x-w/2,h-w/2)],z,c,rnd=.07,tex=.25);s.text('R.I.P.' if s.R.random()<.6 else 'LAST ONE',x,h*.66,.13,z+.05,(50,54,50),'serif',w=w*.7);[s.box(x-w*.3,h*.52-i*.1,x+w*.3,h*.54-i*.1,z+.05,(60,64,60)) for i in range(3)]
    elif k==1:s.box(x-.1,y0,x+.1,h,z,c,bevel=.04,tex=.25);s.box(x-w*.6,h*.66,x+w*.6,h*.66+.2,z+.01,c,bevel=.04,tex=.25);s.box(x-.3,y0,x+.3,y0+.35,z+.1,c,bevel=.05)
    else:s.box(x-w*.5,y0,x+w*.5,h*.7,z,c,bevel=.05,tex=.25);s.poly([(x-w*.62,h*.7),(x+w*.62,h*.7),(x,h)],z+.06,c,rnd=.05,tex=.25);s.box(x-w*.3,y0,x+w*.3,h*.6,z-.15,(20,20,20))
def gallows(s,x,h,z):
    w=(74,56,42);s.box(x,0,x+.22,h,z,w,grain='v');s.box(x-.2,h-.05,x+2.2,h+.17,z+.02,w,grain='h');s.poly([(x+.2,h-.9),(x+.35,h-.95),(x+1,h-.05),(x+.8,h-.05)],z,w);s.tube([(x+1.8,h,.02),(x+1.8,h-1,.02)],z+.1,(150,128,92));t=np.linspace(0,6.28,14);s.tube([(x+1.8+.15*np.sin(q),h-1.2+.21*np.cos(q),.022) for q in t],z+.1,(150,128,92));s.tube([(x+1.8,h-.98,.045),(x+1.8,h-.82,.045)],z+.1,(150,128,92))
def yard(pl,side):
    s=Yard(72,9,90,11) if side==0 else Yard(112,26,48,12);r=s.R
    if side:ground(s,(64,70,56),1.6,5,.5)
    for i in range(6 if side==0 else 13):tree(s,s.wm*(i+.5+r.uniform(-.3,.3))/(6 if side==0 else 13),.2 if side==0 else 1.2,r.uniform(1.7,2.3) if side==0 else r.uniform(2.2,3.6),1.57+r.uniform(-.15,.15),r.uniform(.2,.3)*(1 if side==0 else 1.3),-.5)
    for i in range(3 if side==0 else 5):gallows(s,s.wm*(i+.2)/(3 if side==0 else 5)+r.uniform(0,3),4.6 if side==0 else 6.4,-.2)
    n=30 if side==0 else 44
    for i in range(n):k=r.choice([0,0,0,1,1,2]);x=s.wm*(i+.5)/n+r.uniform(-.4,.4);u=1 if side==0 else 1.6;stone(s,x,r.uniform(.8,1.1)*u*(1.6 if k==2 else 1),r.uniform(1.5,2.4)*u*(1.35 if k==2 else 1)+(0 if side==0 else .8),r.uniform(.12,.22),k,[(112,118,110),(94,104,98),(126,122,108)][r.integers(3)])
    if side==0:
        s.box(0,0,72,.42,.32,(92,94,88),bevel=.05,tex=.22);[s.box(x-.01,0,x+.01,.42,.3,(40,40,38)) for x in np.arange(0,72,1.2)]
        for y in(.62,1.5):s.box(0,y,72,y+.06,.36,(34,36,38),gl=.3)
        for i,x in enumerate(np.arange(.09,72,.2)):
            if r.random()<.04:continue
            t=r.uniform(-.02,.02);s.tube([(x,.4,.018),(x+t,1.78,.018)],.4,(34,36,38),gl=.3);s.poly([(x+t-.045,1.76),(x+t+.045,1.76),(x+t,1.98)],.42,(40,42,44),rnd=.03)
        for x in np.arange(0,72,6):s.box(x-.32,0,x+.32,2.1,.5,(100,102,94),bevel=.05,tex=.2);s.box(x-.42,2.1,x+.42,2.28,.6,(108,110,100),bevel=.05);s.disc(x,2.5,.24,.5,(104,108,100),dome=1)
        ground(s,(58,64,48),.14,7,.05,((72,82,52),5),.7)
    s.light(('left','right')[side]+'1',1,ex=1.15)
def ribs(s,x,h,n,z,c=(196,180,148)):
    for i in range(n):
        u=(i+.5)/n;H=h*(.55+.45*np.sin(u*3.14));X=x+i*h*.2;b=.06*h**.5;s.tube([(X+h*.4*(np.cos(t)-1)+h*.05*np.sin(t*2),H*np.sin(t)**.8,b*(1.2-.42*t)) for t in np.linspace(0,2.05+.1*(i%3),26)],z+(i%2)*.05,c,tex=.16)
    s.tube([(x-.3+i*h*.2,.35+.12*np.sin(i*2),.1*h**.5) for i in range(n+1)],z-.1,c,tex=.2)
def wagon(s,x,z,u=1.):
    w=(98,68,44);s.box(x,1*u,x+3.4*u,1.7*u,z,w,grain='h');[s.box(x+i*.85*u,.95*u,x+i*.85*u+.1,1.78*u,z+.05,(70,48,32)) for i in range(5)]
    for i in range(5):X=x+(.25+i*.72)*u;s.tube([(X+1.0*u*(np.cos(t)*.32),1.7*u+1.4*u*np.sin(t),.035*u) for t in np.linspace(0,3.14,14)],z-.1+i*.02,(150,140,120))
    q=[(x+.05*u,1.75*u),(x+.12*u,2.5*u),(x+.5*u,3.05*u),(x+1.0*u,3.16*u),(x+1.6*u,3.0*u),(x+1.9*u,2.5*u),(x+1.7*u,2.2*u),(x+1.85*u,1.75*u)];s.poly(q,z-.02,(150,138,114),rnd=.3,tex=.25)
    for X in(x+.7*u,x+2.7*u):
        R=.62*u;s.tube([(X+R*np.cos(t),R+.05+R*np.sin(t),.05*u) for t in np.linspace(0,6.3,30)],z+.2,(74,52,36));[s.tube([(X,R+.05,.03*u),(X+R*np.cos(t),R+.05+R*np.sin(t),.025*u)],z+.18,(84,60,42)) for t in np.arange(0,6.2,.785)];s.disc(X,R+.05,.12*u,z+.28,(60,56,52),dome=.6)
def pole(s,x,h,z):
    s.tube([(x,0,.11),(x+.1,h,.08)],z,(84,64,48),tex=.25)
    for y in(h-.4,h-1.1):s.box(x-1,y,x+1.2,y+.12,z+.1,(76,58,44),grain='h');[s.tube([(x-.9+i*.62,y+.12,.05),(x-.9+i*.62,y+.32,.03)],z+.12,(150,176,170),gl=1) for i in range(4)]
def salt(side):
    s=Yard(72,9,90,21) if side==0 else Yard(112,26,48,22);r=s.R;u=1 if side==0 else 1.5
    if side:ground(s,(164,142,116),1.2,31,.45)
    for i in range(6 if side==0 else 9):ribs(s,s.wm*(i+r.uniform(.1,.35))/(6 if side==0 else 9),r.uniform(4.2,7.2)*u,int(r.integers(5,8)),-.4)
    for i in range(3):pole(s,s.wm*(i+.72)/3,7.6*u,-.1)
    for i in range(3 if side==0 else 4):wagon(s,s.wm*(i+.42)/(3 if side==0 else 4)+r.uniform(-1,1),.0,u*1.1)
    for i in range(9):
        x=r.uniform(0,s.wm);q=r.uniform(.4,.9)*u;s.disc(x,q*.7,q,.1,(190,174,146),dome=.8,tex=.2)
        if i%3==0:
            for e in(-.34,.34):s.disc(x+e*q,q*.8,q*.23,.1+q*.66,(24,18,14))
            s.poly([(x-.08*q,q*.38),(x+.08*q,q*.38),(x,q*.6)],.1+q*.8,(30,22,18));[s.box(x-q*.36+j*q*.15,0,x-q*.25+j*q*.15,q*.24,.1+q*.7,(196,182,150)) for j in range(5)]
    ground(s,(176,154,126),.42*u,33,.13*u,((110,92,60),1.2) if side==0 else None,.7);s.light(('left','right')[side]+'2',2,key=(.95,.74,.54),ex=.95)
def shore(side):
    s=Yard(72,9,90,31) if side==0 else Yard(112,26,48,32);r=s.R;u=1 if side==0 else 1.5
    if side:ground(s,(54,70,60),1.3,41,.4)
    for i in range(4 if side==0 else 6):
        x=s.wm*(i+.3)/(4 if side==0 else 6);h=2.7*u;w=7*u;hu=[(x,h*.95),(x+.5*u,h*.4),(x+1.6*u,0),(x+w-1.4*u,0),(x+w-.3*u,h*.6),(x+w,h*1.15),(x+w*.7,h*.8),(x+w*.35,h*.72)]
        s.tube([(x+w*.45,h*.4,.13*u),(x+w*.43,6.6*u,.07*u)],-.5,(66,54,44));s.tube([(x+w*.45-2*u,5.8*u,.06*u),(x+w*.45+1.9*u,6.0*u,.06*u)],-.42,(66,54,44))
        X=x+w*.45-1.8*u;p=[(X,5.75*u),(X+3.5*u,5.92*u)]+[(X+3.5*u-j*.35*u,(3.5+1.3*r.random()*(j%2)+.3*r.random())*u) for j in range(11)];s.poly(p,-.5,(92,98,86),rnd=.5,flat=.6,tex=.3)
        s.poly(hu,-.2,(76,58,44),rnd=1.2*u,flat=.55,tex=.25)
        for j in range(7):y=h*(.1+.12*j);s.tube([(x+(.55+.9*(1-j/7))*u,y,.015*u),(x+w*.5,y*.86,.015*u),(x+w-.5*u,y*1.02,.015*u)],.28,(30,22,18))
        for j in range(3):s.disc(x+w*(.3+.18*j),h*.42,.17*u,.3,(16,14,14));
        for j in range(4):q=x+w*(.62+.07*j);s.tube([(q,h*.2,.07*u),(q+.1,h*(1+.2*(j%2)),.05*u)],.2,(88,70,54))
    for i in range(6 if side==0 else 8):
        x=s.wm*(i+.75)/(6 if side==0 else 8);h=r.uniform(3.6,5.2)*u;w=.75*u;s.poly([(x-w,0),(x+w,0),(x+w*.9,h),(x-w*.84,h*.97)],0,(74,96,86),rnd=.14*u,tex=.25);[s.box(x-w*.5,h*.2+j*.3*u,x+w*r.uniform(.1,.55),h*.2+j*.3*u+.05*u,.1,(40,56,50)) for j in range(4)]
        y=h*.68;s.disc(x,y,.5*u,.18,(60,80,70),dome=.3);s.disc(x,y,.4*u,.22,(190,206,176),dome=.5,gl=1,e=(40,64,46));s.disc(x,y,.22*u,.42,(70,170,96),e=(60,190,96));s.disc(x,y,.1*u,.45,(8,12,10),gl=1)
    for i in range(8 if side==0 else 13):
        x=s.wm*(i+r.uniform(.2,.8))/(8 if side==0 else 13);h=r.uniform(4,8)*u;k=r.choice((-1,1));f=r.uniform(.5,1.1);b=.36*u*(h/6/u)**.5;P=lambda t:(x+k*(np.sin(t*3.4*f)*.55*u*t+t**3*1.5*u),h*(t-.12*t**4),b*(1-t)**.75+.03);s.tube([P(t) for t in np.linspace(0,1,26)],.25,(44,98,84),tex=.2,gl=.7)
        for t in np.linspace(.04,.9,13):X,Y,q=P(t);s.disc(X+k*q*.4,Y,q*.32,.25+q*.8,(150,220,130),dome=.3,e=(70,170,80))
    ground(s,(48,66,56),.36*u,43,.1*u,((56,96,66),4) if side==0 else None,.8);s.light(('left','right')[side]+'3',3,key=(.5,.86,.72),ex=1.15,wet=1)
def tent(s,x,w,h,z,c1,c2,door=1):
    """striped canvas: straight walls, a roof that sags between its ridges, a scalloped edge, and a light on inside"""
    n=int(max(6,w/.55))//2*2;wh=h*.42;a,b=s.px(x-w*.56,h);d,e=s.px(x+w*.56,0);Y,X=np.mgrid[b:e,a:d].astype(F32);yy=s.hm-(Y+.5)/s.S;xx=(X+.5)/s.S-x;t=np.clip((yy-wh)/(h-wh),0,1);hw=np.where(yy>wh,w/2*1.1*(1-t)**1.35+.03,w/2);m=np.clip((hw-np.abs(xx))*s.S+.5,0,1)
    v=np.clip(xx/hw,-1,1);th=np.arcsin(v*.999)/3.14159+.5;i=np.floor(th*n);f=th*n-i;Z=z+np.sqrt(np.clip(1-v*v,0,1))*w*.16+np.where(yy>wh,-1,1)*0-np.sin(f*3.14)*.05*(yy>wh)+np.sin(f*6.28)*.02*(yy<=wh);C=np.where((i%2==0)[...,None],lin(c1),lin(c2));em=C*(np.exp(-((xx/w*2.2)**2+((yy-wh*.6)/h*2.2)**2))*.2)[...,None];s.put(m.astype(F32),a,b,Z.astype(F32),C.astype(F32),e=em.astype(F32),tex=.12)
    for j in range(n):
        q=x+w*.55*np.sin((-.5+(j+.5)/n)*3.14159);g=w*.55*(np.sin((-.5+(j+1)/n)*3.14159)-np.sin((-.5+j/n)*3.14159))/2;s.poly([(q-g,wh+.12)]+[(q+g*np.cos(t),wh-.18-.17*np.sin(t)) for t in np.linspace(3.14,0,9)]+[(q+g,wh+.12)],z+w*.17*np.cos((-.5+(j+.5)/n)*3.0)+.08,c2 if j%2==0 else c1,tex=.1)
    if door:dw=w*.12;s.poly([(x-dw,0),(x+dw,0),(x+dw*.4,wh*.72),(x-dw*.4,wh*.72)],z+w*.12,(80,50,20),e=(220,140,58));[s.poly([(x+q*dw,0),(x+q*dw*1.9,0),(x+q*dw*.5,wh*.78)],z+w*.2,c1,rnd=.08) for q in(-1,1)]
    s.tube([(x,h-.1,.035),(x,h+.8,.025)],z+.1,(60,50,44));s.poly([(x,h+.8),(x+.75,h+.6),(x,h+.38)],z+.1,c1)
def bulbs(s,y,sag,step,z=.7,r=.05):
    n=int(s.wm/step)
    for i in range(n):
        P=[(i*step+step*t,y-sag*4*t*(1-t)) for t in np.linspace(0,1,13)];s.tube([(*p,.012) for p in P],z,(20,18,20))
        for j,p in enumerate(P[:-1]):c=[(255,206,110),(255,120,90),(255,214,130),(150,220,190)][(i+j)%4];s.disc(p[0],p[1]-.08,r,z,c,dome=1,e=c)
        s.tube([(i*step,0,.06),(i*step,y+.1,.05)],z-.1,(70,50,46))
def carnival(side):
    s=Yard(72,9,90,41) if side==0 else Yard(112,26,48,42);r=s.R;R_,W_,Y_,V_=(118,30,28),(160,146,122),(150,112,46),((44,66,68) if os.environ.get('INKED') else (66,48,78))
    if side==0:
        for i,(x,w,h,k) in enumerate(((5,6.2,5.6,0),(12.6,5,4.8,1),(25,7.4,6.6,0),(34.6,5,4.7,2),(42,6.4,5.8,0),(52.6,7.6,6.8,2),(61.6,5.4,5,1),(68.6,5.2,5.2,0))):tent(s,x,w,h,-.6,*[(R_,W_),(V_,Y_),(Y_,R_)][k])
        for x,t,q in((17.2,'FREAKS',0),(20.4,'WIN IT',1),(30,'LAST ONE',2),(47.6,'TEETH',3),(57.6,'WIN IT',1)):
            w=2.5;c=[(92,48,72),(60,72,86),(104,62,40),(72,54,84)][q];s.box(x,0,x+w,2.9,0,c,grain='v');s.box(x+.2,1.05,x+w-.2,2.2,-.4,(60,40,24),e=(236,160,70));[s.disc(x+.45+j*.4,1.33+.32*(j%2),.13,-.25,[(200,60,50),(210,180,150),(90,140,120)][j%3],dome=.8,e=(60,30,16)) for j in range(5)]
            s.box(x-.08,.9,x+w+.08,1.05,.3,(120,84,54),grain='h');[s.box(x+j*w/8,2.2,x+(j+1)*w/8,2.62,.34-.0,(R_,W_)[j%2],bevel=.05) for j in range(8)];s.box(x-.1,2.62,x+w+.1,3.2,.2,(212,176,96),bevel=.05);s.text(t,x+w/2,2.91,.36,.21,(110,20,20),'slab',w=w-.3)
            for j in range(9):s.disc(x+.02+j*w/8,3.26,.05,.25,(255,220,140),dome=1,e=(255,200,110))
        bulbs(s,7.3,1.1,6);ground(s,(72,54,58),.16,51,.05,((86,66,52),3),.8)
    else:
        ground(s,(70,52,60),1.2,52,.35)
        cx,cy,Q=37.,11.6,8.6
        for q in(Q,Q*.93,Q*.35):s.tube([(cx+q*np.cos(t),cy+q*np.sin(t),.09) for t in np.linspace(0,6.29,70)],0,(120,84,96))
        for t in np.linspace(0,6.283,16,endpoint=False):
            s.tube([(cx,cy,.05),(cx+Q*np.cos(t),cy+Q*np.sin(t),.05)],-.05,(104,74,86));X,Y=cx+Q*np.cos(t),cy+Q*np.sin(t);s.poly([(X-.75,Y-.5),(X+.75,Y-.5),(X+.5,Y-1.4),(X-.5,Y-1.4)],.3,[R_,Y_,V_][int(t*3)%3],rnd=.3);s.tube([(X-.75,Y-.5,.04),(X,Y+.3,.04),(X+.75,Y-.5,.04)],.3,(90,70,74));s.disc(X,Y,.16,.4,(255,220,140),dome=1,e=(255,190,100))
            for u in(.4,.6,.8):s.disc(cx+Q*u*np.cos(t),cy+Q*u*np.sin(t),.08,.1,(255,160,110),e=(255,120,80))
        for q in(-1,1):s.tube([(cx,cy,.22),(cx+q*4.4,.4,.26)],.3,(110,76,84))
        s.disc(cx,cy,.7,.5,(150,50,50),dome=.4)
        x=3
        while x<110:
            w=r.uniform(4,7.5);h=w*r.uniform(.85,1.1);k=r.integers(3);tent(s,x,w,h,.4,*[(R_,W_),(V_,Y_),(Y_,R_)][k]);x+=w*r.uniform(1.05,1.7)
        bulbs(s,8.4,1.6,11.2,1.,.09)
    s.light(('left','right')[side]+'4',4,key=(.66,.56,.86),ex=.8,cav=1.25)
def mine(side):
    s=Yard(72,9,90,51) if side==0 else Yard(112,26,48,52);r=s.R;h,w=s.h,s.w;S=s.S;a=fbm(61+side,h,w,S*1.3,.8,6);n=np.abs(fbm(71+side,h,w,S*.9,.7,5));from_=np.floor(a*2.2)/2.2;z=(a*.12+from_*.1-np.exp(-(n*9)**2)*.1).astype(F32);c=lin((74,62,54))*(1+.25*fbm(81,h,w,S*.5,.35,4)).clip(.3,2)[...,None];s.put(np.ones((h,w),F32),0,0,z,c.astype(F32),tex=.25)
    v=np.exp(-(noise(91,h,w,S*1.1,S*.6)*7)**2)*np.clip(noise(92,h,w,S*2.5,S*1.5)-.4,0,1);v=np.clip(v*1.6-.55,0,1)*np.clip(noise(93,h,w,S*.07,S*.04)*1.2-.1,0,1);s.put(gf(v,.7),0,0,z+.03,(214,160,60),gl=1,e=(70,44,10))
    H=s.hm;st=3. if side==0 else 5.6;W_=(112,82,56);bh=7.6 if side==0 else 22.
    for i in range(int(s.wm/st)):
        x=i*st+.02;q=.17 if side==0 else .3;s.box(x-q,0,x+q,H,.35,W_,grain='v',bevel=.05,tex=.2)
    s.box(0,bh,s.wm,bh+(.42 if side==0 else .7),.45,W_,grain='h',bevel=.06,tex=.2)
    if side:s.box(0,9,s.wm,9.5,.42,W_,grain='h',bevel=.06,tex=.2)
    for i in range(int(s.wm/st)):
        x=i*st;q=1. if side==0 else 1.8
        for k in(-1,1):s.poly([(x+k*.1,bh-q),(x+k*.1,bh-q-.3),(x+k*(q+.2),bh),(x+k*(q-.05),bh)],.42,W_,tex=.2)
        for y in(bh+.2,):s.disc(x-.1,y,.05,.6,(60,58,58),dome=1);s.disc(x+.1,y,.05,.6,(60,58,58),dome=1)
        if i%4==1:
            X=x+st/2;y=bh-(1.2 if side==0 else 2.5);s.tube([(X,bh,.012),(X,y,.012)],.6,(30,26,24));s.box(X-.13,y-.36,X+.13,y,.7,(60,50,40));s.box(X-.09,y-.3,X+.09,y-.06,.75,(255,200,110),e=(255,180,80));s.poly([(X-.18,y),(X+.18,y),(X,y+.16)],.78,(50,42,36))
    if side==0:
        for x in(11.4,34,58.6):
            s.poly([(x-.1,1.5),(x+2.3,1.5),(x+2.05,.45),(x+.15,.45)],.7,(84,88,92),rnd=.1,gl=.3);s.rust(x-.2,.4,x+2.4,1.5);s.box(x-.16,1.42,x+2.36,1.54,.86,(70,72,76))
            for j in range(9):s.disc(x+.2+j*.24,1.6+.12*(j%2)+.1*np.sin(j),.2,.6,(150,108,46) if j%3==0 else (80,68,60),dome=.9,tex=.3)
            for q in(.5,1.7):s.disc(x+q,.3,.26,.8,(50,50,54),dome=.3);s.disc(x+q,.3,.1,.9,(90,88,86),dome=.5)
        s.box(0,0,72,.07,.9,(80,64,54));ground(s,(60,50,44),.12,95,.05,None,.7)
        for x,t in((22.5,'NO MATCHES'),(49,'DEEPER')):s.box(x-.9,2.3,x+.9,2.9,.5,(130,100,66),grain='h');s.text(t,x,2.6,.32,.51,(40,22,16),'slab',w=1.6)
    s.light(('left','right')[side]+'5',5,key=(.8,.66,.5),ex=.78,amb=1.3)
def works():
    s=Yard(72,9,90,61);r=s.R;s.brick(0,2,72,8.1,0,(196,192,180),bw=.3,bh=.15,mort=(96,92,86),var=.07);s.brick(0,0,72,2,.03,(70,98,88),bw=.3,bh=.15,mort=(44,54,50),var=.1);s.box(0,1.94,72,2.08,.09,(40,56,52),bevel=.03,gl=.6);s.G[:]=.6
    s.box(0,8.1,72,9,-.1,(66,62,60));[s.box(x,8.1,x+.3,9,.2,(84,80,78)) for x in np.arange(0,72,3)]
    a,b=s.px(0,8.1);H=int(6.1*s.S);bl=np.clip(noise(77,s.h,s.w,s.S*.05,s.S*1.1)*.8+noise(78,s.h,s.w,s.S*1.6,s.S*1.2)*.9-1.25,0,1);sp=np.clip(noise(79,s.h,s.w,s.S*.035,s.S*.04)+noise(80,s.h,s.w,s.S*.8,s.S*.5)*.8-3.2,0,1)*2;m=np.clip(bl*1.6+sp,0,.94);s.C=s.C*(1-m[...,None])+lin((96,8,8))*m[...,None];s.G=np.maximum(s.G,m)
    miss=np.clip((noise(83,s.h,s.w,s.S*.35,s.S*.3)-2.1)*8,0,1)*(np.arange(s.h)[:,None]>s.h*.12);s.Z-=miss*.03;s.C=s.C*(1-miss[...,None])+lin((104,92,80))*miss[...,None]
    for x in(20.4,55):
        s.box(x-.16,0,x+3.56,3.9,.1,(60,66,70),bevel=.05);[s.box(x+q*1.72,0,x+q*1.72+1.66,3.7,.02,(92,102,108),bevel=.03,gl=.4) for q in(0,1)];s.rust(x,0,x+3.4,3.7,.8)
        for q in(.5,2.2):s.box(x+q,2.2,x+q+.7,2.9,-.05,(230,190,110),e=(236,178,84));s.box(x+q+.33,2.2,x+q+.37,2.9,.04,(60,64,68))
        s.box(x+1.4,1.1,x+1.5,1.9,.16,(150,150,146),gl=1);s.box(x+1.92,1.1,x+2.02,1.9,.16,(150,150,146),gl=1);s.box(x+.2,4.05,x+3.2,4.75,.14,(150,26,22),bevel=.03);s.text('IN',x+1.7,4.4,.46,.15,(224,214,190),'slab')
    for x,t in((38,'WASH YOUR HANDS'),(5,'NO SMOKING')):s.box(x,2.6,x+4,3.4,.06,(200,192,170),bevel=.02);s.text(t,x+2,3.0,.42,.07,(130,22,20),'sans',w=3.6)
    s.box(0,7.72,72,7.9,.55,(120,122,122),bevel=.05,gl=.8);[s.box(x,7.9,x+.12,8.4,.5,(90,90,92)) for x in np.arange(1,72,3)]
    x=.8
    while x<71.4:
        k=r.random();x+=r.uniform(.8,1.25);s.disc(x,7.7,.12,.7,(130,130,130),dome=.4,gl=1);s.tube([(x,7.65,.03),(x,7.25,.03),(x+.1,7.1,.03),(x+.04,6.98,.025)],.7,(168,170,170),gl=1)
        if any(d-.6<x<d+4 for d in(20.4,55)):continue
        if k<.45:
            L=r.uniform(2.2,3.1);y=7.15;o=r.uniform(-.05,.05);p=[(x-.12,y),(x+.14,y),(x+.3,y-.45),(x+.27,y-.9),(x+.44,y-1.35),(x+.42,y-L*.72),(x+.22,y-L),(x-.18,y-L-.05),(x-.36,y-L*.7),(x-.33,y-1.3),(x-.2,y-.8),(x-.26,y-.4)];s.poly(p,.4,(150,44,40),rnd=.34,tex=.2,gl=.6);s.poly([(a*.62+x*.38,b*.86+(y-L*.6)*.14) for a,b in p[4:10]],.62,(120,26,26),rnd=.1,tex=.25,gl=.7)
            for j in range(6):t=y-1.35-j*(L-1.55)/6;s.tube([(x-.24,t,.032),(x+.02,t-.06,.036),(x+.27,t+.02,.03)],.7,(216,196,166),gl=.3)
            s.tube([(x-.22,y-.9,.05),(x-.31,y-1.5,.06),(x-.3,y-L*.8,.04)],.56,(206,176,140),tex=.2)
        elif k<.66:
            L=2.3;y=7.0;s.poly([(x-.1,y),(x+.12,y),(x+.4,y-.5),(x+.36,y-L),(x-.36,y-L),(x-.38,y-.5)],.4,(66,72,84),rnd=.34,tex=.2);s.tube([(x-.3,y-.6,.02),(x+.33,y-.55,.02)],.8,(150,130,96));s.tube([(x-.32,y-1.4,.02),(x+.33,y-1.45,.02)],.8,(150,130,96));[s.tube([(x+q,y-L+.1,.09),(x+q,y-L-.3,.08),(x+q+.1,y-L-.42,.07)],.45,(170,138,120)) for q in(-.14,.16)]
    s.box(0,0,72,.1,.2,(52,50,48));s.light('left6',6,key=(.86,.88,.86),ex=.74,wet=1,cav=.9)
JOB={0:(left0,lambda:towers(0,5)),1:(lambda:yard(1,0),lambda:yard(1,1)),2:(lambda:salt(0),lambda:salt(1)),3:(lambda:shore(0),lambda:shore(1)),4:(lambda:carnival(0),lambda:carnival(1)),5:(lambda:mine(0),lambda:mine(1)),6:(works,lambda:towers(6,9))}
if __name__=='__main__':
    for a in sys.argv[1:] or '0123456':
        for i,f in enumerate(JOB[int(a[0])]):
            if len(a)<2 or a[1]==str(i):f()
