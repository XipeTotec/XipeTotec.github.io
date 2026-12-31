"""Close-ups for the talk window: the same bodies as horror.py, lit in the round. Run: python3 portrait.py [id ...]
Writes img/face/<id>.webp, 860 by 840, see-through behind. Everyone takes about ten minutes.
With SPARE_FULL=1 SPARE_K=5 it paints whole bodies for the street instead, to img/spare/<id>.webp."""
import os,sys
os.environ.setdefault('SPARE_K','10')
import numpy as np
from multiprocessing import Pool
from PIL import Image,ImageDraw as PD
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter as gf,binary_dilation
import gaunt as g,ember as em,horror as h
from gaunt import K,W,H,RAMP
T=(236 if os.environ.get('SPARE_FULL') else 118)*K                                      # only the top of them is worked on
BOX=(17,1,103,85)                            # what is kept, in units
WET={'gore','sick','violet','eye'};METAL={'steel','gold'};FLESH={'skin','face','pink'};HARD={'bone','tooth','chalk','bonec','pale','wood','hide','felt'}
Y,X=np.mgrid[:T,:W]/K
def noise(seed,sx,sy):
    n=gf(np.random.default_rng(seed).normal(0,1,(T,W)),(sy*K,sx*K));return n/(n.std()+1e-9)
N={k:noise(*a) for k,a in dict(fold=(8,1.7,15),fold2=(9,3.2,5),pore=(1,.16,.16),skin=(2,.7,.5),blot=(3,3.4,3),wr=(4,2.6,.22),fibre=(5,.12,1.4),grain=(6,.12,.12),lump=(7,1.1,1.1)).items()}
WEAVE=np.sin((X+Y)*5.2)*np.sin((X-Y)*5.2)
# ---------- a better face, and eyes and mouths that are not made of squares
def eye(f,x,y,r,ac,iris=(196,40,30),look=(0,0)):f.hi.append(('eye',x,y,r,iris,look))
def mouth(f,x,y,w,hh,ac,tongue=True):
    f.part((x-w,y-hh,x+w,y+hh),'gore',ell=True,bias=.1);f.part((x-w+1.6,y-hh+1.6,x+w-1.6,y+hh-1.6),'black',ell=True,bias=-1.2)
    if tongue:f.part((x-w*.5,y+hh*.1,x+w*.5,y+hh*1.0-1.2),'gore',ell=True,bias=.2)
    n=max(3,int(w*2/3.4))
    for i in range(n):
        q=(-w+2)+(2*w-4)*(i+.5)/n;e=(hh-1)*np.sqrt(max(0,1-(q/w)**2));L=min(6,e*.85);b=(w-2)/n*.92
        for sd,k in((-1,0),(1,.5)):
            if L>1:f.part([(x+q-b,y+sd*e),(x+q-b*.5,y+sd*(e-L*.6)),(x+q+(i%3-1)*.4,y+sd*(e-L)),(x+q+b*.5,y+sd*(e-L*.6)),(x+q+b,y+sd*e)],'tooth',bias=.05)
