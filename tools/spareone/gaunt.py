import numpy as np
from PIL import Image,ImageDraw
W,H=120,236;BY=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16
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
            r=xs[ys==y];a,b=r.min(),r.max();t=(np.arange(a,b+1)-a)/max(1,b-a);sh[y,a:b+1]=1-np.abs(t-.24)*1.15
        yy=(np.arange(H)[:,None]-ys.min())/max(1,ys.max()-ys.min());sh-=yy*.28
        for (x0,y0,x1,y1,w,d) in folds:
            Y,X=np.mgrid[:H,:W];L=np.hypot(x1-x0,y1-y0)+1e-6;u=((X-x0)*(x1-x0)+(Y-y0)*(y1-y0))/L**2;dist=((X-x0)*(y1-y0)-(Y-y0)*(x1-x0))/L
            k=(u>0)&(u<1);sh-=np.where(k&(dist>=0)&(dist<w),d*(1-dist/w),0);sh+=np.where(k&(dist<0)&(dist>-1.6),d*.55,0)
        if n:sh+=np.random.default_rng(n).normal(0,.16,(H,W))
        s.L.append((m,sh*(1-flat)+.5*flat+bias,ramp))
    def dot(s,pts,c):s.px.append((len(s.L),[tuple(p) for p in pts],c))
    def line(s,a,b,c,w=1):
        im=Image.new('1',(W,H));ImageDraw.Draw(im).line([a,b],fill=1,width=w);y,x=np.nonzero(np.array(im));s.dot(list(zip(x,y)),c)
def limb(x0,y0,x1,y1,a,b):return [(x0-a,y0),(x0+a,y0),(x1+b,y1),(x1-b,y1)]
D=(12,10,12)
def arm(x0,y0,x1,y1,a,b):
    k=1 if x0<60 else -1
    return [(x0-k*a,y0+9),(x0-k*a*.5,y0+2),(x0+k*a*.6,y0-3),(x0+k*(a+4),y0-3),(x0+k*a,y0+16),(x1+k*b,y1),(x1-k*b,y1)]
