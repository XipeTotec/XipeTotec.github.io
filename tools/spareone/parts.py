"""Your hand, your body and the icons, drawn like the strangers. Run after horror.py: python3 parts.py (writes img/spare-hand.png, spare-body.png, spare-icons.png)."""
import numpy as np
from PIL import Image
import horror as h
from horror import Fig,RAMP,K,W,H,BY,circ,tentacle,eye,pm,block,INK,BONE
hx=h.hx6;T=np.tile(BY,(H//4+1,W//4+1))[:H,:W];OUT='../../img/'
RAMP['cold']=hx('10161a 26342e 45594c 6e8876 a4bca4');RAMP['hot']=hx('1a1008 4a3a1c 80703c c09c54 ffdc98');RAMP['bonec']=hx('1c1a18 46423a 7c7664 b0a88e dcd4b8');RAMP['boneh']=hx('2a1808 6a4c24 b08848 e8c480 fff0c8');RAMP['rag']=hx('08090c 14171c 242930 3a424b 5e6c76');RAMP['raghot']=hx('0c0806 1e1610 3a281c 644428 a87444');RAMP['nail']=hx('2a261c 5c543e 948a66 c8be94 f0e8c4');RAMP['pale']=hx('241a18 5a4440 8c6e62 bc9c8a e4ccb8')
def new():f=Fig();f.acc=[];return f
def paint(f,rim=True):
    o=np.zeros((H,W,4),np.uint8);own=np.full((H,W),-1)
    for i,(m,sh,rn) in enumerate(f.L):
        e=np.zeros_like(m)
        for a in range(-2,3):
            for b in range(-2,3):
                if a*a+b*b<5:e|=np.roll(m,(a,b),(0,1))
        o[e&~m]=(5,5,7,255);r=np.array(RAMP[rn]);q=np.clip(sh*4.2+(T-.5)*.8-.2,0,4).round().astype(int);o[m]=np.concatenate([r[q[m]].astype(np.uint8),np.full((m.sum(),1),255,np.uint8)],1);own[m]=i
        for x,y,c,n in f.acc:
            if n==i+1:
                for a,b in block(x,y):o[b,a]=(*c,255)
    return Image.fromarray(o)
class C:
    """a small drawing with its own origin and scale"""
    def __init__(s,ox,oy,k):s.f=new();s.o=(ox,oy);s.k=k
    def P(s,x,y):return((x+s.o[0])*s.k,(y+s.o[1])*s.k)
    def poly(s,p,r,**k):s.f.part([s.P(*q) for q in p],r,**k)
    def caps(s,pts,r,**k):
        cs=[]
        for(x0,y0,a),(x1,y1,b) in zip(pts,pts[1:]):
            n=int(np.hypot(x1-x0,y1-y0)*s.k*2)+2
            for t in np.linspace(0,1,n):cs.append((*s.P(x0+(x1-x0)*t,y0+(y1-y0)*t),(a+(b-a)*t)*s.k))
        circ(s.f,cs,r,**k)
    def dot(s,pts,c):s.f.acc+=[(*s.P(x,y),c,len(s.f.L)) for x,y in pts]
    def ln(s,a,b,c,w=.5):
        n=int(np.hypot(b[0]-a[0],b[1]-a[1])*s.k*2)+1
        s.dot([(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t+d) for t in np.linspace(0,1,n) for d in np.arange(0,w,.5/s.k*1.0)],c)
    def eye(s,x,y,r,iris=(196,40,30),look=(0,0)):
        n0=len(s.f.L);a=[];X,Y=s.P(x,y);eye(s.f,X,Y,r*s.k,lambda p,c:a.append((p,c)),iris,(look[0]*s.k,look[1]*s.k));s.f.acc+=[(u,v,c,len(s.f.L)) for p,c in a for u,v in p]
    def tent(s,x,y,dx,dy,n,r,ramp,ph=0,amp=2,suck=None):
        X,Y=s.P(x,y);f=s.f;keep=f.acc;f.acc=[];tentacle(f,X,Y,dx*s.k,dy*s.k,n,r*s.k,ramp,ph,amp*s.k,suck);f.acc=keep+[(a,b,c,len(f.L)) for a,b,c in f.acc]
    def stitch(s,a,b,n,c=(206,186,140),L=1.6):
        s.ln(a,b,(20,16,14),.6);dx,dy=b[0]-a[0],b[1]-a[1];q=np.hypot(dx,dy)
        for t in np.linspace(.06,.94,n):x,y=a[0]+dx*t,a[1]+dy*t;s.ln((x-dy/q*L,y+dx/q*L),(x+dy/q*L,y-dx/q*L),c,.5)
    def crop(s,w,h_):return paint(s.f).crop((0,0,int(w*s.k*K),int(h_*s.k*K)))
POW='eat move two swap salt undo slip gill see heart purse lung charm first start'.split()
# ---------------- the hand. Units as in hands(): the cigarette's end is near 0,2 and the sleeve runs off low right
HB=(50,70);HC=lambda:C(8,14,2)
def hand(hot,bone,front):
    c=HC();S=('boneh' if hot else 'bonec') if bone else ('hot' if hot else 'cold');R='raghot' if hot else 'rag';st=(230,196,130) if hot else (170,160,128)
    if not front:
        c.poly([(8,24),(14,18),(30,14),(38,17),(46,26),(46,60),(13,60),(7,38)],R)
        for i in range(8):c.poly([(8+i*3.6,18+abs(i-5)*.5),(11.4+i*3.6,17+abs(i-5)*.4),(9.4+i*3.4,25+i*13%6)],R,bias=.12)
        c.ln((16,30),(22,56),(10,10,12),.7);c.ln((31,24),(34,58),(10,10,12),.7);c.stitch((24,26),(29,52),7,st)
        if bone:
            c.caps([(20,24,3.4),(25,16,3)],S);c.caps([(26,24,2.6),(29,17,2.4)],S,bias=-.1);circ(c.f,[(*c.P(x,y),r*2) for x,y,r in((20,12,3.6),(25,13,3.4),(29,16,3),(22,16,3.2))],S,bias=-.1)
            for a,b in(((19,11),(9,1)),((21,10),(13,4)),((24,11),(15,9)),((26,14),(16,14))):c.caps([(*a,1.5),((a[0]+b[0])/2,(a[1]+b[1])/2,1.1),(*b,1.9)],S)
            c.caps([(15,9,1.7),(8,11,1.3),(6,13,1.6),(10,15,1.2)],S,bias=-.08);c.caps([(16,14,1.6),(10,16,1.2),(9,18,1.4),(13,19,1.1)],S,bias=-.16)
            return c
        c.caps([(24,26,5.6),(26,17,5.4)],S,bias=-.22);c.poly([(6,5),(10,-1.5),(17,-3),(25,0),(32,8),(33,17),(27,22),(15,22),(7,16)],S,bias=-.04)
        for a,b in(((27,16),(11,1)),((28,17),(14,6)),((28,19),(14,12))):c.ln(a,b,tuple(RAMP[S][1]),.5)
        c.caps([(13,10,3),(7,11.5,2.7),(5.4,14,2.5),(9,16,2.3)],S,bias=-.1);c.caps([(15,15.5,2.7),(9.6,17,2.4),(8.4,19.4,2.2),(12,20.6,2)],S,bias=-.18)
        for x,y in((9.6,.6),(12.4,6),(13.4,11)):circ(c.f,[(*c.P(x,y),3.6)],S,bias=.12)
        c.stitch((17,-2),(27,20),9,st);c.stitch((19,20.4),(32,13),6,st,1.4)
    else:
        if bone:
            for p in(((10,1,1.9),(5,-1.6,1.2),(3.6,-2,1.7),(-1,-.6,1.1),(-2.2,0,1.4),(-4.4,1.4,.7)),((13,5,1.9),(8,5,1.2),(6,5.2,1.6),(1,6,1.1),(0,6.2,1.4),(-2.4,6.2,.7))):c.caps(p,S,bias=.06)
            return c
        c.caps([(14,20,3.4),(8,16.4,3),(3.4,11,2.6),(1.6,7.6,2.2)],S,bias=-.06);c.poly([(.2,7.6),(1.4,5.6),(3,6.6),(2.4,9)],'nail')
        c.caps([(14,5.6,3.2),(7,4.8,2.9),(1.6,5.6,2.5),(-1.6,6.2,2)],S,bias=.02);c.poly([(-3.8,6),(-2.4,4.6),(-.4,5.2),(-1.6,7.2)],'nail')
        c.caps([(11,1,3.3),(5,-1.6,3),(.4,-1.2,2.5),(-2.6,.4,2)],S,bias=.1);c.poly([(-5,.6),(-3.4,-1.4),(-1.4,-.8),(-2.4,1.6)],'nail')
        for x,y in((4.6,-3.6),(5.6,-3.4),(6.6,3),(1,-3)):c.ln((x,y),(x+.8,y+2.4),tuple(RAMP[S][1]),.5)
        c.stitch((7.4,-3.6),(7.8,1.4),3,st,1.1)
    return c
def hpow(p):
    c=HC()
    if p=='eat':
        circ(c.f,[(*c.P(6,4),12),(*c.P(9,8),13)],'gore',bias=.05,n=3);c.poly([(8,9),(-1,6),(-8,-1),(-9,-9),(-5,-5),(1,1),(8,2)],'gore',bias=.12);c.poly([(8,3),(3,-3),(1,-11),(6,-13),(5,-6),(12,1)],'gore',bias=.2)
        for i in range(4):c.dot([(-6+i*2.4,-4.4+i*2),(2.6+i*1.2,-9+i*3)],BONE)
        [c.dot([(5+i*1.7,8+i%2)],(240,170,150)) for i in range(4)]
    if p=='gill':
        for i in range(4):c.poly([(13+i*4,3+i),(15.4+i*4,3+i),(17+i*4,13+i),(14.6+i*4,14+i),(13.4+i*4,9+i)],'gore',bias=.05)
        circ(c.f,[(*c.P(8+i*5,18-abs(i-2)),2.4) for i in range(5)],'sick',bias=.15)
    if p=='slip':c.tent(30,20,-24,-2,22,3,'sick',1,3,(210,244,170));c.tent(33,26,-20,9,18,2.2,'sick',3,3)
    if p=='see':circ(c.f,[(*c.P(18,8),13.4)],'pale',bias=-.3);c.eye(18,8,5.2,(120,70,190))
    if p=='heart':
        for a,b in(((33,20),(9,3)),((26,16),(12,12)),((22,12),(20,-2))):c.caps([(*a,1.1),((a[0]+b[0])/2+1,(a[1]+b[1])/2-1.4,.9),(*b,.6)],'gore',bias=.2)
        circ(c.f,[(*c.P(24,11),8),(*c.P(27.4,9.6),7),(*c.P(26,14),6)],'clothr',bias=.12,n=2);c.dot([(22.6,9),(23,9),(22.6,9.5)],(255,200,180))
    if p=='lung':
        circ(c.f,[(*c.P(28,12),11),(*c.P(25,17),9)],'gore',n=5);[c.ln((23.6+i*2.6,8+i),(24.4+i*2.6,19-i),(70,18,20),.8) for i in range(4)]
    if p=='salt':
        for x,y,q in((9.6,.6,1.9),(12.4,6,1.8),(13.4,11,1.7),(14,16,1.5)):c.caps([(x,y,q),(x+5,y+1.4,q*.6),(x+9,y+3,q)],'tooth',bias=.02)
    if p=='undo':
        c.poly([(15,2),(22,0),(29,4),(31,11),(27,17),(20,18),(15,12)],'pale',bias=.02)
        for x in(20,26):c.eye(x,7.4,1.9,(60,90,60))
        c.poly([(19,12),(27,11.4),(26,15),(20.4,15.4)],'gore',bias=-.2);[c.ln((20+i*1.5,12),(20+i*1.5,13.4),BONE,.8) for i in range(5)]
    if p=='first':c.poly([(16,1),(22,1),(20,-8),(13,-14),(16,-6)],'tooth');[c.ln((16.4+i*.4,-1-i*2.6),(20.6-i*.4,-1.4-i*2.6),(120,104,70),.5) for i in range(4)]
    if p=='start':
        for x,y,q,r in((23,5,4.4,'gore'),(31,12,3.8,'violet'),(17,17,3.2,'pink')):circ(c.f,[(*c.P(x+q*.62*np.cos(a),y+q*.62*np.sin(a)),q) for a in np.linspace(0,5.1,6)],r,bias=.12);circ(c.f,[(*c.P(x,y),q*.7)],'gold',bias=.3)
        c.tent(30,20,-16,4,14,.8,'sick',2,2)
    if p in('purse','charm','swap'):
        c.poly([(16,22),(24,18),(34,20),(38,28),(35,40),(27,46),(19,42),(14,32)],'pale',bias=.02)
        for x in(21,30):c.eye(x,28,2,(90,70,40))
        c.poly([(20,35),(27,37.4),(34,34),(31,40),(27,42),(23,40)],'gore',bias=-.4);[c.ln((21.6+i*1.7,35.8+(i<4)*i*.4+(i>=4)*(6-i)*.3),(21.6+i*1.7,38),BONE,1) for i in range(7)]
        if p=='purse':c.poly([(18,20),(33,17),(37,24),(16,28)],'hide',bias=.1);circ(c.f,[(*c.P(26,22),4)],'gold',bias=.3)
        if p=='swap':c.stitch((27,18),(26,34),5)
    if p=='move':
        for i in range(4):c.caps([(12+i*6,20+i*2,1.7),(4+i*7,30+i,1.3),(2+i*8,46,.7)],'black',bias=.5)
    if p=='two':
        c.caps([(46,50,4.4),(40,36,4),(35,27,3.4)],'pale',bias=-.05);[c.caps([(35-i*.4,24+i*2.4,1.9),(28-i*.4,23+i*2.6,1.7),(24+i*.8,25+i*2.4,1.3)],'pale',bias=.08-.05*i) for i in range(4)]
    return c
def sheet(items,w,hh,cols,name,colors=128):
    im=[c.crop(w,hh) for c in items];a,b=im[0].size;o=Image.new('RGBA',(cols*a,-(-len(im)//cols)*b))
    for i,x in enumerate(im):o.paste(x,(i%cols*a,i//cols*b))
    o.quantize(colors,method=2,dither=0).save(OUT+name,optimize=True);import os;print(name,o.size,(a,b),len(im),os.path.getsize(OUT+name)//1024,'KB');return o
# ---------------- the body, 60 by 92 with room for horns and spare arms
BB=(76,102);BC=lambda:C(9,10,1.5)
def body(p):
    c=BC();S='cold';st=(206,186,140)
    if p=='shadow':
        c.poly([(-2,89),(20,86),(48,86),(56,89),(40,91.5),(8,91.5)],'black',bias=-.6)
    if p=='base':
        c.caps([(23,58,5),(23,72,4.4),(22,84,4)],'rag');c.poly([(13,89),(14,83),(24,82),(28,85),(28,89)],'hide',bias=-.2);c.ln((23,60),(23,80),(10,10,12),.6)
        c.poly([(45,30),(51,34),(53,48),(51,60),(45,60),(43,44)],'rag',bias=-.06);circ(c.f,[(*c.P(48,62),5.4),(*c.P(48.6,66),4)],S,bias=-.1);[c.caps([(46+i*1.8,66,1),(45.6+i*2,71-abs(i-1),.8)],S) for i in range(3)]
        c.poly([(13,30),(18,26),(42,26),(48,31),(47,48),(49,64),(12,64),(14,48)],'rag');[c.poly([(12+i*5.2,62),(17+i*5.2,62),(14+i*5.2,66+i*5%5)],'rag',bias=.1) for i in range(7)]
        c.poly([(24,26),(36,26),(32,38),(28,38)],S,bias=-.25);c.stitch((30,27),(30,60),10,st,2.4);c.ln((17,34),(20,58),(10,11,14),.7);c.ln((42,34),(41,60),(10,11,14),.7);c.stitch((14,50),(24,54),4,st,1.3)
        c.caps([(16,32,4.6),(8,35,4),(4,36,3.6)],'rag',bias=.06)
        c.caps([(30,28,4),(29.4,20,3.8)],S,bias=-.3);c.stitch((25,25),(35,25),5,st,1.2)
        c.poly([(18,8),(20,2),(28,-1),(37,1),(42,8),(41,16),(36,22),(26,22.6),(19,18)],S);c.poly([(33,0),(37,1),(42,8),(41,16),(36,22),(32,21)],S,bias=-.45);c.stitch((33.6,0),(33,21),7,st,1.5)
        c.poly([(19,5),(21,-1),(28,-3.4),(35,-2),(33,1),(26,1.4),(22,5)],'black',bias=.15);c.caps([(20,8,1.2),(27,7,1.1)],S,bias=.3);circ(c.f,[(*c.P(35.4,11),2.6)],'black',bias=-.3);c.dot([(35,10.6),(35.4,10.6)],(255,214,90))
        c.poly([(28,10),(30,10),(31.4,15),(27.4,15)],S,bias=.25)
    if p=='leg':c.caps([(38,58,4.8),(38,70,4.2),(39,82,3.8)],'rag',bias=-.05);c.stitch((34,70),(43,70),4,st,1.1);c.poly([(36,88),(37,83),(47,84),(51,87),(50,89)],S,bias=-.1);[c.ln((45+i*1.7,86),(46+i*1.7,88),INK,.5) for i in range(3)]
    if p=='eye':c.eye(24,11,3.8,(196,40,30),(-.5,.3))
    if p=='noeye':circ(c.f,[(*c.P(24,11),5)],'black',bias=-.35);c.stitch((21,8.6),(27,13.6),4,st,1.2);c.stitch((27,8.6),(21,13.6),4,st,1.2)
    if p=='ear':c.poly([(40,7),(45,6),(46.6,10),(44,15),(41,14)],S,bias=-.1);c.poly([(42,8.6),(44.4,8.4),(44,12),(42.4,12.6)],S,bias=-.8)
    if p=='noear':circ(c.f,[(*c.P(41.6,10.6),3)],'gore',bias=-.1)
    if p=='tongue':c.poly([(20,16),(34,15.4),(33,19.4),(21,20)],'black',bias=-.4);[c.ln((22+i*2.6,16.4),(22+i*2.6,17.6),BONE,1) for i in range(4)];c.poly([(23,17),(28,17),(28.6,24),(26,27),(23.4,24)],'clothr',bias=.12);c.ln((25.8,18),(26,24),(110,26,30),.5)
    if p=='notongue':c.stitch((20.6,17.4),(33.4,17),6,st,1.7)
    if p=='hand':circ(c.f,[(*c.P(0,36),6)],S);[c.caps([(-1,33.4+i*2,1.3),(-6+abs(i-1)*.6,32.6+i*2.4,1)],S,bias=.08) for i in range(4)];c.caps([(1,33,1.3),(-1,29,1)],S,bias=.1)
    if p=='nohand':circ(c.f,[(*c.P(2.4,36),4.6)],'gore',bias=-.05);c.caps([(2,36,1.3),(-2,36,1.2)],'tooth');circ(c.f,[(*c.P(-2.4,35.2),2),(*c.P(-2.4,37),2)],'tooth')
    if p=='name':c.poly([(34,43),(44,42),(44.6,48),(34.4,49)],'bone',bias=.05);c.ln((36,44.8),(42.6,44.2),(70,60,46),.5);c.ln((36,46.6),(41,46.2),(70,60,46),.5);c.ln((39,38),(39,43),st,.5)
    if p=='cig':c.caps([(20,17.6,1.1),(9,16,1)],'tooth',bias=.3);circ(c.f,[(*c.P(8.4,15.9),1.7)],'gold',bias=.4);c.dot([(8,15.6),(7.6,15.8)],(255,90,30))
    if p=='move':
        for i in range(4):c.caps([(37+i,58,1.8),(42+i*3.4,66+i,1.5),(35+i*6,89,.7)],'black',bias=.4)
    if p=='heart':c.poly([(32,33),(43,33),(43,44),(32,44)],'black',bias=-.3);circ(c.f,[(*c.P(36,37),4.2),(*c.P(39.4,37),4),(*c.P(37.6,40.4),4)],'clothr',bias=.2)
    if p=='lung':circ(c.f,[(*c.P(20,38),5.6),(*c.P(20.6,44),6),(*c.P(19.6,48),4.4)],'gore',n=6,bias=.05)
    if p=='purse':c.poly([(33,50),(44,50),(45,58),(33,58)],'hide',bias=.15);circ(c.f,[(*c.P(39,53.4),2)],'gold',bias=.3)
    if p=='slip':c.tent(47,60,8,24,22,3,'sick',1,3,(210,244,170));c.tent(49,60,14,14,18,2.2,'sick',3,3)
    if p=='two':c.caps([(47,33,3.6),(57,26,3.2),(61,12,3)],'pale',bias=-.1);circ(c.f,[(*c.P(61,8),5)],'pale');[c.caps([(58.6+i*1.7,5,1),(57.6+i*2.3,0+abs(i-1.5),.8)],'pale') for i in range(4)]
    if p=='eat':circ(c.f,[(*c.P(1,36),8)],'gore');c.poly([(3,38),(-5,36),(-8,28),(-6,23),(-3,31),(4,33)],'gore',bias=.12);c.poly([(3,33),(-1,28),(0,21),(4,23),(3,29),(7,33)],'gore',bias=.2)
    if p=='salt':[c.caps([(15+i,29+i*3.4,1.2),(27,30+i*3.4,1)],'tooth') for i in range(4)]
    if p=='gill':[c.poly([(26,20.6+i*2),(34,20+i*2),(33,21.6+i*2),(27,22+i*2)],'gore',bias=.1) for i in range(3)]
    if p=='see':circ(c.f,[(*c.P(29,4),5)],'pale',bias=-.3);c.eye(29,4,2.7,(120,70,190))
    if p in('charm','swap'):c.poly([(19,13),(33,12.4),(35,18),(29,23),(21,22)],'pale',bias=.05);c.poly([(21,16),(27,18),(33,15.6),(29,20.6),(24,20.6)],'gore',bias=-.4);[c.ln((22.4+i*1.6,16.6+min(i,6-i)*.3),(22.4+i*1.6,18.2),BONE,.8) for i in range(7)]
    if p=='undo':
        c.caps([(43,28,3.4),(46,24,3)],'pale',bias=-.3);c.poly([(38,14),(44,11),(52,13),(55,20),(50,27),(42,27),(38,21)],'pale')
        for x in(43,49):c.eye(x,18.4,1.7,(60,90,60))
        c.poly([(42,22.6),(50,22),(49,25.4),(43.4,25.6)],'gore',bias=-.4)
    if p=='first':c.poly([(20,2),(26,0),(23,-6),(17,-10),(19,-4)],'tooth')
    if p=='start':
        for x,y,q,r in((13,27,3.6,'gore'),(20,24,2.8,'pink'),(44,27,3.4,'violet')):circ(c.f,[(*c.P(x+q*.62*np.cos(a),y+q*.62*np.sin(a)),q*.75) for a in np.linspace(0,5.1,6)],r,bias=.12);circ(c.f,[(*c.P(x,y),q*.5)],'gold',bias=.3)
    return c
BODY='shadow base leg eye noeye ear noear tongue notongue hand nohand name cig'.split()+POW
# ---------------- icons, 24 by 24
IC='tongue eye hand ear shadow name ember tooth heart'.split()
def icon(p):
    c=C(0,0,1)
    if p=='tongue':c.poly([(3,4),(21,4),(20,9),(17,11),(7,11),(4,9)],'gore',bias=-.1);c.poly([(7,7),(17,7),(18,15),(16,21),(12,22.6),(8,21),(6,15)],'clothr',bias=.15);c.ln((12,9),(12,19),(110,22,26),.8)
    if p=='eye':c.eye(12,12,9.4)
    if p=='hand':c.poly([(6,12),(18,11),(19,18),(16,22.6),(9,22.6),(6,18)],'pale');[c.caps([(7.4+i*3.2,13,1.6),(6.4+i*3.6,3.6+abs(i-1.4)*1.3,1.4)],'pale',bias=.06) for i in range(4)];c.caps([(18,17,1.8),(22,11,1.4)],'pale');c.stitch((7,19.4),(18,18.8),5,(120,40,36),1.1)
    if p=='ear':c.poly([(6,8),(9,2),(16,1.4),(20,7),(18,14),(14,19),(10,22.6),(7,20),(8,15)],'pale');c.poly([(9.4,8),(12,4.6),(16,5.6),(16.4,10),(13,14),(11.4,18),(10,16),(12,11)],'gore',bias=-.3)
    if p=='shadow':circ(c.f,[(12,5,3.8)],'violet');c.poly([(5,10),(12,8.4),(19,10),(20,17),(17,17),(16,23),(12.6,23),(12,18),(11.4,23),(8,23),(7,17),(4,17)],'violet')
    if p=='name':c.poly([(3,7),(8,3),(21,3),(21,21),(8,21),(3,17)],'bone',bias=.1);circ(c.f,[(6.6,12,1.4)],'black',bias=-.5);[c.ln((10,7.6+i*4),(18.4-i*1.6,7.6+i*4),(74,62,46),1) for i in range(3)]
    if p=='ember':circ(c.f,[(12,12,10)],'clothr',bias=-.2,n=4);circ(c.f,[(11.4,11.4,7)],'gold',bias=-.12,n=5);circ(c.f,[(11,11,3.4)],'gold',bias=.5);c.dot([(5,7),(17,5),(19,14),(7,18)],(255,150,60))
    if p=='tooth':c.poly([(4,8),(6,2.4),(11,3.4),(17,2),(20.6,7),(19,14),(17.4,22),(14.6,21),(13,14.6),(11,14.6),(9.6,21),(6.8,22),(5,14)],'tooth',bias=.06);c.ln((11.6,4.4),(12,8),(150,134,96),.7);c.dot([(16,12),(16.4,12.6),(16.4,13.2)],(120,90,60))
    if p=='heart':circ(c.f,[(8,9,5.4),(16,9,5.4)]+[(12+(k-6)*.5*(1-0),0,0) for k in range(0)],'clothr',bias=.12);c.poly([(3,11),(12,6),(21,11),(17,17),(12,22),(7,17)],'clothr',bias=.12);c.ln((14,2),(16,.6),(170,70,60),1.2)
    return c
# ---------------- who walks with you, 60 by 76, standing at the bottom of the box
PB=(60,76);PALS='dog girl horse head crow'.split()
def pal(p):
    c=C(0,0,2)
    if p=='dog':
        for x in(14,20,34,40):c.caps([(x,60,2.6),(x+.6,73,2)],'hide',bias=-.2)
        c.caps([(46,54,1.8),(52,46,1.2),(53,41,.9)],'hide');c.caps([(16,57,8),(30,56,7.6),(42,57,7)],'hide',bias=-.08);c.caps([(38,50,5),(40,42,4.6)],'hide',bias=-.1)
        c.poly([(31,33),(36,28),(45,28),(49,34),(48,42),(42,46),(35,45),(31,40)],'hide',bias=.02);c.poly([(30,36),(24,40),(23,44),(30,45),(35,43)],'hide',bias=.12);circ(c.f,[(*c.P(23.6,41),3)],'black',bias=.2)
        c.poly([(46,31),(51,34),(51,45),(47,46),(45,38)],'hide',bias=-.3);c.eye(35,36,1.7,(150,96,30));c.ln((25,45.6),(33,45),(24,12,10),.6);c.poly([(27,45),(30,45),(30,50),(27.6,50)],'clothr',bias=.1)
        c.poly([(33,30),(34,18),(38,16),(45,17),(47,30)],'black',bias=.25);c.poly([(26,29),(32,27.6),(48,27.6),(54,30),(52,32.4),(28,32)],'black',bias=.35);c.poly([(33.6,25),(46.8,25),(47,28),(33.4,28)],'clothr')
    if p=='girl':
        c.poly([(17,40),(33,40),(38,72),(12,72)],'chalk',bias=-.2);[c.ln((17+i*5,46),(15+i*6.4,71),(120,114,104),.6) for i in range(4)];c.caps([(20,72,2.4),(20,75,2.4)],'black',bias=.2);c.caps([(29,72,2.4),(29,75,2.4)],'black',bias=.2)
        c.caps([(32,43,2.6),(38,50,2.2),(41,54,1.8)],'chalk',bias=-.1);circ(c.f,[(*c.P(25,28),20)],'pale',bias=.02);c.poly([(14,42),(13,26),(18,17),(27,16),(35,20),(36,30),(35,44),(32,32),(22,24),(18,34),(18,44)],'black',bias=.25)
        c.ln((40,54),(41,58),(150,150,150),.7);c.poly([(37,58),(46,58),(47,71),(36,71)],'steel',bias=.1);c.poly([(38.6,60),(44.6,60),(45,69.6),(38,69.6)],'gold',bias=.5);circ(c.f,[(*c.P(41.6,65),3)],'tooth',bias=.6)
    if p=='horse':
        c.poly([(8,76),(9,40),(16,26),(27,24),(34,36),(36,76)],'black',bias=.22);c.poly([(20,30),(22,10),(28,3),(37,4),(44,14),(50,26),(48,32),(40,32),(33,25),(32,36)],'black',bias=.3)
        c.poly([(24,6),(23,-1),(28,3)],'black',bias=.3);c.poly([(33,5),(35,-1),(38,5)],'black',bias=.4);c.poly([(22,3),(15,14),(11,34),(16,40),(22,24),(27,8)],'black',bias=-.1);c.eye(36,13,2.4,(210,150,30));c.dot([(47,27),(47.4,27.4),(46.6,27)],(0,0,0))
        c.ln((27,10),(38,30),(150,110,60),1);c.ln((33,25),(46,20),(150,110,60),1);[c.dot([(37.6+k*.4,16+k*1.4)],(150,190,210)) for k in range(7)]
    if p=='head':
        c.poly([(16,46),(22,40),(38,40),(45,47),(47,62),(41,72),(20,72),(13,62)],'wood',bias=.32,n=6);c.poly([(26,41),(24,33),(30,35),(36,32),(34,41)],'wood',bias=.4);c.ln((24,41),(37,41),(200,170,110),1.2);c.eye(24.4,53,2.9,(90,120,60));c.eye(35.6,53,2.9,(90,120,60));c.poly([(24,60),(36,60),(34,66),(26,66)],'gore',bias=-.4);[c.ln((25.6+i*2.3,60.4),(25.6+i*2.3,62.4),BONE,1.2) for i in range(5)];c.stitch((16,50),(20,68),5)
    if p=='crow':
        c.poly([(4,54),(18,46),(20,52),(8,60)],'black',bias=.1);c.poly([(14,52),(22,42),(33,40),(40,46),(38,56),(28,62),(18,60)],'black',bias=.3);c.poly([(16,50),(26,46),(33,50),(24,58),(12,60)],'steel',bias=-.35);circ(c.f,[(*c.P(38,41),12.4)],'black',bias=.3)
        c.poly([(43,38),(54,41),(43,44)],'gold',bias=-.25);c.ln((43,41),(52,41.2),(40,26,8),.5);c.eye(39.6,39.6,1.6,(230,180,40));[c.caps([(26+i*5,61,.8),(27+i*5,71,.8)],'gold',bias=-.3) for i in(0,1)]
    return c
if __name__=='__main__':
    H1=[hand(a,b,f) for b in(0,1) for a in(0,1) for f in(0,1)]+[hpow(p) for p in POW]
    a=sheet(H1,*HB,6,'spare-hand.png',160);b=sheet([body(p) for p in BODY],*BB,7,'spare-body.png');d=sheet([icon(p) for p in IC],24,24,9,'spare-icons.png',64);e2=sheet([pal(p) for p in PALS],*PB,5,'spare-pals.png',96);e2.save('/tmp/pals.png')
    g=Image.new('RGB',(max(a.width,b.width),a.height+b.height+200),(60,66,74));g.paste(a,(0,0),a);g.paste(b,(0,a.height),b);e=d.resize((d.width*2,d.height*2),0);g.paste(e,(0,a.height+b.height),e);g.save('/tmp/parts.png')