def head(f,x=60,y=22,ramp='skin',eye=(210,214,200),cig=True,mouth=1,brow=2):
    # nobody has quite the same skull: broad or narrow, long in the jaw, heavy in the nose
    R=np.random.default_rng(FACE['seed']+int(x*3+y));bw,jw,jl,nl,nw,tilt,age=[R.uniform(*q) for q in((.93,1.1),(.78,1.22),(-1.6,3.4),(-1.2,2.2),(.8,1.5),(-.5,.5),(.3,1.25))]
    def V(a,b,nose=0):
        t=np.clip((b-17)/15,0,1);k=bw*(1-t)+jw*t if b<36 else 1;q=b+(jl*np.clip((b-22)/10,0,1) if b<36 else 0)
        if nose:a*=nw;q+=nl*np.clip((b-14)/8,0,1)
        return x+a*k+tilt*np.clip((30-b)/30,0,1),y+q
    P=lambda p,r=ramp,nose=0,**k:f.part([V(a,b,nose) for a,b in p],r,**k);O=lambda a,b,c,d,r=ramp,nose=0,**k:f.part((*V(a,b,nose),*V(c,d,nose)),r,ell=True,**k)
    s0=(int(abs(x)*7+abs(y)*3)+len(f.L))%7
    P([(-5,30),(5,30),(6.4,43),(-6.4,43)],bias=-.32)
    for k in(-3.4,-.6,2.6):P([(k-.5,32),(k+.6,32),(k*1.35+.8,43),(k*1.35-.5,43)],bias=-.05)
    for sd in(-1,1):P([(sd*8.6,14.6),(sd*11.2,13),(sd*12,16),(sd*10.9,20.4),(sd*9.2,21.6),(sd*8.2,18)],bias=-.2);O(sd*10.3-.9,15,sd*10.3+.9,19.4,bias=-.75)
    P([(-9,4),(-5.4,-.3),(0,-1),(5.4,-.3),(9,4),(10,11),(9.7,17),(8,25),(5,31.6),(2.6,34.4),(-2.6,34.4),(-5,31.6),(-8,25),(-9.7,17),(-10,11)])
    # temples, brow, sockets
    for sd in(-1,1):
        P([(sd*8.8,7),(sd*6.8,9),(sd*7.6,13),(sd*9.6,13)],bias=-.34)
        P([(sd*.9,13.6),(sd*4,12.2),(sd*8.2,13),(sd*9,16),(sd*7.4,20),(sd*3.6,20.2),(sd*1.5,17.4)],bias=-.86)
        P([(sd*9.4,18),(sd*6.6,19.8),(sd*3.8,22),(sd*6.6,22.7),(sd*9,21)],bias=.2)
        P([(sd*4.6,22.4),(sd*8.2,21.8),(sd*7,27),(sd*4.4,31),(sd*3.5,27)],bias=-.5)
        P([(sd*2.6,20.6),(sd*3.3,21),(sd*5.4,26.4),(sd*4.9,29),(sd*4.2,26.4)],bias=-.42*age)
    P([(-9.2,10),(-5.6,9.2),(-1.4,11.2),(0,12),(1.4,11.2),(5.6,9.2),(9.2,10),(9.2,12.8),(5.2,13),(1.2,14.4),(-1.2,14.4),(-5.2,13),(-9.2,12.8)],bias=.1)
    for q,w in((3.4,5.4),(5.6,6.4),(7.6,5.6)):P([(-w,q+.5),(-w*.3,q-.1),(w*.4,q+.2),(w,q+.7),(w*.4,q+.75),(-w*.3,q+.5)],bias=-.3*age)
    P([(-.5,8.6),(.1,8.6),(.3,12),(-.4,12)],bias=-.4)
    if eye:
        for sd in(-1,1):
            f.lay(('eye',x+sd*4.9,y+16.1,2.45,(118,128,112),(-.25,.1)))
            P([(sd*4.9-3.2,16.2),(sd*4.9-1.8,13.8),(sd*4.9+1.6,13.8),(sd*4.9+3.2,16),(sd*4.9+1.7,15),(sd*4.9-1.6,15)],bias=.02)
            P([(sd*4.9-3.1,16.4),(sd*4.9-1.5,17.9),(sd*4.9+1.5,17.9),(sd*4.9+3.1,16.4),(sd*4.9+1.9,19.2),(sd*4.9-1.9,19.2)],bias=-.12)
            P([(sd*4.9-2.6,19.6),(sd*4.9,20.3),(sd*4.9+2.6,19.4),(sd*4.9,20.9)],bias=-.35)
    P([(-1.2,12.4),(1.2,12.4),(2,18),(3.2,21.4),(1.9,23.2),(0,23.8),(-1.9,23.2),(-3.2,21.4),(-2,18)],nose=1,bias=.16)
    for sd in(-1,1):O(sd*1.75-.75,22,sd*1.75+.65,23.2,'black',nose=1,bias=-1)
    if mouth:
        P([(-5.2,27.2),(-2,25.6),(0,26.1),(2,25.6),(5.2,27.2),(2.4,29.6),(-2.4,29.6)],bias=-.24);P([(-4.6,27.2),(0,26.5),(4.6,27.2),(2.2,28.7),(-2.2,28.7)],'black',bias=-1.2)
        for k in range(6):
            q=-3.2+k*1.28;L=1.1+(k*5+s0)%3*.22
            if R.random()<.82:P([(q-.56,26.7),(q+.56,26.7),(q+.44,26.7+L),(q-.4,26.75+L)],'tooth',bias=-.05)
        P([(-2.4,30.4),(2.4,30.4),(1.4,31.2),(-1.4,31.2)],bias=-.35)
    if cig:f.lay(('cig',*V(3.4,27.6),V(3.4,27.6)[0]+11.4,V(3.4,27.6)[1]+2.4))
TINT=np.array([(1,1,1),(.86,.9,.82),(1.06,.94,.88),(.92,.94,1.02),(.74,.7,.66),(1.05,1,.84),(.84,.92,.74)])
FACE={'seed':0,'tint':TINT[0]}
g.head=head;h.eye=eye;h.mouth=mouth
FULL=bool(os.environ.get('SPARE_FULL'))
class Slim(list):
    # a body can be a hundred layers, so each is kept small
    def append(s,l):super().append((l[0],l[1].astype('f2'),l[2]))