def head(f,x=60,y=22,ramp='skin',eye=(210,214,200),cig=True,mouth=1,brow=2):
    # long skull, hollow cheeks, eyes set back in the dark
    f.part([(x-5,y+30),(x+5,y+30),(x+6,y+42),(x-6,y+42)],ramp,bias=-.35)
    f.part([(x-9,y+4),(x-5,y),(x+5,y),(x+9,y+4),(x+10,y+16),(x+7,y+26),(x+3,y+34),(x-3,y+34),(x-7,y+26),(x-10,y+16)],ramp)
    r=RAMP[ramp]
    f.dot([(x+i,y+13+j) for i in range(-8,-1) for j in range(0,6)]+[(x+i,y+13+j) for i in range(2,9) for j in range(0,6)],r[0]);f.dot([(x+i,y+12) for i in range(-8,9)],r[1])
    f.dot([(x-7,y+18),(x-6,y+19),(x-5,y+19),(x-4,y+19),(x+4,y+19),(x+5,y+19),(x+6,y+19)],r[1])
    if eye:f.dot([(x-4,y+15),(x-3,y+15),(x+4,y+15),(x+5,y+15)],eye);f.dot([(x-3,y+16),(x+5,y+16)],D)
    f.dot([(x,y+14+k) for k in range(8)],r[4]);f.dot([(x+1,y+16+k) for k in range(6)]+[(x+2,y+20),(x+2,y+21),(x-1,y+22),(x,y+22),(x+1,y+22)],r[1])
    f.dot([(x-7+k//3,y+21+k) for k in range(8)]+[(x-6+k//3,y+22+k) for k in range(6)]+[(x+7-k//3,y+20+k) for k in range(10)]+[(x+6-k//3,y+21+k) for k in range(9)]+[(x+5-k//3,y+23+k) for k in range(6)],r[1])
    if mouth:f.dot([(x+i,y+27) for i in range(-3,5)],r[0]);f.dot([(x+i,y+29) for i in range(-2,3)],r[1])
    if cig:
        for k in range(9):f.dot([(x+4+k,y+27+k//5)],(226,220,204) if k>1 else (176,120,50));
        f.dot([(x+13,y+28),(x+13,y+29)],(255,120,40));f.dot([(x+14,y+28)],(255,210,110))
def grave():
    f=Fig()
    for a in(-1,1):f.part(limb(60+a*8,150,60+a*10,218,8,6),'brown',[(60+a*9,155,60+a*7,212,5,.4)]);f.part([(60+a*10-8,214),(60+a*10+8,214),(60+a*10+10,224),(60+a*10-9,224)],'black')
    f.part(arm(30,70,24,140,7,5),'brown',[(30,80,27,130,4,.4)]);f.part((19,136,30,151),'skin',ell=True,bias=-.1)
    f.part([(40,64),(80,62),(88,76),(84,120),(86,172),(36,172),(38,120),(32,78)],'brown',[(50,80,46,168,7,.45),(66,76,68,170,8,.5),(78,90,80,168,5,.35),(40,104,84,112,5,.3)])
    f.part([(44,62),(76,60),(72,78),(60,84),(48,78)],'coat',[(60,64,60,82,4,.4)])
    head(f,60,24)
    f.part([(52,46),(69,46),(70,58),(65,74),(60,80),(55,72),(51,58)],'fur',[(60,52,61,78,3,.5),(56,52,57,72,2,.4),(65,52,64,72,2,.4)],bias=-.05,n=3);f.dot([(x,51) for x in range(57,65)],D)
    for k in range(9):f.dot([(64+k,51+k//5)],(226,220,204))
    f.dot([(73,52)],(255,120,40));f.dot([(73,53)],(255,190,90))
    f.part([(47,30),(50,20),(66,18),(73,24),(74,30)],'black',[(52,22,72,24,3,.3)]);f.part([(48,29),(82,30),(83,33),(50,33)],'black',bias=-.2)
    f.part(limb(96,14,93,206,1.6,1.6),'wood');f.part([(88,200),(98,200),(101,207),(98,223),(90,223),(86,207)],'steel',[(93,202,93,221,2,.4)])
    f.part(arm(86,74,94,122,7,5),'brown',[(88,82,93,118,4,.4)]);f.part((88,116,101,130),'skin',ell=True);f.dot([(90,122),(93,121),(96,121),(99,122),(90,123),(93,122),(96,122)],RAMP['skin'][1])
    return f
def widow():
    f=Fig()
    f.part([(44,72),(76,72),(82,110),(94,224),(26,224),(38,110)],'black',[(52,112,42,222,7,.5),(62,112,62,222,8,.55),(72,112,80,222,7,.5),(47,130,33,222,4,.35)])
    f.part([(38,70),(48,62),(72,62),(82,70),(84,112),(36,112)],'black',[(60,66,60,110,5,.4)],bias=.05)
    f.part(arm(37,74,42,122,6,4),'black',[(38,80,41,118,3,.4)],bias=.06);f.part(arm(83,74,76,122,6,4),'black',[(83,80,78,118,3,.4)],bias=.02)
    f.part([(50,120),(56,118),(66,118),(70,122),(68,140),(63,152),(57,152),(52,140)],'skin',[(60,120,60,150,2,.5)],bias=-.05);f.dot([(x,y) for x in(55,58,62,65) for y in range(126,146)],RAMP['skin'][1])
    f.part([(46,66),(74,66),(80,76),(60,86),(40,76)],'fur',bias=-.1,n=5)
    head(f,60,26,cig=False)
    f.part([(49,30),(54,20),(66,20),(71,30),(73,46),(70,50),(68,34),(52,34),(50,50),(47,46)],'fur',bias=-.15,n=2)
    f.part([(36,28),(48,24),(72,24),(84,28),(82,32),(38,32)],'black',bias=.1);f.part([(49,26),(52,14),(68,14),(71,26)],'black',bias=.1);f.dot([(x,24) for x in range(50,71)],RAMP['red'][3])
    f.veil=[(40,32),(80,32),(84,62),(60,74),(36,62)]
    f.part([(74,120),(88,118),(90,136),(76,138)],'wood',[(80,120,82,136,3,.3)]);f.dot([(x,127) for x in range(76,89)],RAMP['steel'][3])
    return f
def nurse():
    f=Fig()
    for a in(-1,1):f.part(limb(60+a*7,160,60+a*7,216,5,3.6),'cloth',bias=-.35);f.part([(60+a*7-6,213),(60+a*7+7,213),(60+a*7+9,224),(60+a*7-7,224)],'cloth',bias=.05)
    f.part(arm(38,72,33,136,6,4.5),'cloth',[(38,80,35,130,3,.45)],bias=-.12);f.part((27,132,37,147),'skin',ell=True)
    f.part([(44,64),(76,64),(82,74),(78,112),(84,182),(36,182),(42,112),(38,74)],'cloth',[(52,112,46,180,5,.45),(66,112,68,180,6,.45),(46,82,76,92,4,.3)],bias=-.12)
    f.part([(47,86),(73,86),(75,112),(79,176),(41,176),(45,112)],'bone',[(54,114,50,174,5,.4),(66,114,69,174,6,.4)],bias=-.05)
    rg=np.random.default_rng(4)
    for (cx,cy,s) in((58,128,8),(66,146,6),(50,150,4)):
        for _ in range(int(s*16)):
            x,y=rg.normal(cx,s*.5),rg.normal(cy,s*.75);f.dot([(int(x),int(y))],RAMP['red'][rg.integers(1,3)])
    f.part([(45,110),(76,110),(76,115),(45,115)],'bone',bias=-.2)
    f.part(arm(82,72,88,134,6,4.5),'cloth',[(82,80,87,130,3,.45)],bias=-.12);f.part((82,130,93,145),'skin',ell=True)
    head(f,60,26,cig=False)
    f.part([(49,40),(50,28),(56,22),(66,22),(71,29),(71,40),(68,32),(60,29),(52,33)],'brown',bias=.05)
    f.part([(49,24),(53,14),(67,14),(71,24),(70,28),(50,28)],'bone',bias=-.05);f.dot([(x,21) for x in range(57,64)]+[(60,y) for y in range(18,25)],RAMP['red'][3])
    f.line((87,146),(87,166),RAMP['steel'][2]);f.part([(80,164),(95,164),(97,186),(78,186)],'steel',bias=-.1);f.part([(82,168),(93,168),(94,182),(81,182)],'cloth',bias=.1)
    return f
def hitman():
    f=Fig()
    for a in(-1,1):f.part(limb(60+a*7,160,60+a*8,218,6.5,5),'black',[(60+a*7,164,60+a*7,214,4,.4)]);f.part([(60+a*8-7,214),(60+a*8+7,214),(60+a*8+9,224),(60+a*8-8,224)],'black',bias=.12)
    f.part(arm(36,74,33,134,7,5.5),'coat',[(36,82,34,130,4,.45)]);f.part((27,130,38,144),'black',ell=True,bias=.15)
    f.part([(42,64),(78,64),(86,74),(80,112),(88,196),(32,196),(40,112),(34,74)],'coat',[(50,116,42,194,7,.5),(62,70,62,194,6,.55),(74,116,79,194,6,.45),(44,80,58,100,4,.3)])
    f.part([(38,110),(82,110),(82,116),(38,116)],'black',bias=.1);f.dot([(x,y) for x in range(58,65) for y in(111,115)]+[(58,y) for y in range(111,116)]+[(64,y) for y in range(111,116)],RAMP['steel'][3])
    head(f,60,24,eye=None)
    f.part([(44,70),(50,50),(56,60),(60,74),(54,82)],'coat',bias=.12);f.part([(76,70),(70,50),(65,60),(60,74),(66,82)],'coat',bias=-.05)
    f.part([(34,32),(46,28),(74,28),(86,32),(84,36),(36,36)],'black',bias=.12);f.part([(46,30),(48,16),(56,13),(60,15),(65,13),(72,17),(74,30)],'black',[(60,15,60,28,4,.4)],bias=.12);f.dot([(x,27) for x in range(47,74)],RAMP['steel'][1])
    f.part(arm(84,74,88,134,7,5.5),'coat',[(84,82,87,130,4,.45)]);f.part((82,130,93,144),'black',ell=True,bias=.15)
    f.part([(80,146),(97,146),(100,162),(97,172),(103,190),(98,206),(79,206),(74,190),(80,172),(77,162)],'black',[(88,148,88,204,4,.35)],bias=.14);f.dot([(x,176) for x in range(82,97)],RAMP['steel'][2])
    return f
def render(f,mode='gaunt'):
    im=np.zeros((H,W,4),np.uint8);L=list(f.L);tot=np.zeros((H,W),bool)
    for m,_,_ in L:tot|=m
    def drawpx(i):
        for k,pts,c in f.px:
            if k==i:
                for x,y in pts:
                    if 0<=x<W and 0<=y<H and tot[y,x] or (0<=x<W and 0<=y<H and max(c)>200):im[y,x]=(*c,255)
    drawpx(0)
    for i,(m,sh,rn) in enumerate(L):
        o=np.zeros_like(m);
        for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):o|=np.roll(m,(dy,dx),(0,1))
        im[o&~m]=(5,5,7,255);r=np.array(RAMP[rn]);q=np.clip((sh*4.3+(B-.5)*.95),0,4).round().astype(int);im[m]=np.concatenate([r[q[m]],np.full((m.sum(),1),255)],1);drawpx(i+1)
    if getattr(f,'veil',None):
        vm=f.mask(f.veil);Y,X=np.mgrid[:H,:W];n=vm&(((X+Y)%3==0)|((X-Y)%4==0));im[n]=(8,8,10,255)
    return Image.fromarray(im)
FIG=dict(grave=grave,widow=widow,nurse=nurse,hitman=hitman)
if __name__=='__main__':
    o=Image.new('RGB',(4*W*3,H*3),(48,48,54))
    for i,(n,g) in enumerate(FIG.items()):
        x=render(g()).resize((W*3,H*3),0);o.paste(x,(i*W*3,0),x)
    o.save('g.png')
