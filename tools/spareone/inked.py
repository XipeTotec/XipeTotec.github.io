"""Hand-inked: solid blacks, hatching at the edge of the dark, and a brush line that swells and thins.
Importing this swaps the light in sculpt.py for ink. Figures drawn for it are at the bottom.
Run: SPARE_FULL=1 SPARE_K=10 python3 inked.py dealer   writes img/ink/<id>.webp (three frames) and img/ink/<id>-face.webp"""
import os,sys
os.environ.setdefault('SPARE_FULL','1');os.environ.setdefault('SPARE_K','10')
import numpy as np,cv2
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt as edt
import portrait as p,sculpt as s
from horror import circ,RAMP
K,W,T,X,Y=p.K,p.W,p.T,p.X,p.Y
gf=lambda a,q:cv2.GaussianBlur(np.asarray(a,np.float32),(0,0),max(q,.3))
INK=np.array((12,11,13.))
S0=float(os.environ.get('INK_SCALE',1))      # how big the hand that drew it was: 1 for the street, less for close to
def nz(seed,sx,sy=None):
    sy=sy or sx;f=max(1,int(min(sx,sy)*K/3));a=np.random.default_rng(seed).normal(0,1,(T//f+8,W//f+8)).astype(np.float32);a=cv2.GaussianBlur(a,(0,0),sigmaX=max(.4,sx*K/f),sigmaY=max(.4,sy*K/f));a=cv2.resize(a,(a.shape[1]*f,a.shape[0]*f),interpolation=cv2.INTER_CUBIC)[2*f:2*f+T,2*f:2*f+W];return a/(a.std()+1e-6)
R=dict(wx=nz(1,1.5),wy=nz(2,1.5),wide=nz(3,3.2),dry=nz(4,.16,.9),spl=nz(5,.22),blot=nz(6,4),scr=nz(7,.07,2.6),h=nz(8,6),pap=nz(9,.12))
KEY=np.array((.62,-.52,.5));KEY/=np.linalg.norm(KEY)
AMB=np.array((1.22,.98,.66));DIM=np.array((.36,.44,.5))
sat=lambda v,a,w:np.clip((v-a)/w+.5,0,1)
def hatch(cov,ow,per,ang=-.95):
    """lines as thick as the dark is deep, and crossed where it is deepest"""
    a=ang+((ow*7)%5-2)*.13;q=(X*np.cos(a)+Y*np.sin(a)+R['h']*.35*S0)/(per);t=np.abs(q%1-.5)*2;n=R['dry']*.13;l1=sat(cov*.92+n-t,0,.22)
    a=a+1.25;q=(X*np.cos(a)+Y*np.sin(a)+R['h']*.3*S0)/(per);t=np.abs(q%1-.5)*2;return np.maximum(l1,sat((cov-.62)*1.9+n-t,0,.22))*(cov>.05)
def cel(C,nx,ny,nz_,sd,ao,al,SK,SP,GL,k,smoke=False,**_):
    b=max(.8,k*.3);nx,ny,nz_=[gf(q,b) for q in(nx,ny,nz_)];l=nx*KEY[0]+ny*KEY[1]+nz_*KEY[2];d=np.minimum(l,gf(sd,k*.2)*1.15-.12)+R['wide']*.018
    cel.d=d;dark=sat(np.where(SK>.5,-.12,.17)-d,0,.03);occ=sat(np.where(SK>.5,.24,.40)-gf(ao,k*.25),0,.05);sh=sat(.47-d,0,.03);hi=sat(d-.93,0,.03);cov=np.clip((np.where(SK>.5,.12,.40)-d)/.27,0,1);cov=np.maximum(cov,np.clip((np.where(SK>.5,.42,.56)-gf(ao,k*.4))/.2,0,1)*.9)*(al>.5)
    g=(C@np.array((.3,.59,.11)))[...,None];c=np.clip(g+(C-g)*.74,0,None)*1.45;c=c*np.where(SK[...,None]>.5,1.25,1.);o=c*AMB*(1-sh[...,None])*(1+.38*hi)[...,None]+c*DIM*sh[...,None]
    # dirt that was drawn, not sprayed
    g=sat(R['spl']+R['blot']*.7,2.05,.12)*(1-.7*SK);o=o*(1-.6*g)[...,None];q=sat(R['scr']+R['blot']*.5,1.95,.2)*(1-SK)*(1-sh);o=o+(q*.05)[...,None]
    h=sat((nx*-.8+ny*-.3),.70,.05)*sat(gf(ao,k*.2),.5,.1);o=o+(h[...,None]*np.array((.02,.07,.085)))
    ink=np.maximum(np.maximum(dark,occ),hatch(cov*(1-.45*SK),cel.ow,1.55*S0));cel.ink=ink*(al>.02);return o
def wob(m,a):return cv2.remap(m.astype(np.float32),(X*K+R['wx']*a*K).astype(np.float32),(Y*K+R['wy']*a*K).astype(np.float32),cv2.INTER_NEAREST,borderMode=cv2.BORDER_CONSTANT)
def lines(OW,Z,al,C,k):
    a=wob(al,.2*S0)>.5;ow=wob(OW,.2*S0).astype(int);d=np.clip(cel.d,0,1);w=np.clip(.75+R['wide']*.42,.25,1.7)*(1+.9*np.clip(.5-d,0,.5)*2)
    ins=edt(a)/k;out=sat(1.02*S0*w-ins,0,1/k*1.2)*a;e=np.zeros(al.shape,bool);lc=np.clip(C,0,None)**.45
    for ax in(0,1):n=np.roll(ow,-1,ax);e|=(ow!=n)&a&np.roll(a,-1,ax)&((np.abs(np.roll(Z,-1,ax)-Z)/k>.35)|(np.abs(np.roll(lc,-1,ax)-lc).sum(-1)>.14))
    q=edt(~e)/k if e.any() else 9;w2=np.clip(.62+R['wide'][::-1]*.4,.12,1.4)*(1+.9*np.clip(.5-d,0,.5)*2);ln=sat(.33*S0*w2-q,0,1/k*1.2);return np.maximum(np.maximum(out,ln),cel.ink)
_light=s.light
def strokes(f):
    """the pen itself: each a run of points with a width at both ends and a belly between"""
    n=2;m=Image.new('L',(W*n,T*n));g=ImageDraw.Draw(m)
    for pts,w0,w1,w2 in getattr(f,'pen',[]):
        q=curve(pts,False,10);u=np.linspace(0,1,len(q));w=np.where(u<.5,w0+(w1-w0)*np.sin(u*np.pi),w2+(w1-w2)*np.sin(u*np.pi))*.5
        t=np.gradient(q,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-9;o=np.stack([-t[:,1],t[:,0]],1)*w[:,None];g.polygon([tuple(v*K*n) for v in np.concatenate([q+o,(q-o)[::-1]])],fill=255)
    for pts in getattr(f,'black',[]):g.polygon([tuple(v*K*n) for v in curve(pts,True,8)],fill=255)
    a=np.asarray(m.resize((W,T),Image.LANCZOS))/255.;return wob2(a)
def wob2(m):return cv2.remap(m.astype(np.float32),(X*K+R['wx']*.09*K).astype(np.float32),(Y*K+R['wy']*.09*K).astype(np.float32),cv2.INTER_LINEAR)
def light(f,smoke):
    im,al=_light(f,smoke);g=strokes(f)[...,None]*.97;im=im*(1-g)+INK*g;al=np.maximum(al,g[...,0]) if getattr(f,'loose',0) else al
    im=im*(1+R['pap']*.022)[...,None];return im,al
import types
def cel_(C,*a,**k):cel.ow=cel_.ow;return cel(C,*a,**k)
cel_.ow=0
s.cel=cel_;s.lines=lines;s.light=light
s.KEY=KEY;s.STATE['ink']=1
def curve(P,closed=True,n=10):
    P=np.array(P,float)
    if len(P)<3:return np.linspace(P[0],P[-1],n)
    Q=np.concatenate([P[-1:],P,P[:2]]) if closed else np.concatenate([2*P[:1]-P[1:2],P,2*P[-1:]-P[-2:-1]]);o=[];t=np.linspace(0,1,n,endpoint=False)[:,None]
    for i in range(1,len(Q)-2):a,b,c,d=Q[i-1:i+3];o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.concatenate(o+([] if closed else [P[-1:]]))
# ---------- the paintbox: dirty teal, olive, rust, grey, bone
hx=lambda t:[tuple(int(v[i:i+2],16) for i in(0,2,4)) for v in t.split()]
for n,c in dict(teal='1a2628 2c4144 41595b 5a7472 7c928c',olive='23251a 3c3f2a 575a3c 757750 979770',rust='2a1812 47291e 68402e 8a5a42 a98066',ash='26282a 414445 5f6262 7e807d a3a398',bone='3a352c 6a6250 988e74 bdb294 dcd3b6',flesh='33271f 5c4838 87705a ad957a cbb799',pit='060607 09090a 0c0c0e 0f0f11 131316',queer='24401a 4c7a28 86bc42 b8e06a e4fbb0',floss='43282a 74464a a47270 caa096 e6ccbe',fur='221a14 40332a 635142 87725e ab9880',tar='121214 1b1c1f 292b2f 3a3d42 50545a',mine='22261d 414836 646d54 8a9374 b0b796',blood='1e0d0b 3a1712 5a251c 78392c 96604e',brass='2c2010 54401e 80642e a98a46 c9ae70').items():RAMP['i_'+n]=hx(c)
[q.FLESH.update({'i_flesh','i_mine','i_queer','i_floss'}) for q in(s,p)];s.HARD.update({'i_bone'});s.METAL=s.METAL
class Fig(p.Fig):
    # drawn large and loose, then set down to a man's true measure: g is which map is in use, and how it scales
    def __init__(f):super().__init__();f.acc=[];f.pen=[];f.black=[];f.g=BODY
    def at(f,P):return [f.g(*v) for v in P]
    def sh(f,P,r,b=0,sm=True):P=f.at(P);f.part([tuple(v) for v in (curve(P) if sm else P)],r,bias=b)
    def ln(f,P,w=.5,a=.08,b=.08):f.pen.append((f.at(P),a,w*.8,b))
    def bl(f,P):f.black.append(f.at(P))
    def eyeb(f,x,y,r,iris,look=(0,0)):f.lay(('eye',*f.g(x,y),r*.68,iris,(look[0]*.7,look[1]*.7)))
    def rd(f,x,y,r,ramp,b=0):circ(f,[(*f.g(x,y),r*.68)],ramp,bias=b)
YA,YB=(40,62,74,112,143,165,190,214,234),(37,50,58,99,125,145,172,195,234)
BODY=lambda x,y:(61+(x-61)*.635,float(np.interp(y,YA,YB)))
LEGS=lambda x,y:(61+(x-61)*.72,y)
HEAD=lambda x,y:(61+(x-61)*.70,52.4+(y-67)*.78)
HAT=lambda x,y:(61+(x-61)*(.70 if y<34 and abs(x-61)<21 else .60),52.4+(y-67)*.76)
def dealer(st=0):
    """the horse trader. Mostly coat: shoulders like a wardrobe, a small mean head sunk in the collar, eyes for sale in the lining"""
    f=Fig();s_=f.sh;l=f.ln;a=st*2.2
    # legs and boots
    f.g=LEGS
    s_([(44,176),(60,178),(60,205),(59,218-a*.6),(45,218-a*.6),(43,200)],'i_tar',.02);s_([(61,178),(78,176),(80,200),(77,218+a*.6),(63,218+a*.6),(61,205)],'i_tar',.02)
    for x,q,o in((52,-a*.6,-1),(70,a*.6,1)):s_([(x-8,212+q),(x+8,212+q),(x+8.4,222+q),(x+9+o*2.4,230+q),(x+8+o*4,234+q),(x-9+o*3,234+q),(x-10+o*2.4,229+q),(x-8,221+q)],'i_rust',-.18);l([(x-7,219+q),(x,221+q),(x+7,219+q)],.8);l([(x-6,224+q),(x+1,226+q),(x+6,223.6+q)],.6);l([(x-9+o*3,232+q),(x,232.6+q),(x+8+o*3,232+q)],1.1)
    f.g=BODY
    # the lining, and what looks out of it
    s_([(46,72),(88,72),(100,110),(105,160),(108,203),(82,214),(40,214),(30,190),(40,120)],'i_blood',-.2)
    s_([(49,70),(75,70),(76,110),(74,150),(76,182),(48,182),(49,140),(47,105)],'i_olive',-.1);s_([(56,70),(68,70),(66,96),(62,104),(58,96)],'i_bone',-.24)
    for i,y in enumerate((108,121,134)):f.rd(62+(i%2)*.6,y,1.5,'i_brass',.1)
    s_([(47,150),(76,150),(77,158),(47,158)],'i_rust',-.1,False);s_([(57,149),(67,149),(67,159),(57,159)],'i_brass',.05,False);f.bl([(59.4,151.6),(64.6,151.6),(64.6,156.4),(59.4,156.4)])
    l([(52,164),(56,172),(55,181)],.7);l([(71,163),(68,172),(70,181)],.7)
    E=[(82,92,3.3,(96,120,60)),(90,105,2.7,(150,96,40)),(82,117,3.7,(70,116,120)),(92.5,129,3.1,(110,40,30)),(83,142,3.0,(150,120,50)),(94.5,153,3.6,(80,110,70)),(84.5,166,3.4,(90,100,110)),(97,177,2.9,(150,84,40)),(87,190,3.2,(96,120,60))]
    for i,(x,y,r,c) in enumerate(E):f.eyeb(x+a*.2,y,r,c,((i%3-1)*.22*r,((i*2)%3-1)*.16*r))
    # the coat
    s_([(47,63),(33,64),(22,72),(14.5,88),(13,112),(15,140),(11,172),(6,206),(18,213),(32,209),(47,215),(52,178),(50,140),(53,104),(55,74)],'i_teal',.02)
    s_([(76,63),(90,64),(101,72),(108,88),(110,112),(107,122),(98,117),(90,100),(82,84),(75,74)],'i_teal',.02)
    s_([(100,112),(108,116),(112,150),(117,184),(121,204),(109,212),(104,190),(103,160),(100,136)],'i_teal',-.04)
    # drag of the cloth
    for P,w in(([(30,72),(27,92),(30,118),(24,150),(22,190)],1.5),([(41,86),(37,116),(41,150),(34,196)],1.7),([(48,110),(44,140),(46,176),(42,208)],1.3),([(20,96),(17,120),(19,150),(14,186)],1.1),([(33,140),(40,146),(48,146)],1.0),([(31,160),(39,168),(48,166)],.9),([(107,128),(110,156),(113,188)],1.2),([(28,196),(26,204),(27,210)],1.2),([(98,76),(104,90),(105,108)],1.1)):l(P,w)
    f.bl([(47,74),(53,100),(50,132),(51.6,176),(47,213),(43,180),(46,140),(44,104)])
    # pocket, patch, buttons
    s_([(19,150),(35,153),(34,160),(18,157)],'i_teal',.1,False);l([(18,157.6),(26,159.6),(34,160.6)],1.);l([(20,160),(19,174),(33,177),(34,161)],.5);s_([(24,178),(36,180),(35,192),(23,190)],'i_olive',-.05,False)
    for q in range(5):l([(23.4+q*2.8,177.4+q*.3),(23+q*2.8,180+q*.3)],.55,.2,.2)
    for i in range(4):f.rd(45.6-i*.7,100+i*22,1.9,'i_brass',.05)
    # sleeves: one hangs, one hauls the coat open
    s_([(26,69),(16,76),(9,92),(5.4,112),(5,132),(9,143),(20,143),(24,130),(26,112),(31,94),(33,78)],'i_teal',.06);l([(12,98),(20,104),(28,100)],1.);l([(9,114),(17,120),(25,115)],1.1);l([(8,126),(14,130),(22,127)],.8);s_([(4,133),(22,133),(21.6,144),(5.4,144)],'i_teal',.14,False);l([(5,135),(13,136.6),(21,135)],.6)
    s_([(97,69),(107,76),(114,90),(117,106),(113,118),(104,124),(96,121),(94,110),(100,102),(94,88),(90,76)],'i_teal',.06);l([(103,92),(108,98),(116,98)],1.1);l([(100,106),(107,108),(114,104)],1.);s_([(94,108),(101,104),(107,117),(99,123)],'i_teal',.14)
    # hands
    F='i_flesh'
    s_([(92,110),(98,107),(103,113),(101,121),(94,122),(90,117)],F,.05)
    for i in range(4):y=110+i*3.2;s_([(97-i*.2,y),(104,y+.2),(108.4,y+1.7),(108,y+3.6),(103,y+3.4),(96.6,y+3)],F,.1-.03*i)
    s_([(5.6,141),(20,141),(22,150),(20,158),(10,160),(4.6,153)],F,.02)
    for i in range(4):x=6.4+i*3.7;s_([(x-1.6,153),(x+2,153),(x+2.1,161+(i%2)),(x+.6,165-abs(i-1.5)),(x-1.3,161)],F,.06-.03*i)
    s_([(18,144),(22.6,147),(24,154),(21,158.6),(18.4,153)],F,.1);[l([(7+i*3.7,150),(7.6+i*3.7,153.4)],.5) for i in range(4)]
    # the sock, and the one he keeps in it
    s_([(7,158),(19,158),(18,168),(20,182),(17,192),(9,192),(6.4,181),(9,168)],'i_ash',.06);l([(8.6,165),(13,167),(17.6,165)],.8);[l([(8+(i%2),172+i*3.4),(13,173.4+i*3.4),(18,171.6+i*3.4)],.4) for i in range(3)];f.eyeb(13.2,184,3.6,(150,110,40),(.6,-.5))
    # the neck, then the collar up round it
    s_([(50,40),(72,40),(75,58),(76,72),(46,72),(47,58)],'i_flesh',-.35);l([(55,48),(57,60)],.7);l([(68,48),(65,60)],.7)
    s_([(75,72),(88,66),(92,50),(84,42),(76,52),(70,62)],'i_teal',-.06);s_([(47,72),(34,66),(30,50),(38,42),(46,52),(52,62)],'i_teal',.1);l([(35,48),(39,56),(47,64)],.9);l([(87,48),(82,57),(75,65)],.9)
    # neckerchief
    s_([(48,62),(60,66),(73,62),(74,69),(66,76),(61,84),(55,76),(47,69)],'i_rust',.06);l([(52,67),(58,72),(60,80)],.8);l([(69,67),(64,72)],.7)
    # ---------- the head
    f.g=HEAD
    s_([(44,40),(41,41),(40.6,45),(43,49.6),(46,49)],F,-.12);s_([(77,40),(80,41),(80.4,45),(78,49.6),(75,49)],F,.02)
    s_([(45,30),(77,30),(78,42),(76.4,52),(74,61),(69,66.8),(61,68.4),(53,66.8),(48,61),(45.6,52),(44,42)],F,.04)
    # sockets, cheeks and the long broken nose
    for q in(-1,1):s_([(61+q*2.6,40),(61+q*8,37.6),(61+q*13,40),(61+q*13,45),(61+q*8,47.4),(61+q*3.6,45)],F,-.6);s_([(61+q*8,51),(61+q*13.4,48),(61+q*11,57),(61+q*7,60)],F,-.5)
    for q in(-1,1):
        f.eyeb(61+q*7.4,42.6,3.3,(112,120,84),(.7,.3))
        s_([(61+q*3.4,41),(61+q*7,38.4),(61+q*12.4,40.2),(61+q*12.2,43.2),(61+q*8,41.6),(61+q*4,43)],F,-.02);s_([(61+q*3.8,44.2),(61+q*7.4,46),(61+q*11.8,44.4),(61+q*10.4,48.2),(61+q*6.6,49.2)],F,-.04)
        l([(61+q*3.6,42.4),(61+q*7.6,40.6),(61+q*12.2,42.8)],.95,.2,.1);l([(61+q*4,45.4),(61+q*8,47.8),(61+q*11.6,45.6)],.45);l([(61+q*4.8,48.6),(61+q*8,50.4),(61+q*11,48.4)],.35)
        [l([(61+q*13,43+i*1.9),(61+q*(14.8+.2*i),41.8+i*2.6)],.38) for i in range(3)];l([(61+q*4.4,53),(61+q*7.8,56.6),(61+q*8.6,62)],.7);l([(61+q*11.6,52),(61+q*10,57),(61+q*7.4,61)],.5)
        f.bl([(61+q*2.2,39.4),(61+q*6,36.6),(61+q*13.4,38.4),(61+q*13,40.4),(61+q*7,39),(61+q*3,41.4)])
    s_([(58.6,38),(63,38),(65,46),(67.2,52.4),(64.8,55.4),(61,56.4),(57,55.2),(55,52.4),(57.6,46)],F,.18);l([(58,40),(57.4,46),(55.2,52)],.55);l([(63.8,42),(65.2,44.4),(63.4,46)],.5);f.bl([(57,54),(59.4,53.6),(59.6,55.4),(57.8,55.6)]);f.bl([(62.8,53.8),(65,54),(64.4,55.6),(62.6,55.6)])
    [l([(52+i*.6,35.4-i*1.5),(61,36.6-i*1.5),(70-i*.6,35.2-i*1.5)],.4) for i in range(2)]
    # the mouth under a moustache like a dead crow
    f.bl([(54,59.6),(61,58.4),(68,59.6),(66,62),(61,62.8),(56,62)]);[s_([(57+i*2.2,59.4),(58.8+i*2.2,59.4),(58.6+i*2.2,61.4),(57.2+i*2.2,61.4)],'i_bone',-.1,False) for i in()]
    f.lay(('cig',*f.g(68,61.4),*f.g(85,65)))
    f.bl([(61,55.8),(55,56.4),(50,59.6),(47.4,65.4),(46.6,71),(49.6,67),(53.4,62.8),(58,60.8),(61,60.4),(64,60.8),(68.6,62.8),(72.4,67),(75.4,71),(74.6,65.4),(72,59.6),(67,56.4)])
    r=np.random.default_rng(4)
    for _ in range(60):
        x,y=r.uniform(50,72),r.uniform(56,67)
        if abs(x-61)<(68-y)*1.25+1 and abs(x-61)>2:l([(x,y),(x+.15,y+.8)],.26,.2,.1)
    l([(69.4,47.6),(72,52.4),(71,57)],.5);[l([(69.6+i*.6,49.4+i*2.2),(72+i*.4,48.8+i*2.2)],.35) for i in range(4)]
    # the hat
    f.g=HAT
    s_([(43,32),(41.4,20),(43,9),(52,6.4),(61,8.4),(70,6),(79,9),(80.6,20),(79,32),(61,35)],'i_tar',.12);l([(52,8),(56,13),(61,14.4),(67,13),(71,8)],1.2);l([(46,14),(47.6,22),(46,28)],.8);s_([(42.4,24),(61,27.4),(79.8,24),(79.4,31),(61,34.6),(42.8,31)],'i_rust',-.02)
    s_([(13,31),(22,26.4),(40,28.6),(61,31.4),(82,28.6),(100,25.6),(110,29),(102,35),(82,38),(61,39),(40,38.4),(22,36.6)],'i_tar',.16);l([(20,33),(38,35.6),(61,36.4),(84,35),(103,31.6)],.7)
    return f
PLAIN=lambda x,y:(x,y)
SIGN=lambda x,y:((x+(6 if x<52 else -5)*float(np.clip((88-y)/60,0,1)),y) if 0 else (x+(7 if x<52 else -8)*float(np.clip((90-y)/70,0,1)),90-(90-y)*.68 if y<90 else y))
def two():
    """two fingers out: have you one of those going"""
    f=Fig();f.g=SIGN;s_=f.sh;l=f.ln;F='i_mine'
    s_([(30,150),(84,146),(100,236),(14,236)],'i_ash',-.1);s_([(34,138),(80,134),(86,154),(30,158)],'i_ash',.1);l([(33,148),(58,151),(84,146)],1.6);[l([(40+i*13,160),(38+i*15,190),(34+i*18,232)],1.8) for i in range(4)]
    s_([(36,84),(76,80),(82,100),(80,128),(74,142),(42,144),(35,126),(32,102)],F,.02)
    s_([(37,90),(36,60),(33,34),(35,18),(41,16),(45,20),(47,44),(51,84)],F,.06);s_([(55,84),(60,52),(65,28),(68,12),(74,9),(79,13),(78,34),(73,62),(71,86)],F,.06)
    s_([(68,84),(80,82),(88,92),(86,106),(76,110),(66,104)],F,.0);s_([(72,102),(84,102),(88,112),(82,122),(72,122),(67,112)],F,-.05)
    s_([(33,118),(34,104),(46,98),(62,98),(74,104),(76,111),(70,115),(56,112),(48,120),(42,130)],F,.12)
    for P,w in(([(36,62),(41,60),(46.6,62)],1.1),([(34.4,40),(40,38.6),(45.6,40)],1.),([(62,54),(68,54),(74.6,58)],1.1),([(66,33),(72,33),(77.6,36)],1.),([(50,86),(53,96),(52,99)],1.4),([(72,97),(79,94),(86,97)],1.),([(74,113),(80,111),(87,113)],1.),([(46,126),(56,130),(68,128)],1.1),([(66,107),(70,108),(73,107)],.8)):l(P,w)
    s_([(36,20),(38,16.6),(41.6,17),(42,22),(39,24)],'i_bone',-.1);s_([(71,12),(74.6,10),(77.6,13),(77,18),(73,17)],'i_bone',-.1);s_([(70,105),(75.4,107),(75,111),(70.6,113)],'i_bone',-.1)
    l([(40,88),(58,140)],1.);[l([(38.4+i*3.6,90.6+i*9),(44+i*3.6,88+i*9)],1.) for i in range(6)];return f
def strike():
    """thumb and finger, and a match between them"""
    f=Fig();f.g=PLAIN;s_=f.sh;l=f.ln;F='i_mine'
    s_([(56,176),(108,160),(120,196),(120,236),(50,236)],'i_ash',-.1);s_([(52,160),(100,144),(108,166),(58,184)],'i_ash',.1);l([(56,172),(82,166),(106,156)],1.6);[l([(66+i*14,184),(66+i*15,206),(64+i*17,234)],1.8) for i in range(3)]
    s_([(60,112),(86,104),(100,120),(104,146),(92,160),(66,168),(54,150)],F,.02);s_([(78,104),(94,106),(104,120),(100,132),(84,130)],F,.0);s_([(80,122),(98,124),(106,136),(100,148),(84,146)],F,-.05);s_([(80,138),(96,142),(100,152),(92,160),(78,156)],F,-.1)
    s_([(41,92),(46.6,90),(50.6,96),(86,150),(81,152)],'i_brass',.2,False)
    s_([(86,112),(72,102),(58,98),(48,102),(46,109),(54,112),(68,116),(80,126)],F,.08);s_([(66,152),(56,138),(46,124),(46,114),(53,110),(62,116),(72,130),(80,146)],F,.12)
    for P,w in(([(70,101.6),(68,108),(67,115)],1.),([(82,109),(79,117)],1.),([(58,136),(66,132),(71,129)],1.1),([(88,120),(96,118),(103,122)],1.),([(88,136),(96,135),(104,138)],1.),([(72,150),(80,156),(82,164)],1.3)):l(P,w)
    s_([(47,102),(52,99.6),(56,102),(53,107.6),(47.6,107)],'i_bone',-.1);s_([(46.6,116),(51.6,112.6),(55.4,117),(51,123),(47,121)],'i_bone',-.1);f.bl([(39,88),(45,86),(49,92),(44,96.6),(39.6,94)]);return f
R0=dict(R)
def draw(f,sm=True,pose=None):
    if pose is not None:
        g=np.random.default_rng(pose*7+1)
        for k in R:R[k]=np.roll(R0[k],(int(g.integers(T)),int(g.integers(W))),(0,1))
    s.STATE.update(ward=1.,wear=1.,prop=0);im,al=s.light(f,sm);return np.dstack([np.clip(im,0,255),al*255]).astype('u1')
if __name__=='__main__':
    O='../../img/ink/';os.makedirs(O,exist_ok=True);h=int(236*K)
    fr=[draw(dealer(st)) for st in((1,-1,0) if len(sys.argv)<3 else (0,))]
    if len(fr)==3:
        o=Image.new('RGBA',(1200,787));[o.paste(Image.fromarray(a).resize((400,787),Image.LANCZOS),(i*400,0)) for i,a in enumerate(fr)];o.save(O+'dealer.webp',quality=84,method=6,alpha_quality=90)
    Image.fromarray(fr[-1]).save('/tmp/dealer.png')
    if len(sys.argv)<3:
        a=fr[-1];Image.fromarray(a[int(1*K):int(85*K),int(17*K):int(103*K)]).save(O+'dealer-face.webp',quality=88,method=6,alpha_quality=90)
        for n,q in(('two',two),('strike',strike)):Image.fromarray(draw(q(),False)).crop((0,0,int(120*K),int(200*K))).resize((600,1000),Image.LANCZOS).save(O+n+'.webp',quality=84,method=6,alpha_quality=90)