class Fig(g.Fig):
    def __init__(s):super().__init__();s.L=Slim();s.hi=[];s.mid=[]
    def part(s,p,ramp,ell=False,bias=0,**k):
        # a hand was only ever a ball. Up close it wants fingers
        if ell and ramp in FLESH and len(p)==4 and 7<p[2]-p[0]<15 and 7<p[3]-p[1]<17 and p[1]>54:
            x,y,w,hh=(p[0]+p[2])/2,p[1],(p[2]-p[0])/2,p[3]-p[1];o=1 if x<60 else -1;q=lambda pts,b:super(Fig,s).part([(x+a*w*o,y+c*hh) for a,c in pts],ramp,bias=bias+b,**k)
            q([(-.5,-.12),(.5,-.12),(.66,.2),(.62,.56),(-.6,.56),(-.68,.2)],0)
            for i,(a,L) in enumerate(((-.5,1.05),(-.17,1.2),(.16,1.16),(.48,1.0))):q([(a-.17,.42),(a+.17,.42),(a+.17,.78),(a+.1,L),(a-.08,L),(a-.18,.8)],.04-.05*i);q([(a-.08,L-.13),(a+.09,L-.13),(a+.08,L),(a-.07,L)],.3)
            q([(.5,.02),(.84,.16),(.98,.5),(.9,.78),(.72,.74),(.7,.5),(.48,.36)],.1);return
        super().part(p,ramp,ell=ell,bias=bias,**k)
    def lay(s,op):s.mid.append((len(s.L),op))
for m in(g,em,h):m.Fig=Fig
_circ=h.circ
def circ(f,cs,ramp,*a,**k):
    if len(cs)==1 and ramp in FLESH and 3.5<cs[0][2]<8 and abs(cs[0][0]-60)>27 and isinstance(f,Fig):
        x,y,r=cs[0];n=len(f.L);f.part((x-r,60,x+r,60+r*2.2),ramp,ell=True)
        # made below the waist, then set where it belongs, and turned up if it is an arm that is held up
        t=int((60-(y-r))*K)
        for i in range(n,len(f.L)):
            m,sh,rn=f.L[i]
            if y<54:p=int((60+r*1.1)*K);m=np.roll(m[::-1],2*p-H+1,0);sh=np.roll(sh[::-1],2*p-H+1,0);
            f.L[i]=(np.roll(m,-t,0),np.roll(sh,-t,0),rn)
        return
    return _circ(f,cs,ramp,*a,**k)
h.circ=circ;h.build.__globals__['circ']=circ
h.build.__globals__.update(Fig=Fig,eye=eye,mouth=mouth)
_add=h.addhead
def addhead(f,x,y,cut=0):
    q=Fig();head(q,int(x),int(y),ramp='face',cig=False,eye=(255,250,230));n=len(f.L)
    for k,op in q.mid:f.mid.append((n+k,op))
    for m,sh,rn in q.L:f.L.append((m,sh+.08,rn))
h.addhead=addhead
# ---------- light
def sphere(im,al,x,y,r,iris,look):
    d=np.hypot(X-x,Y-y);m=np.clip((r-d)*K+.5,0,1);z=np.sqrt(np.clip(1-(d/r)**2,0,1));nx,ny=(X-x)/r,(Y-y)/r;lam=np.clip(-nx*.5-ny*.6+z*.62,0,1)
    c=np.array((222,212,186.))*(.2+.86*lam[...,None]);v=np.clip(d/r-.45,0,1)*(np.abs(np.sin(np.arctan2(ny,nx)*7+N['lump']*.9))<.13);c=c*(1-v[...,None]*1.1)+np.array((150,24,20.))*v[...,None]*1.1
    c*=(1-.5*np.clip(d/r-.72,0,1)*2.2)[...,None]
    k=r*(.56 if r>3 else .6);lx,ly=x+look[0]*(1 if r>3 else 1),y+look[1];e=np.hypot(X-lx,Y-ly);a=np.arctan2(Y-ly,X-lx);ir=np.array(iris,float);s=.62+.5*np.clip(np.sin(a*23+N['skin'])*.5+.5,0,1)-.35*(e/k>.82);q=np.clip((k-e)*K+.5,0,1)[...,None];c=c*(1-q)+ir*s[...,None]*(.45+.75*(ly+k-Y+k)[...,None]*0+.55)*q
    p=np.clip((k*.46-e)*K+.5,0,1)[...,None];c=c*(1-p)+np.array((5,4,6.))*p
    gl=np.exp(-((X-(x-r*.32))**2+(Y-(y-r*.38))**2)/(r*.15)**2)+.35*np.exp(-((X-(x+r*.36))**2+(Y-(y+r*.34))**2)/(r*.2)**2);c+=255*np.clip(gl,0,1)[...,None]
    sh=np.clip(1-np.abs(d-r)/(r*.22+.3),0,1)*(d>=r)*.55;im*=(1-sh*(al>0))[...,None]
    im[:]=im*(1-m[...,None])+np.clip(c,0,255)*m[...,None];np.maximum(al,m,out=al)
