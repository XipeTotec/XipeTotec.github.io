import numpy as np
from PIL import Image,ImageDraw as _ID
# Everything is laid out on a 120 by 236 grid and drawn K times as fine.
import os
K=int(os.environ.get("SPARE_K",2));W,H=120*K,236*K
def smooth(p):
    # round the corners of organic shapes a little; boxes keep theirs
    p=[tuple(map(float,q)) for q in p]
    if len(p)<6:return p
    for a in(.2,.25):p=[q for i in range(len(p)) for q in((p[i-1][0]+(p[i][0]-p[i-1][0])*(1-a),p[i-1][1]+(p[i][1]-p[i-1][1])*(1-a)),(p[i][0]+(p[(i+1)%len(p)][0]-p[i][0])*a,p[i][1]+(p[(i+1)%len(p)][1]-p[i][1])*a))]
    return p
class _D:
    def __init__(s,im):s.d=_ID.Draw(im)
    def sc(s,p):return [(x*K,y*K) for x,y in p] if isinstance(p[0],(tuple,list)) else tuple(v*K for v in p)
    def polygon(s,p,**k):s.d.polygon(s.sc(smooth(p)),**k)
    def ellipse(s,b,**k):x0,y0,x1,y1=b;s.d.ellipse((x0*K,y0*K,x1*K+K-1,y1*K+K-1),**k)
    def rectangle(s,b,**k):x0,y0,x1,y1=b;s.d.rectangle((x0*K,y0*K,x1*K+K-1,y1*K+K-1),**k)
    def rounded_rectangle(s,b,r,**k):s.d.rounded_rectangle(s.sc(b),r*K,**k)
    def line(s,p,width=1,**k):s.d.line(s.sc(p),width=max(1,width*K-1),joint='curve',**k)
