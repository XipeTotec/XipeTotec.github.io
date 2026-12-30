"""Draws the people of Spare One? into img/spareone-people.png. Run from the repository root; needs numpy and Pillow.
Each line of SPEC: id, body, hat, hair, beard, things carried, width, height. Keep its order the same as ORDER in spareone.html."""
import re,json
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
RED=(150,26,18);GOLD=(168,124,44);PALE=(150,146,128)
SPEC='''nurse|apron|nursecap|bun|-|pail,blood
widow|gown|brim|-|-|veil,purse
clerk|short|-|slick|-|clip,specs
twinA|short|beanie|-|-|fold,patch
twinB|short|beanie|-|-|scarf,wave
magnate|tails|top|-|m|cane,bow
gran|long|headscarf|-|-|stringbag|1.1|.84
spy|long|fedora|-|-|paper
postie|coat|cap|-|-|satchel,letter
butler|tails|-|slick|-|tray,bow
conspir|coat|hardhat|-|b|radio
swimmer|bare|-|bald|b|towel|1.12|1.02
twitcher|coat|bucket|-|-|camera
chef|apron|cook|-|m|ladle|1.12|1
usher|short|pilotka|bob|-|torch
grave|coat|flat|-|B|shovel
busker|coat|beret|-|m|accordion
colonelw|fur|furhat|-|-|medals
tattoo|short|mohawk|-|-|needle,ink
inventor|long|-|wild|-|goggles,sparks
monk|robe|hood|-|b|rope,lantern
dealer|long|flat|-|m|watches
drunk|coat|-|wild|-|bottle,tie
exsmoker|puffer|-|short|-|clip
snowman|puffer|beanie|long|-|scarf,twig
painter|short|beret|-|-|brush,pail
bouncer|short|-|buzz|-|fold,wire|1.3|1.04
florist|apron|-|pony|-|flowers
judge|robe|-|slick|-|cane,bands
trumpet|coat|peaked|-|m|trumpet|1.05|1
teacher|short|-|bald|b|papers,specs
tourist|puffer|beanie|-|-|backpack,camera
kidnapped|long|-|slick|-|suitcase
sweeper|coat|beanie|-|b|broom
actress|fur|fedora|long|-|glove
barber|short|-|slick|m|scissors
plongeur|apron|bandana|-|-|plates|.95|.96
mystic|cape|headscarf|-|-|scarf,beads
builder|short|hardhat|-|-|toolbox|1.12|1
mourner|gown|beret|bob|-|umbrella
fencer|short|-|slick|m|foil
postcard|coat|-|bob|-|letter
goalie|short|-|short|-|gloves,number|1.1|1.03
lamplighter|long|top|-|b|lamppole
hitman|long|fedora|-|-|violin
lotto|gown|-|perm|-|purse,beads|1.08|.95
editor|short|-|bald|m|papers,specs
dogless|coat|flat|-|m|lead,scarf
pilot|coat|ushanka|-|-|scarf,goggles
santa2|coat|-|bald|B|sack|1.22|1
philos|long|-|long|b|scarf,book|.9|1
cop|long|peaked|-|m|baton,badge|1.1|1.04'''
def E(f,b,r='black',**k):f.part(b,r,ell=True,**k)
def build(sp,smoke,step):
    a=(sp.split('|')+['1','1'])[:8];id,body,hat,hair,beard,props=a[:6];w=float(a[6]) if len(a)>6 else 1.;props=props.split(',');P=lambda p:p in props
    f=Fig();f.acc=[];X=lambda x:60+(x-60)*w
    def pt(poly,r='black',**k):f.part([(X(x),y) for x,y in poly],r,**k)
    def raw(poly,r='black',**k):f.part(poly,r,**k)
    def ac(pts,c):f.acc+= [(int(x),int(y),c) for x,y in pts]
    seed=sum(map(ord,id));R=np.random.default_rng(seed);gown=body in('gown','robe');s=step
    def ln(p,q,c,w=1):
        im=Image.new('1',(W,H));ImageDraw.Draw(im).line([p,q],fill=1,width=w);y,x=np.nonzero(np.array(im));ac(list(zip(x,y)),c)
    if P('backpack'):raw([(80,72),(98,76),(100,118),(80,122)],'coat')
    # legs
    if not gown:
        lw=8 if body=='overalls' else 7
        for k,sd in((0,-1),(1,1)):
            d=s*5*sd;up=4 if s and sd*s>0 else 0
            pt(limb(60+sd*8,146,60+sd*8+d,216-up,lw,5),'black',folds=[(60+sd*8,150,60+sd*8+d,212,4,.4)]);x=60+sd*8+d
            pt([(x-7,213-up),(x+6,213-up),(x+9,224-up),(x-7,224-up)],'black',bias=.1)
    sw=s
    # far arm
    lx=33 if not P('fold') else 40
    larm=not(P('paper') or P('accordion') or P('fold') or P('plates') or P('tray'))
    if larm:
        pt([(lx-3,84),(lx,74),(lx+6,68),(lx+15,67),(lx+9,90),(lx+4-sw*3,136),(lx-6-sw*3,136)],'coat',folds=[(lx+3,80,lx-1,130,4,.4)]);E(f,(X(lx-1-sw*3)-6,132,X(lx-1-sw*3)+5,146),'skin')
    # body
    T={'coat':[(43,64),(77,64),(86,74),(80,112),(86,170),(34,170),(40,112),(34,74)],'long':[(43,64),(77,64),(86,74),(80,112),(89,198),(31,198),(40,112),(34,74)],'fur':[(40,62),(80,62),(91,76),(88,120),(92,186),(28,186),(32,120),(29,76)],
       'short':[(43,64),(77,64),(86,74),(80,110),(80,148),(40,148),(40,110),(34,74)],'puffer':[(40,62),(80,62),(91,74),(89,112),(86,146),(34,146),(31,112),(29,74)],'bare':[(41,66),(79,66),(88,76),(80,112),(78,150),(42,150),(40,112),(32,76)],
       'apron':[(43,64),(77,64),(85,74),(79,110),(85,184),(35,184),(41,110),(35,74)],'tails':[(44,64),(76,64),(85,73),(76,110),(84,186),(66,176),(62,136),(58,136),(54,176),(36,186),(44,110),(35,73)],
       'gown':[(44,64),(76,64),(83,76),(75,112),(95+sw,224),(25+sw,224),(45,112),(37,76)],'robe':[(42,62),(78,62),(87,76),(86,120),(94+sw,224),(26+sw,224),(34,120),(33,76)],'cape':[(44,62),(76,62),(94,84),(102,176),(80,184),(60,178),(40,184),(18,176),(26,84)]}[body]
    pt(T,'coat',folds=[(52,112,44,T[4][1]-3,7,.5),(62,70,62,T[4][1]-3,6,.5),(75,112,80,T[4][1]-3,6,.4)],n=seed if body=='fur' else 0)
    if body=='puffer':
        for y in range(76,146,12):ac([(X(x),y) for x in range(36,86,2)],(34,38,46))
    if body=='apron':pt([(48,84),(72,84),(75,112),(80,178),(40,178),(45,112)],'cloth',bias=-.1,folds=[(56,114,52,174,5,.4)])
    if body in('coat','long') and R.random()<.6:pt([(39,110),(81,110),(81,115),(39,115)],'black',bias=.1)
    if P('blood'):
        for cx,cy,q in((58,128,8),(66,146,6),(50,150,4)):
            for _ in range(q*10):ac([(R.normal(cx,q*.5),R.normal(cy,q*.75))],(96,16,12))
    # head
    if smoke is None:smoke=False
    hy=24
    if hair in('long','bob','pony','perm','wild','bun'):
        q={'long':[(48,30),(52,20),(68,20),(73,32),(76,78),(68,74),(52,76),(45,80)],'bob':[(48,30),(52,20),(68,20),(72,30),(74,54),(46,54)],'pony':[(48,34),(52,20),(68,20),(72,34),(70,40),(50,40)],'bun':[(49,38),(52,21),(68,21),(71,38)],'perm':[(44,30),(48,16),(60,12),(73,16),(77,30),(76,50),(44,50)],'wild':[(43,34),(46,20),(50,24),(52,12),(58,18),(63,9),(67,18),(74,14),(73,24),(79,30),(73,44),(47,44)]}[hair];raw(q,'fur',bias=-.2,n=seed)
        if hair=='pony':raw([(48,26),(40,30),(36,48),(40,64),(44,48),(50,36)],'fur',bias=-.2)
        if hair=='bun':E(f,(54,9,66,22),'fur',bias=-.2)
    head(f,60,hy,cig=smoke,eye=(214,216,204) if not P('specs') else None)
    if hair in('slick','short','buzz','bob','long','pony','bun'):
        t={'slick':(19,30),'buzz':(21,28),'short':(17,31)}.get(hair,(18,33));raw([(50,t[1]+4),(50,t[0]+4),(55,t[0]),(66,t[0]),(71,t[0]+5),(71,t[1]+4),(68,t[1]),(53,t[1])],'black',bias=.05)
    if beard=='b' or beard=='B':
        yb=66 if beard=='b' else 84;raw([(51,47),(69,47),(70,54),(66,yb-6),(60,yb),(54,yb-6),(50,54)],'fur',folds=[(60,52,60,yb-2,3,.4)],n=seed);f.dot([(x,51) for x in range(57,65)],(12,10,12))
        if smoke:
            for k in range(9):f.dot([(64+k,51+k//5)],(226,220,204))
            f.dot([(73,52),(73,53)],(255,120,40))
    if beard=='m':f.dot([(60+i,49) for i in range(-5,7)]+[(60+i,48) for i in range(-3,5)]+[(54,50),(67,50)],(20,14,12))
    if P('specs'):f.dot([(60+i,36+j) for i in(-8,-2,2,8) for j in range(6)]+[(60+i,36+j) for i in list(range(-8,-1))+list(range(2,9)) for j in(0,5)]+[(60,38),(59,38)],(120,132,136));ac([(55,38),(65,38)],(190,204,206))
    C='black'
    if hat=='beanie':raw([(49,33),(49,22),(54,14),(66,14),(71,22),(71,33)],C,bias=.05)
    if hat=='top':raw([(42,30),(78,30),(79,34),(41,34)],C,bias=.1);raw([(49,30),(47,3),(73,3),(71,30)],C,bias=.1);ac([(x,26) for x in range(50,71)],(70,20,16))
    if hat=='headscarf':raw([(47,54),(47,26),(53,15),(67,15),(73,26),(74,52),(66,62),(69,40),(66,30),(53,30),(51,42),(55,62)],'coat',bias=.05)
    if hat=='fedora':raw([(35,32),(46,28),(74,28),(85,32),(83,36),(37,36)],C,bias=.1);raw([(46,30),(48,15),(56,12),(60,15),(65,12),(72,16),(74,30)],C,bias=.1)
    if hat=='brim':raw([(34,28),(48,24),(72,24),(86,28),(84,32),(36,32)],C,bias=.1);raw([(49,26),(52,13),(68,13),(71,26)],C,bias=.1);ac([(x,24) for x in range(50,71)],RED)
    if hat in('cap','peaked','flat'):
        if hat=='peaked':raw([(44,24),(48,12),(74,10),(80,22),(74,30),(48,30)],C,bias=.1);ac([(61,20),(62,20),(61,21),(62,21),(61,22)],GOLD)
        elif hat=='flat':raw([(47,31),(49,21),(66,18),(74,24),(74,31)],C,bias=.1)
        else:raw([(49,31),(50,18),(66,16),(71,22),(71,31)],C,bias=.1)
        raw([(50,29),(82,30),(83,33),(50,33)],C)
    if hat=='hardhat':raw([(46,30),(48,18),(56,12),(66,12),(73,18),(75,30)],'steel',bias=-.25);raw([(43,29),(81,29),(81,32),(43,32)],C)
    if hat=='bucket':raw([(42,34),(50,28),(51,17),(69,17),(70,28),(79,34)],'coat',bias=.05)
    if hat=='cook':raw([(50,30),(50,20),(45,14),(47,5),(56,2),(66,2),(75,6),(76,14),(70,20),(70,30)],'cloth',bias=-.2)
    if hat=='pilotka':raw([(48,31),(50,22),(72,16),(73,30)],C,bias=.1)
    if hat=='beret':raw([(46,27),(44,20),(54,14),(70,15),(77,21),(72,29),(50,30)],C,bias=.1)
    if hat=='furhat':raw([(43,33),(42,16),(50,9),(71,9),(79,16),(78,33)],'fur',bias=-.25,n=9)
    if hat=='ushanka':raw([(45,31),(44,16),(52,10),(69,10),(76,16),(76,31)],'fur',bias=-.3,n=8);raw([(44,28),(51,28),(51,52),(46,54)],'fur',bias=-.3,n=7)
    if hat=='mohawk':raw([(56,25),(52,8),(56,11),(58,3),(61,9),(65,4),(65,12),(69,10),(65,25)],C,bias=.1)
    if hat=='hood':raw([(44,68),(43,32),(50,15),(60,9),(70,15),(78,34),(77,68),(70,62),(72,36),(66,26),(54,26),(49,36),(51,62)],'coat')
    if hat=='bandana':raw([(49,31),(50,20),(56,16),(66,16),(71,21),(71,31)],'cloth',bias=-.2);raw([(49,28),(40,31),(37,40),(44,36),(50,33)],'cloth',bias=-.2)
    if hat=='nursecap':raw([(49,24),(53,13),(67,13),(71,24),(70,29),(50,29)],'bone',bias=-.2);ac([(x,21) for x in range(57,64)]+[(60,y) for y in range(18,25)],RED)
    if P('veil'):f.veil=[(40,32),(80,32),(84,62),(60,74),(36,62)]
    if P('goggles'):f.dot([(60+i,34+j) for i in range(-10,11) for j in(0,)],(20,20,22));ac([(x,y) for c in(52,64) for x in range(c,c+6) for y in range(27,31)],(58,82,84));ac([(53,28),(65,28)],(170,200,200))
    if body in('long','coat') and not P('scarf') and beard!='B':raw([(46,70),(51,54),(56,62),(60,76),(54,80)],'coat',bias=.1);raw([(74,70),(69,54),(64,62),(60,76),(66,80)],'coat')
    if body=='fur':raw([(44,66),(76,66),(82,76),(60,88),(38,76)],'fur',bias=-.25,n=4)
    if P('scarf'):raw([(47,58),(73,58),(76,68),(66,72),(66,124),(57,126),(56,72),(45,68)],'red',bias=-.25,folds=[(61,72,61,124,3,.4)])
    if P('bow'):raw([(54,62),(60,65),(66,62),(66,69),(60,66),(54,69)],'red',bias=-.1)
    if P('tie'):raw([(58,62),(63,62),(64,92),(60,98),(57,92)],'red',bias=-.2)
    # near arm: hanging, or raised to hold something up
    up=any(P(k) for k in('paper','tray','torch','camera','trumpet','ladle','foil','scissors','lantern','umbrella','bottle','clip','papers','plates','accordion','flowers','letter','wave','glove','twig','book','radio','brush','sparks','beads','watches','needle'))
    if P('fold'):raw([(36,78),(84,76),(86,92),(80,100),(40,102),(34,92)],'coat',bias=.06,folds=[(40,88,82,86,3,.4)]);hx,hyy=38,96
    elif up:
        pt([(76,67),(84,68),(91,78),(94,104),(88,114),(80,110),(80,88),(74,72)],'coat',bias=.02);hx,hyy=X(92),84;raw([(X(80),108),(X(91),112),(hx+5,hyy+4),(hx-4,hyy)],'coat',bias=.05);E(f,(hx-5,hyy-9,hx+7,hyy+4),'skin')
        hyy-=3
    else:
        pt([(76,67),(83,68),(90,76),(92,90),(93+sw*3,134),(83+sw*3,134),(80,90),(74,72)],'coat',folds=[(85,80,88,130,4,.4)]);hx,hyy=X(88+sw*3),138;E(f,(hx-6,132,hx+6,146),'black' if P('violin') or P('glove') else 'skin')
    q=lambda *p,r='black',**k:raw([(hx+x,hyy+y) for x,y in p],r,**k)
    if P('pail'):ln((hx,hyy+6),(hx,hyy+22),(60,66,72));q((-9,22),(9,22),(7,42),(-7,42),r='steel',bias=-.2)
    if P('purse'):q((-9,8),(8,8),(10,24),(-10,24),r='brown');ac([(hx-1,hyy+12),(hx,hyy+12)],GOLD)
    if P('clip') or P('papers'):q((-14,-20),(6,-22),(8,8),(-12,10),r='bone',bias=-.35);ac([(hx-10+i,hyy-15+j*5) for i in range(14) for j in range(4)],(60,54,44))
    if P('cane'):q((-1,2),(2,2),(3,86),(0,86),r='wood');q((-6,-2),(3,-3),(3,2),(-6,3),r='wood')
    if P('stringbag'):q((-6,6),(6,6),(11,34),(0,40),(-11,34),r='brown',n=5)
    if P('paper'):raw([(26,58),(58,62),(92,57),(94,106),(60,110),(27,106)],'bone',bias=-.3,folds=[(59,62,60,108,4,.5)]);ac([(x,y) for y in range(70,102,5) for x in list(range(32,54))+list(range(65,88)) if (x*7+y)%9],(62,56,46));ac([(x,65) for x in range(33,86)],(46,40,34));f.dot([(46,72),(47,72),(74,72),(75,72)],(214,216,204))
    if P('satchel'):raw([(24,112),(48,112),(50,140),(24,140)],'brown');ln((46,112),(76,68),(44,34,24),2)
    if P('letter') or P('book'):q((-9,-12),(8,-14),(9,-2),(-8,0),r='bone' if P('letter') else 'red',bias=-.2);ac([(hx+x,hyy+y) for x in range(-8,8) for y in range(-12,-2)] if P('letter') else [],(132,128,112));ac([(hx-8+k,hyy-12+min(k,15-k)*.7) for k in range(16)] if P('letter') else [],(70,66,56))
    if P('tray'):q((-26,-14),(12,-14),(12,-11),(-26,-11),r='steel');E(f,(hx-14,hyy-30,hx,hyy-14),'steel',bias=-.1)
    if P('radio'):q((-10,-14),(9,-14),(9,4),(-10,4),r='steel',bias=-.2);ln((hx+7,hyy-14),(hx+13,hyy-52),(96,106,112));ac([(hx-6,hyy-10)],(230,60,30))
    if P('towel'):raw([(47,64),(55,62),(55,110),(47,112)],'cloth',bias=-.2);raw([(66,62),(74,64),(74,100),(66,102)],'cloth',bias=-.2)
    if P('camera'):q((-20,-40),(-2,-40),(-2,-28),(-20,-28),r='steel',bias=-.2);E(f,(hx-16,hyy-39,hx-6,hyy-29),'black',bias=.2);ac([(hx-12,hyy-35)],(170,200,200))
    if P('ladle'):q((-1,-2),(2,-2),(3,-44),(0,-44),r='steel');E(f,(hx-7,hyy-54,hx+7,hyy-42),'steel')
    if P('torch'):q((-3,-6),(3,-6),(4,-18),(-4,-18),r='steel');ac([(hx+i,hyy-19) for i in range(-3,4)],(250,236,170))
    if P('shovel'):raw(limb(hx+6,14,hx+3,204,1.6,1.6),'wood');q((-3,62),(8,62),(10,69),(7,84),(-1,84),(-5,69),r='steel')
    if P('broom'):raw(limb(hx+6,20,hx+2,196,1.5,1.5),'wood');q((-7,56),(9,56),(15,86),(-13,86),r='wood',n=6,bias=-.1)
    if P('lamppole'):raw(limb(hx+6,4,hx+3,220,1.5,1.5),'wood');ac([(hx+6+i,4+j) for i in range(-3,4) for j in range(-3,5)],(238,176,80));ac([(hx+6,3),(hx+6,4),(hx+6,5)],(255,240,190))
    if P('accordion'):raw([(28,84),(92,82),(94,122),(27,124)],'red',bias=-.25);[raw([(x,82),(x+3,82),(x+3,123),(x,123)],'bone',bias=-.45) for x in range(44,78,7)];E(f,(22,96,34,112),'skin');E(f,(87,94,99,110),'skin')
    if P('medals'):ac([(X(68)+i*4,86+j*6+k) for i in range(3) for j in range(2) for k in range(3)],GOLD)
    if P('sparks'):q((-1,-6),(1,-6),(1,-18),(-1,-18),r='wood');ac([(hx+R.normal(0,6),hyy-24+R.normal(0,6)) for _ in range(26)],(255,190,90));ac([(hx+R.normal(0,2),hyy-22+R.normal(0,2)) for _ in range(12)],(255,244,200))
    if P('rope'):raw([(36,118),(86,118),(86,122),(36,122)],'bone',bias=-.4);ln((52,122),(50,166),RAMP['bone'][1],2)
    if P('lantern'):ln((hx,hyy+2),(hx,hyy+10),(90,96,100));q((-6,10),(6,10),(7,28),(-7,28),r='steel');ac([(hx+i,hyy+j) for i in range(-3,4) for j in range(14,25)],(214,140,56));ac([(hx,hyy+19),(hx,hyy+20)],(255,240,190))
    if P('watches'):raw([(62,80),(84,76),(92,150),(66,156)],'brown',bias=-.1);ac([(68+i*7+j,92+j*14+k) for i in range(3) for j in range(4) for k in range(3)],GOLD)
    if P('bottle'):q((-3,-4),(4,-4),(4,-20),(2,-24),(2,-32),(-1,-32),(-1,-24),(-3,-20),r='steel',bias=-.2)
    if P('twig'):ln((hx,hyy),(hx+8,hyy-30),(96,72,46));ln((hx+4,hyy-16),(hx+12,hyy-22),(96,72,46))
    if P('brush'):q((-1,0),(1,0),(2,-20),(-1,-20),r='wood');q((-4,-20),(5,-20),(4,-32),(-3,-32),r='red')
    if P('flowers'):q((-8,-4),(8,-4),(3,18),(-3,18),r='bone',bias=-.3);ac([(hx+x+i,hyy+y+j) for x,y in((-9,-14),(-2,-19),(5,-13),(-4,-10),(9,-18)) for i in range(5) for j in range(4)],RED);ac([(hx+x,hyy+y) for x,y in((-7,-13),(0,-18),(7,-12))],(220,60,44))
    if P('trumpet'):raw([(66,49),(94,46),(104,38),(105,58),(94,52),(66,53)],'steel',bias=-.05);ac([(x,48) for x in range(70,100,2)],GOLD)
    if P('suitcase'):q((-17,8),(17,8),(17,36),(-17,36),r='brown');ac([(hx+x,hyy+y) for x in(-9,9) for y in range(9,36)],(70,56,36));ln((hx,hyy+2),(hx,hyy+8),(120,130,136))
    if P('glove') and smoke:pass
    if P('scissors'):ln((hx-2,hyy-6),(hx+6,hyy-26),(170,180,186));ln((hx+4,hyy-6),(hx-3,hyy-26),(170,180,186))
    if P('plates'):[raw([(34,104-i*5),(88,104-i*5),(84,108-i*5),(38,108-i*5)],'bone',bias=-.3) for i in range(8)]
    if P('beads'):ac([(60+13*np.cos(t),72+15*np.sin(t)) for t in np.linspace(.1,3.04,14)],PALE)
    if P('toolbox'):q((-15,8),(15,8),(15,26),(-15,26),r='red',bias=-.2);ln((hx-7,hyy+4),(hx+7,hyy+4),(110,118,124),2)
    if P('umbrella'):q((-1,0),(1,0),(1,-66),(-1,-66),r='wood');raw([(hx-6,2),(hx-30,7),(hx-52,24),(hx-40,20),(hx-28,24),(hx-14,20),(hx,24),(hx+12,20),(hx+25,24),(hx+14,8)],'black',bias=.1)
    if P('foil'):ln((hx,hyy),(hx+18,hyy-78),(170,184,190));E(f,(hx-5,hyy-10,hx+8,hyy-3),'steel')
    if P('gloves'):E(f,(hx-10,130,hx+10,152),'red',bias=-.1);E(f,(X(28)-6,130,X(28)+12,152),'red',bias=-.1)
    if P('number'):ac([(56+i,86+j) for j in range(16) for i in range(3)]+[(61+i,86) for i in range(6)]+[(61+i,101) for i in range(6)]+[(61,86+j) for j in range(16)]+[(66,86+j) for j in range(16)],(90,86,74))
    if P('violin'):q((-7,8),(9,8),(12,24),(9,34),(15,52),(10,68),(-8,68),(-14,52),(-7,34),(-10,24),r='black',bias=.12)
    if P('lead'):[ac([(hx+k*.35+np.sin(k*.09)*5,hyy+4+k)],(120,64,40)) for k in range(76)]
    if P('sack'):raw([(6,96),(18,84),(38,90),(46,120),(40,150),(20,156),(4,142),(0,116)],'brown',n=3)
    if P('baton'):q((-2,0),(2,0),(4,44),(0,44),r='black',bias=.2)
    if P('wire'):ac([(69,38),(70,39),(70,40),(71,41),(70,42),(70,43),(69,44),(69,45),(70,46),(70,47)],(170,184,190));ac([(67,37),(68,37)],(230,60,30))
    if P('needle'):q((-2,-4),(3,-4),(3,-16),(-2,-16),r='steel');ln((hx,hyy-16),(hx,hyy-26),(170,184,190));ac([(hx,hyy-27),(hx,hyy-28)],(230,60,30))
    if P('ink'):ac([(56+i,60+int(3*np.sin(i*.9))) for i in range(10)]+[(X(50)+i,84+int(5*np.sin(i*.45))) for i in range(22)]+[(X(50)+i,96+int(4*np.cos(i*.5))) for i in range(20)],(66,104,112))
    if P('bands'):raw([(57,62),(60,62),(59,86),(54,86)],'bone',bias=-.1);raw([(61,62),(64,62),(67,86),(62,86)],'bone',bias=-.1);ac([(x,y) for x in(56,57,63,64) for y in range(66,85)],PALE)
    if P('patch'):ac([(X(50)+i,86+j) for i in range(7) for j in range(6)],RED)
    if P('badge'):ac([(72+i,88+j) for i in range(4) for j in range(4)],GOLD)
    return f
def ember(f,smoke,seed):
    im=np.array(render(f)).astype(float);A=im[...,3]>0;T=np.tile(BY,(H//4+1,W//4+1))[:H,:W];Y,X=np.mgrid[:H,:W];l=(im[...,:3]*[.3,.59,.11]).sum(-1)/255
    o=np.zeros((H,W,4),np.uint8);o[A]=(10,10,13,255);o[A&(l*.62>T*.5+.1)]=(23,24,30,255);o[A&(l*.62>T*.5+.34)]=(38,40,47,255)
    for i,(m,sh,rn) in enumerate(f.L):
        if rn=='red':
            top=m.copy()
            for m2,_,_ in f.L[i+1:]:top&=~m2
            o[top]=(52,13,11,255);o[top&(np.clip(sh,0,1)>T*.6+.35)]=(96,22,16,255)
    # faint edges where one part crosses another
    own=np.full((H,W),-1)
    for i,(m,_,_) in enumerate(f.L):own[m]=i
    ed=A&(own!=np.roll(own,-1,1))&np.roll(A,-1,1)&np.roll(A,-2,1);o[ed]=(44,49,57,255)
    R=A&~np.roll(A,-2,1);R4=A&~np.roll(A,-4,1);o[R4&(T>.5)]=(70,82,92,255);o[R]=(146,166,172,255);o[A&~np.roll(A,2,0)&(Y<150)]=(146,166,172,255)
    d=np.hypot(X-72,(Y-52)*1.05);k=np.clip(1-d/30,0,1)*(.35+l*1.5)
    if smoke:
        for th,c in((.22,(66,24,14)),(.4,(130,48,22)),(.6,(204,92,40)),(.85,(250,170,96))):o[A&(k>th-.09+T*.18)]=(*c,255)
        o[(l>.78)&(d<16)&A]=(255,226,190,255);e=(im[...,0]>230)&(im[...,1]<215)&(im[...,2]<120)&(d<8);o[e]=(255,190,90,255)
    else:   # no coal: only a little cold lamplight on the bones of the face
        k=np.clip(1-np.hypot(X-64,(Y-38)*.8)/20,0,1)*(.2+l*1.35)
        for th,c in((.2,(30,34,40)),(.42,(58,66,72)),(.68,(98,110,112))):o[A&(k>th-.09+T*.18)]=(*c,255)
        e=(l>.8)&(np.abs(Y-39)<2)&(np.abs(X-60)<8)&A;o[e]=(200,212,206,255)
    if getattr(f,'veil',None):
        vm=f.mask(f.veil);n=vm&(((X+Y)%3==0)|((X-Y)%4==0));o[n]=(8,8,10,255)
    for x,y,c in f.acc:
        if 0<=x<W and 0<=y<H:o[y,x]=(*c,255)
    return o
def height(o,h):
    n=round((1-h)*200);
    if n>0:o=np.concatenate([np.zeros((n,W,4),np.uint8),np.delete(o,np.linspace(92,206,n).astype(int),0)])
    if n<0:o=np.insert(o,np.linspace(92,206,-n).astype(int),o[np.linspace(92,206,-n).astype(int)],0)[-n:]
    return o
if __name__=='__main__':
    page=open('spareone.html').read();ppl=json.loads(page[page.index('const PEOPLE=')+13:page.index(';\n',page.index('"philos"'))])
    sm={p[0]:'Smoking' in p[2] for p in ppl};sp=SPEC.split('\n');C=12;n=len(sp)*3;at=Image.new('RGBA',(C*W,-(-n//C)*H))
    for i,x in enumerate(sp):
        a=x.split('|');h=float(a[7]) if len(a)>7 else 1;s=sm.get(a[0],False)
        for j,st in enumerate((1,-1,0)):k=i*3+j;at.paste(Image.fromarray(height(ember(build(x,s,st),s,i),h)),((k%C)*W,k//C*H))
    at.quantize(64,method=2,dither=0).save('img/spareone-people.png',optimize=True)