def cig(im,al,x0,y0,x1,y1):
    L=np.hypot(x1-x0,y1-y0);u=((X-x0)*(x1-x0)+(Y-y0)*(y1-y0))/L;v=((Y-y0)*(x1-x0)-(X-x0)*(y1-y0))/L;r=.95;m=np.clip((r-np.abs(v))*K,0,1)*np.clip(u*K,0,1)*np.clip((L-u)*K,0,1);b=np.sqrt(np.clip(1-((v+.25)/1.25)**2,0,1))
    c=np.where((u<3.4)[...,None],(196,132,58),(236,228,210)).astype(float)*(.3+.8*b)[...,None];co=np.clip((u-(L-1.5+N['skin']*.18))*4,0,1)[...,None];c=c*(1-co)+(np.array((255,110,34.))*(.8+.35*N['lump'])[...,None])*co;im[:]=im*(1-m[...,None])+np.clip(c,0,255)*m[...,None];np.maximum(al,m,out=al)
def body(a):
    """the whole of them, for the street: step, step, stand. 400 by 787 a frame"""
    i,(id,sp,sm,M)=a;d='../../img/spare/'+id+'.webp';o3=Image.new('RGBA',(1200,787))
    for n in range(3):
        c=np.random.default_rng(i*7+5);FACE.update(seed=i*31,tint=TINT[c.integers(7)]);q=(sp.split('|')+['1','1'])[:8]
        if h.WHAT[id]!='-':q[2]='-'
        f=h.build('|'.join(q),sm,1-2*n if n<2 else 0,M);f.M=M;sculpt.dress(i);im,al=sculpt.light(f,sm);im=im+(im-gf(im,(K*.35,K*.35,0)))*.35;w=np.clip((Y-60)/170,0,1);im*=(1.04-.34*w)[...,None];g_=(np.clip((Y-192)/40,0,1)*np.clip(N['blot']*.5+.5+N['skin']*.2,0,1)*.6)[...,None];im=im*(1-g_)+np.array((50,42,34))*(.7+.2*N['skin'])[...,None]*g_
        o=np.zeros((H,W,4),np.uint8);o[:T,:,:3]=np.clip(im,0,255);o[:T,:,3]=al*255;o=sculpt.pose(h.cut(o,f,i),i);o3.paste(Image.fromarray(o).resize((400,787),Image.LANCZOS),(n*400,0))
    o3.save(d,quality=74,method=6,alpha_quality=80);return id,os.path.getsize(d)
def face(a):
    i,(id,sp,sm,M)=a;q=(sp.split('|')+['1','1'])[:8]
    if h.WHAT[id]!='-':q[2]='-'
    c=np.random.default_rng(i*7+5);FACE.update(seed=i*31,tint=TINT[c.integers(7)])
    f=h.build('|'.join(q),sm,0,M);f.M=M;sculpt.dress(i);im,al=sculpt.light(f,sm)
    im*=(1-.4*np.clip((Y-46)/44,0,1))[...,None]*(1-.15*np.clip((X-66)/40,0,1))[...,None];im=im+(im-gf(im,(K*.3,K*.3,0)))*.35
    o=np.zeros((H,W,4),np.uint8);o[:T,:,:3]=np.clip(im,0,255);o[:T,:,3]=al*255;o=sculpt.pose(h.cut(o,f,i),i)
    x0,y0,x1,y1=[v*K for v in BOX];p=Image.fromarray(o[y0:y1,x0:x1]);d='../../img/face/';p.save(d+id+'.webp',quality=76,method=6,alpha_quality=80);return id,os.path.getsize(d+id+'.webp')
if __name__=='__main__':
    sys.modules['portrait']=sys.modules['__main__'];import sculpt
    os.makedirs('../../img/face',exist_ok=True);L=[x for x in enumerate(h.load()) if not sys.argv[1:] or x[1][0] in sys.argv[1:]]
    with Pool(int(os.environ.get('JOBS',1)),maxtasksperchild=6) as p:
        t=0
        for id,n in p.imap_unordered(body if FULL else face,L):t+=n;print(id,n//1024,flush=True)
    print(len(L),'faces',t//1024,'KB')