class ImageDraw:Draw=_D
def block(x,y):x=int(round(x*K));y=int(round(y*K));return[(x+i,y+j) for i in range(K) for j in range(K) if 0<=x+i<W and 0<=y+j<H]
BY=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16
B=np.tile(BY,(H//4+1,W//4+1))[:H,:W]
hexr=lambda s:[tuple(int(c[i:i+2],16) for i in(0,2,4)) for c in s.split()]
RAMP=dict(skin=hexr('2a2426 4e4342 7c6c64 a8978a cfc0ae'),coat=hexr('0a0a0d 15161b 23252c 353943 505662'),brown=hexr('0c0908 1b1512 2e241d 47382c 66523f'),black=hexr('060608 0d0d11 17181e 252730 3c404c'),cloth=hexr('23282b 3d474b 5f6d70 87969a b4c0c0'),wood=hexr('17110c 2e2217 4a3823 6b5334 8c7048'),steel=hexr('15171a 2b2f34 4a5057 747c84 adb5ba'),fur=hexr('1a1714 37312a 5a5145 83786a b0a591'),bone=hexr('3a342c 685e50 988b76 c4b699 e8dcbd'),red=hexr('1c0605 3c0d0a 651711 962318 c43a28'))
class Fig:
    def __init__(s):s.L=[];s.px=[]
    def mask(s,poly):
        im=Image.new('1',(W,H));ImageDraw.Draw(im).polygon(poly,fill=1);return np.array(im)
    def part(s,poly,ramp,folds=(),bias=0,flat=0,n=0,ell=False):
        if ell:
            im=Image.new('1',(W,H));ImageDraw.Draw(im).ellipse(poly,fill=1);m=np.array(im)
        else:m=s.mask(poly)
        ys,xs=np.nonzero(m);sh=np.zeros((H,W))
        for y in np.unique(ys):
            r=xs[ys==y];a,b=r.min(),r.max();t=(np.arange(a,b+1)-a)/max(1,b-a);sh[y,a:b+1]=1.02-np.abs(t-.24)**1.15*1.2
        yy=(np.arange(H)[:,None]-ys.min())/max(1,ys.max()-ys.min());sh-=yy*.28
        for (x0,y0,x1,y1,w,d) in folds:
            Y,X=np.mgrid[:H,:W]/K;L=np.hypot(x1-x0,y1-y0)+1e-6;u=((X-x0)*(x1-x0)+(Y-y0)*(y1-y0))/L**2;dist=((X-x0)*(y1-y0)-(Y-y0)*(x1-x0))/L
            k=(u>0)&(u<1);sh-=np.where(k&(dist>=0)&(dist<w),d*(1-dist/w),0);sh+=np.where(k&(dist<0)&(dist>-1.6),d*.55,0)
        if n:sh+=np.random.default_rng(n).normal(0,.16,(H,W))
        s.L.append((m,sh*(1-flat)+.5*flat+bias,ramp))
    def dot(s,pts,c):s.px.append((len(s.L),[tuple(p) for p in pts],c))
    def line(s,a,b,c,w=1):
        im=Image.new('1',(W,H));ImageDraw.Draw(im).line([a,b],fill=1,width=w);y,x=np.nonzero(np.array(im));s.dot(list(zip(x/K,y/K)),c)
def limb(x0,y0,x1,y1,a,b):return [(x0-a,y0),(x0+a,y0),(x1+b,y1),(x1-b,y1)]
D=(12,10,12)
def arm(x0,y0,x1,y1,a,b):
    k=1 if x0<60 else -1
    return [(x0-k*a,y0+9),(x0-k*a*.5,y0+2),(x0+k*a*.6,y0-3),(x0+k*(a+4),y0-3),(x0+k*a,y0+16),(x1+k*b,y1),(x1-k*b,y1)]
def head(f,x=60,y=22,ramp='skin',eye=(210,214,200),cig=True,mouth=1,brow=2):
    # long skull, hollow cheeks, eyes set back in the dark
    P=lambda p,**k:f.part([(x+a,y+b) for a,b in p],ramp,**k);r=RAMP[ramp];S=lambda p,c:f.dot([(x+a,y+b) for a,b in p],c)
    P([(-5,30),(5,30),(6,42),(-6,42)],bias=-.35)
    for k in(-3,2.5):f.line((x+k,y+33),(x+k*1.3,y+42),r[1])
    P([(-9,4),(-5,0),(5,0),(9,4),(10,16),(7,26),(3,34),(-3,34),(-7,26),(-10,16)])
    P([(-9,9),(-5,10.4),(0,12),(5,10.4),(9,9),(9,12.6),(5,13.6),(0,14),(-5,13.6),(-9,12.6)],bias=.1)
    for sd in(-1,1):
        P([(sd*1.6,14),(sd*4,12.6),(sd*8,13.2),(sd*8.8,16),(sd*7,19.4),(sd*3.6,19.2),(sd*1.8,17)],bias=-1.1)
        P([(sd*9,18.4),(sd*6,20.4),(sd*4.4,22),(sd*8,22)],bias=.22)
        P([(sd*4.6,22),(sd*8,21.4),(sd*6.6,26.4),(sd*3.8,31),(sd*3.4,27)],bias=-.62)
        f.line((x+sd*2.6,y+4.5),(x+sd*6.4,y+5.4),r[2])
        if eye:
            f.part((x+sd*4.9-2.1,y+14.3,x+sd*4.9+1.1,y+16.8),ramp,ell=True,bias=.2);S([(sd*4.9-2+k*.5,15.2+j*.5) for k in range(6) for j in range(3)],eye);S([(sd*4.9-.8,15.6)],D);S([(sd*4.9-1.6,15)],(255,255,250))
    P([(-1,13),(1,13),(2.8,20.6),(1.6,22.6),(-1.6,22.6),(-2.2,20.6)],bias=.24);S([(-1.6,22),(1.2,22)],r[0])
    if mouth:
        P([(-4,26.4),(0,25.8),(4.4,26.4),(4.8,27.6),(0,28),(-4,27.6)],bias=-1.1);P([(-3,28.4),(3.4,28.4),(2.4,30),(-2,30)],bias=.05);S([(-2.6+k*1.3,26.4) for k in range(5)],r[3])
    if cig:
        for k in range(18):S([(4+k*.5,27+k*.1),(4+k*.5,27.5+k*.1)],(226,220,204) if k>4 else (176,120,50))
        S([(13,28.6),(13,29.2)],(255,120,40));S([(13.6,28.6)],(255,210,110))
def render(f,mode='gaunt'):
    im=np.zeros((H,W,4),np.uint8);L=list(f.L);tot=np.zeros((H,W),bool)
    for m,_,_ in L:tot|=m
    def drawpx(i):
        for k,pts,c in f.px:
            if k==i:
                for a,b in pts:
                    for x,y in block(a,b):
                        if tot[y,x] or max(c)>200:im[y,x]=(*c,255)
    drawpx(0)
    for i,(m,sh,rn) in enumerate(L):
        o=np.zeros_like(m);
        for dx,dy in((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,1),(1,-1),(-1,-1)):o|=np.roll(m,(dy,dx),(0,1))
        im[o&~m]=(5,5,7,255);r=np.array(RAMP[rn]);q=np.clip((sh*4.3+(B-.5)*.95),0,4).round().astype(int);im[m]=np.concatenate([r[q[m]],np.full((m.sum(),1),255)],1);drawpx(i+1)
    if getattr(f,'veil',None):
        vm=f.mask(f.veil);Y,X=np.mgrid[:H,:W];n=vm&(((X+Y)%3==0)|((X-Y)%4==0));im[n]=(8,8,10,255)
    return Image.fromarray(im)
