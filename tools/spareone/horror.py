import re,json,sys,numpy as np
from PIL import Image,ImageDraw as PD
import gaunt as g,ember as em
from gaunt import Fig,limb,RAMP,W,H,BY,K,ImageDraw,block
hx6=g.hexr
RAMP['gore']=hx6('1a0507 4a1014 8c282a c65450 f0aaa0');RAMP['sick']=hx6('0a140a 1c3a1a 3e7434 7ab850 ccf492');RAMP['eye']=hx6('4a4238 948c7a cfc8b4 efe9d8 ffffff');RAMP['tooth']=hx6('3a2c1c 7c6c4c b8aa80 e0d6b0 fffae0');RAMP['violet']=hx6('0e0812 2a1838 52306a 8a5ca8 d0a8e8')
RAMP['face']=hx6('2e1f20 5e4542 97736a c9a294 efd3c4')
RAMP['hide']=hx6('1c0f08 3c2212 6a3f20 9a6434 c99656');RAMP['gold']=hx6('4a3008 8a6014 c8952a f0c850 fff0a8');RAMP['pink']=hx6('4a1c34 8a3c62 c46a94 ec9cc0 ffd4e6');RAMP['chalk']=hx6('5a5650 9c968c ccc6b8 ece6d8 ffffff');RAMP['felt']=hx6('241a10 4a3722 7a5c38 a8845a d2b284');RAMP['dust']=hx6('1a1510 32291f 544533 7a664c a08a6a');RAMP['clothr']=hx6('2a0808 5c1212 94221c c0402e e07858');RAMP['clothy']=hx6('30200a 664612 a67820 d0a43c efd07c')
COL={'gold','pink','chalk','hide','felt','dust','clothr','clothy','face','gore','sick','eye','tooth','violet'}
GORE=(190,60,58);SICK=(140,214,96);BONE=(224,214,178);INK=(8,8,10)
MUT={'nurse':'arms','widow':'eyes','clerk':'belly','twinA':'half1','twinB':'half2','magnate':'eels','gran':'eggs','spy':'noface','postie':'tongue','butler':'headtray','conspir':'antenna,brain','swimmer':'gills,fishface','twitcher':'nest','chef':'claw','usher':'bigeye,beam','grave':'skull,roots','busker':'ribs','colonelw':'barn','tattoo':'inkeyes','inventor':'brain,bubbles','monk':'tentface,voideyes','dealer':'coateyes','drunk':'melt','exsmoker':'lungpet','snowman':'heldarm','painter':'neck','bouncer':'doorlit','florist':'bloom','judge':'worms','trumpet':'cheeks','teacher':'jar','tourist':'stack0,slip','kidnapped':'casemouth','sweeper':'spider','actress':'slip','barber':'hairy','plongeur':'hands','mystic':'palmeye','builder':'poles','mourner':'inktears','fencer':'swords','postcard':'spoon,weed','goalie':'holes9','lamplighter':'lure','hitman':'casetent','lotto':'belly','editor':'bar','dogless':'dogman','pilot':'propeller','santa2':'antlers,sackhands','philos':'twohead','cop':'eyes3'}
NEW={}
def load():
    out=[];old={l.split('|')[0]:l for l in em.SPEC.split('\n')}
    for b in re.split(r'^# ',open('strangers.txt').read(),flags=re.M)[1:]:
        p=[x.strip() for x in b.split('\n')[0].split(' | ')];id=p[0];sm='Smoking' in p[2]
        if len(p)>3:
            a=p[3].split('|');props=a[4];sp='|'.join([id]+a[:4]+[props]+(a[5:] if len(a)>5 else []));mu=props
        else:sp=old[id];mu=MUT[id]
        out.append((id,sp,sm,set(mu.split(','))))
    out.append(('cop',old['cop'],False,{'eyes3'}));return out
src=open('ember.py').read();i=src.index('def build(');j=src.index('def ember(')
b=src[i:j].replace("def build(sp,smoke,step):","def build(sp,smoke,step,M):",1)
def rp(a,c):
    global b
    assert b.count(a)==1,a;b=b.replace(a,c)
rp("f=Fig();f.acc=[]","f=Fig();f.acc=[];f.sp=sp;f.hatk=WHAT[id];f.gear=GEAR[id]")
rp("    # legs\n","    before(f,M,X,step,ac,ln)\n    # legs\n")
rp("    g.head(f,60,hy,cig=smoke,eye=(214,216,204) if not P('specs') else None)\n","    heads(f,M,smoke,P,ac)\n")
rp("    if hair in('slick','short','buzz','bob','long','pony','bun'):\n","    if hair in('slick','short','buzz','bob','long','pony','bun') and not({'headtray','swarm','hands','flame'}&M):\n")
rp("    return f\n","    after(f,M,X,step,ac,ln,hx,hyy,smoke)\n    return f\n")
b=b.replace("if hat=='hood'","if hat=='hood' and True")
def pm(f,m,ramp,bias=0,n=0):
    ys,xs=np.nonzero(m)
    if not len(ys):return
    sh=np.zeros((H,W))
    for y in np.unique(ys):
        r=xs[ys==y];a,c=r.min(),r.max();t=(np.arange(a,c+1)-a)/max(1,c-a);sh[y,a:c+1]=1-np.abs(t-.24)*1.1
    if n:sh+=np.random.default_rng(n).normal(0,.18,(H,W))
    f.L.append((m,sh+bias,ramp))
def circ(f,cs,ramp,**k):
    im=Image.new('1',(W,H));d=ImageDraw.Draw(im)
    for x,y,r in cs:d.ellipse((x-r,y-r,x+r,y+r),fill=1)
    pm(f,np.array(im),ramp,**k)
def tentacle(f,x,y,dx,dy,n,r,ramp,ph=0,amp=5,suck=None,curl=0):
    cs=[];n*=3
    for k in range(n):
        t=k/n;cs.append((x+dx*t+np.sin(t*7+ph)*amp*t+curl*t*t*12,y+dy*t-abs(curl)*t**3*9,max(.8,r*(1-t*.8))))
    circ(f,cs,ramp)
    if suck:
        for k in range(6,n-9,9):f.acc.append((int(cs[k][0]),int(cs[k][1]),suck))
    return cs[-1]
def eye(f,x,y,r,ac,iris=(196,40,30),look=(0,0)):
    circ(f,[(x,y,r)],'eye');h=1/K;n=int(r*K)+1;G=[(i*h,j*h) for i in range(-n,n+1) for j in range(-n,n+1)];k=max(.9,r*.58);lx,ly=x+look[0],y+look[1]
    if r>3:
        for a in(.5,2.2,3.7,5.1):ac([(x+np.cos(a+q*.1)*r*q,y+np.sin(a+q*.1)*r*q) for q in np.linspace(.66,.95,5)],(196,96,86))
    d=tuple(int(v*.5) for v in iris);ac([(lx+a,ly+b) for a,b in G if a*a+b*b<=k*k],d);ac([(lx+a,ly+b) for a,b in G if a*a+b*b<=(k*.8)**2],iris);p=k*.48;ac([(lx+a,ly+b) for a,b in G if a*a+b*b<=p*p+.01],INK);q=max(.3,r*.16);ac([(lx-k*.45+a,ly-k*.5+b) for a,b in G if a*a+b*b<=q*q],(255,255,255))
def mouth(f,x,y,w,h,ac,tongue=True):
    im=Image.new('1',(W,H));ImageDraw.Draw(im).ellipse((x-w,y-h,x+w,y+h),fill=1);pm(f,np.array(im),'gore',bias=.15)
    im=Image.new('1',(W,H));ImageDraw.Draw(im).ellipse((x-w+2,y-h+2,x+w-2,y+h-2),fill=1);yy,xx=np.nonzero(np.array(im));ac(list(zip(xx/K,yy/K)),(24,4,6))
    for i in range(int(-w+3),int(w-2),4):
        e=h*np.sqrt(max(0,1-(i/w)**2));L=min(5,int(e*.8))
        for k in range(L):
            for q in range(-(L-k)//3,(L-k)//3+1):ac([(x+i+q,y-e+2+k)],BONE)
            for q in range(-(L-k)//3,(L-k)//3+1):ac([(x+i+2+q,y+e-2-k)],BONE)
    if tongue:ac([(x+i,y+h*.35+abs(i)*.2+j) for i in range(-int(w*.4),int(w*.4)) for j in range(3)],GORE)
def addhead(f,x,y,cut=0):
    h=Fig();g.head(h,int(x),int(y),ramp='face',cig=False,eye=(255,250,230))
    for m,sh,rn in h.L[cut:]:f.L.append((m,sh+.08,rn))
    for k,p,c in h.px:f.acc+=[(a,b,c) for a,b in p]
def before(f,M,X,s,ac,ln):
    if 'spider' in M:
        for sd in(-1,1):
            for k in range(4):
                a=[(60+sd*8,118+k*6),(60+sd*(40+k*3),86+k*20),(60+sd*(50+k*2),216-k*2+(s if k%2 else -s)*2)]
                im=Image.new('1',(W,H));d=ImageDraw.Draw(im);d.line(a[:2],fill=1,width=5);d.line(a[1:],fill=1,width=3);pm(f,np.array(im),'black',bias=.15)
    if 'wings' in M:
        for sd in(-1,1):
            im=Image.new('1',(W,H));ImageDraw.Draw(im).polygon([(60,70),(60+sd*34,44),(60+sd*58,58),(60+sd*56,110),(60+sd*44,150),(60+sd*24,176),(60,130)],fill=1);pm(f,np.array(im),'fur',bias=-.25,n=8);eye(f,60+sd*42,86,7,ac,(120,60,30))
    if 'tent' in M or 'eels' in M:
        for k,(x,dx) in enumerate(((44,-22),(52,-8),(68,10),(76,24))):tentacle(f,x,150,dx+s*2,72,30,6,'violet' if 'tent' in M else 'sick',k*1.7,7,(190,150,210) if 'tent' in M else None)
    if 'arms' in M:
        for sd in(-1,1):
            f.part([(60+sd*20,84),(60+sd*30,80),(60+sd*46,98-s*2),(60+sd*52,124),(60+sd*46,126),(60+sd*38,104),(60+sd*22,98)],'coat',bias=.05);circ(f,[(60+sd*49,128,5)],'skin')
            f.part([(60+sd*18,74),(60+sd*30,70),(60+sd*46,60),(60+sd*50,36+s*2),(60+sd*44,34+s*2),(60+sd*40,54),(60+sd*22,84)],'coat',bias=.05);circ(f,[(60+sd*47,31+s*2,5)],'skin')
    if 'antlers' in M:
        for sd in(-1,1):
            im=Image.new('1',(W,H));d=ImageDraw.Draw(im);p=[(60+sd*7,26),(60+sd*18,14),(60+sd*34,8),(60+sd*42,-2)];d.line(p,fill=1,width=4);d.line([p[1],(60+sd*16,0)],fill=1,width=3);d.line([p[2],(60+sd*30,-2)],fill=1,width=3);d.line([p[2],(60+sd*46,14)],fill=1,width=3);pm(f,np.array(im),'wood',bias=.1)
    if 'longlegs' in M:pass
    if 'fishtail' in M:f.part([(76,150),(92,172),(104,196),(118,186),(112,206),(118,222),(100,212),(84,196),(70,170)],'sick',bias=-.25)
    if 'swarm' in M:
        R=np.random.default_rng(3+s);ac([(60+R.normal(0,26),26+R.normal(0,20)) for _ in range(120)],(20,18,14));ac([(60+R.normal(0,28),26+R.normal(0,22)) for _ in range(60)],(206,158,60))
def heads(f,M,smoke,P,ac):
    r=RAMP['skin'];nh=lambda **k:g.head(f,60,24,cig=k.pop('cig',smoke),eye=k.pop('eye',(214,216,204) if not P('specs') else None),**k)
    if 'headtray' in M or 'swarm' in M or 'hands' in M:
        f.part([(55,54),(65,54),(66,66),(54,66)],'gore');ac([(x,54) for x in range(56,65)],(236,150,140));ac([(60,55),(59,55)],BONE)
        if 'swarm' in M:circ(f,[(60,42,9)],'black')
        return
    if 'bigeye' in M:
        f.part([(55,50),(65,50),(66,66),(54,66)],'gore',bias=-.1);eye(f,60,34,17,ac,(150,110,40),(3,1));ac([(60+16*np.cos(a)*q,34+16*np.sin(a)*q) for a in(.7,2.4,3.6,5.2) for q in np.linspace(.62,1,7)],(200,70,60));return
    if 'goathead' in M:
        f.part([(54,50),(68,50),(68,68),(52,68)],'fur',bias=-.3)
        f.part([(50,28),(56,20),(66,20),(71,28),(76,44),(80,56),(74,62),(66,60),(58,46),(51,40)],'fur',bias=-.15,n=6)
        for sd,x in((-1,53),(1,67)):
            im=Image.new('1',(W,H));ImageDraw.Draw(im).line([(x,22),(x+sd*8,8),(x+sd*20,6),(x+sd*26,16)],fill=1,width=4);pm(f,np.array(im),'bone',bias=-.1)
        f.part([(49,30),(38,34),(44,40),(52,36)],'fur',bias=-.3)
        for x in(57,68):ac([(x+i,32+j) for i in range(5) for j in range(3)],(226,180,60));ac([(x+i,33) for i in range(5)],INK)
        ac([(76,56),(77,56),(74,60),(75,60),(76,60)],INK);f.part([(66,60),(74,61),(70,78)],'fur',bias=-.2);return
    if 'flame' in M:
        f.part([(50,30),(55,24),(65,24),(70,30),(71,48),(66,58),(66,68),(54,68),(54,58),(49,48)],'tooth',bias=-.05)
        for x in(54,64):ac([(x+i,39+j) for i in range(4) for j in range(3)],(60,40,24))
        ac([(58+i,50) for i in range(5)],(90,60,36));ac([(60,y) for y in range(17,25)],INK)
        for y in range(18):
            w=5.5*np.sin(np.pi*(y+2)/20)**.8;ac([(60+x+np.sin(y*.6)*1.2,1+y) for x in np.arange(-w,w+.5)],(226,110,40));ac([(60+x+np.sin(y*.6)*1.2,1+y) for x in np.arange(-w*.5,w*.5+.4)] if y>6 else [],(255,226,150))
        return
    if 'floss' in M:
        f.part([(55,50),(65,50),(66,70),(54,70)],'wood',bias=.1);circ(f,[(60+18*np.cos(a)*q,30+17*np.sin(a)*q,9) for a in np.linspace(0,6.1,9) for q in(.4,.85)],'pink',n=12,bias=.05);ac([(53,30),(54,30),(66,30),(67,30),(53,31),(67,31),(54,31),(66,31)],INK);ac([(56+i,38+(i in(2,3,4,5))) for i in range(8)],(120,30,60));return
    if 'cowhead' in M:
        f.part([(53,50),(68,50),(69,68),(51,68)],'chalk',bias=-.2);f.part([(47,26),(53,19),(68,19),(74,26),(72,42),(70,56),(66,63),(55,63),(51,56),(49,42)],'chalk',n=3,bias=-.05);f.part([(47,26),(54,20),(58,34),(52,42),(48,38)],'black',bias=.2);f.part([(51,50),(70,50),(71,58),(66,64),(55,64),(50,58)],'pink',bias=-.05);ac([(55,56),(56,56),(65,56),(66,56),(55,57),(66,57)],INK)
        for sd,x in((-1,48),(1,73)):f.part([(x,28),(x+sd*14,25),(x+sd*15,31),(x+sd*3,35)],'chalk',bias=-.25);f.part([(x-sd,22),(x+sd*8,16),(x+sd*10,7),(x+sd*12,16),(x+sd*2,25)],'bone')
        for x in(53,66):ac([(x+i,36+j) for i in range(4) for j in range(3)],INK);ac([(x+1,36)],(255,255,255))
        return
    if 'shroom' in M:
        f.part([(53,38),(67,38),(69,68),(51,68)],'bone',bias=-.15);f.part([(34,38),(38,24),(50,14),(66,13),(80,22),(87,37),(76,43),(60,40),(44,43)],'gore',n=5);ac([(x+i,y+j) for x,y in((46,26),(58,19),(70,27),(78,34),(54,32)) for i in range(4) for j in range(3)],BONE)
        for x in(55,63):ac([(x,48),(x+1,48),(x,49),(x+1,49)],INK)
        ac([(58+i,55+(i in(0,5))*-1) for i in range(6)],INK);return
    if 'glow' in M:
        circ(f,[(60,40,13),(60,52,8)],'sick',bias=.3);ac([(55,38),(56,38),(64,38),(65,38),(55,39),(64,39)],(255,255,230));ac([(57+i,48) for i in range(7)],(255,255,230));return
    if 'noface' in M:
        nh(eye=None,cig=False);f.part([(51,32),(69,32),(70,46),(66,54),(62,58),(58,58),(54,54),(50,46)],'skin',bias=.12);ac([(56+i,51) for i in range(9)],INK);ac([(56+i,50+j) for i in range(0,9,2) for j in(0,2)],BONE)
        if smoke:ac([(66+k,51+k//4) for k in range(8)],(226,220,204));ac([(74,53),(75,53)],(255,150,60))
        return
    nh(eye=None if 'skull' in M or 'bar' in M or 'crabeyes' in M else ((214,216,204) if not P('specs') else None))
    if 'skull' in M:
        f.part([(50,28),(54,21),(66,21),(71,28),(71,40),(67,48),(66,56),(54,56),(53,48),(49,40)],'tooth',bias=-.12)
        for x in(52,62):ac([(x+i,34+j) for i in range(7) for j in range(7) if (i not in(0,6) or j not in(0,6))],INK);ac([(x+3,38)],(230,60,30))
        ac([(60,43),(59,44),(61,44),(59,45),(61,45)],INK);ac([(55+i,51+j) for i in range(0,11,2) for j in range(5)],INK);ac([(55+i,53) for i in range(11)],INK)
        if smoke:ac([(65+k,53+k//4) for k in range(9)],(226,220,204));ac([(74,55),(75,55)],(255,150,60))
GOLDY=(232,184,72)
def hat(f,k,ac,dx=0,dy=0):
    q=lambda p,r,**a:f.part([(x+dx,y+dy) for x,y in p],r,**a);r={'tan':'felt','cavalry':'black'}.get(k,'black');b=.12 if r=='black' else 0;A=lambda p,c:ac([(x+dx,y+dy) for x,y in p],c)
    band=lambda y,x0,x1,c:A([(x,y+j) for x in range(x0,x1) for j in(0,1)],c)
    if k in('stetson','tan','cavalry'):
        q([(46,31),(48,15),(53,9),(60,13),(67,9),(72,15),(75,31)],r,bias=b);q([(27,23),(34,28),(46,31),(75,31),(87,28),(94,23),(92,31),(80,37),(60,39),(41,37),(29,31)],r,bias=b+.1);band(28,48,74,GOLDY if k=='cavalry' else (150,36,28) if k=='stetson' else (74,40,20))
        if k=='cavalry':A([(56+i,17+i//2) for i in range(10)]+[(65-i,17+i//2) for i in range(10)],GOLDY)
    if k=='gaucho':q([(47,31),(49,18),(72,18),(74,31)],r,bias=b);q([(28,30),(93,30),(95,33),(88,36),(33,36),(26,33)],r,bias=b+.1);band(28,48,74,(190,180,150))
    if k=='sombrero':q([(49,28),(54,8),(60,3),(66,8),(72,28)],'felt');q([(16,20),(22,29),(48,30),(73,30),(99,29),(105,20),(104,31),(86,39),(35,39),(18,31)],'felt',bias=.05);band(26,50,72,(170,40,30));A([(20+i*6,31+(1 if 3<i<11 else 0)) for i in range(14)],GOLDY)
    if k=='derby':q([(48,31),(48,20),(54,13),(67,13),(73,20),(73,31)],r,bias=b);q([(39,27),(47,31),(74,31),(82,27),(81,32),(72,35),(49,35),(40,32)],r,bias=b+.1);band(28,48,74,(110,96,74))
    if k=='bonnet':q([(43,60),(40,30),(46,16),(60,10),(75,16),(81,30),(78,60),(71,54),(72,34),(66,26),(54,26),(49,34),(50,54)],'dust',bias=.12);A([(60+i,62+abs(i)//3) for i in range(-9,10)],(150,36,28))
    if k=='widowhat':q([(50,27),(52,15),(69,15),(71,27)],'black',bias=.12);q([(32,22),(48,27),(73,27),(90,20),(88,31),(66,34),(36,32)],'black',bias=.2);circ(f,[(74+dx,20+dy,4),(78+dx,24+dy,3)],'clothr')
GEAR={};WHAT={}
for l in open('west.txt'):
    a=l.rstrip().split('|');WHAT[a[0]]=a[2];GEAR[a[0]]=set(a[3].split(','))
def gear(f,g,X,s,ac,ln,sp):
    pt=lambda p,r,**k:f.part([(X(x),y) for x,y in p],r,**k);body=sp.split('|')[1]
    if 'duster' in g:
        for sd in(-1,1):pt([(60+sd*7,64),(60+sd*17,63),(60+sd*26,74),(60+sd*20,112),(60+sd*31,202),(60+sd*12,204),(60+sd*13,112)],'dust',bias=.05)
        pt([(46,64),(58,70),(48,84)],'dust',bias=.2);pt([(74,64),(62,70),(72,84)],'dust',bias=.1)
    if 'vest' in g:
        for sd in(-1,1):pt([(60+sd*3,96),(60+sd*12,66),(60+sd*20,68),(60+sd*19,126),(60+sd*4,132)],'hide',bias=-.05)
        ac([(60,100+k*8) for k in range(4)],GOLDY)
    if 'chaps' in g:
        for sd in(-1,1):
            pt([(60+sd*2,146),(60+sd*19,142),(60+sd*21,212),(60+sd*3,210)],'hide',bias=.02);ac([(X(60+sd*(22+k%2)),150+k*4+j) for k in range(15) for j in(0,1)],(120,76,40))
    if 'poncho' in g:
        pt([(44,61),(77,61),(94,92),(101,124),(80,138),(60,146),(40,138),(19,124),(27,92)],'clothr',bias=-.1)
        for y0,c in((92,(214,180,110)),(96,(40,70,74)),(112,(214,180,110)),(116,(40,70,74)),(120,(214,180,110))):ac([(x,y0+(12-abs(x-60)*.3)+(x//3%2)*2+j) for x in range(26 if y0<100 else 24,95 if y0<100 else 97) for j in(0,1)],c)
    if 'shawl' in g:pt([(45,60),(76,60),(90,80),(84,98),(60,122),(37,98),(31,80)],'clothr',bias=-.25);ac([(x,98+(24-abs(x-60)*1.0)*.95+j) for x in range(38,84,2) for j in range(4)],(170,60,44))
    if 'bandol' in g:
        for a in((44,70,80,126),(76,70,40,126)):
            f.part([(a[0]-4,a[1]),(a[0]+4,a[1]-3),(a[2]+4,a[3]),(a[2]-4,a[3]+3)],'hide');n=11;ac([(a[0]+(a[2]-a[0])*k/n+i,a[1]+(a[3]-a[1])*k/n+j) for k in range(1,n) for i in(0,1) for j in(-1,0,1)],GOLDY)
    if 'sleeve' in g:ac([(30+i,96+j) for i in range(9) for j in range(3)],(150,36,28))
    if 'gunbelt' in g:
        y=128;pt([(39,y-2),(60,y+4),(81,y-3),(82,y+4),(60,y+12),(39,y+5)],'hide',bias=.12);ac([(X(x),y+1+(3 if 48<x<72 else 0)+j) for x in list(range(42,55,3))+list(range(67,80,3)) for j in(0,1,2)],GOLDY);ac([(57+i,y+4+j) for i in range(7) for j in range(5) if i in(0,6) or j in(0,4)],GOLDY)
        pt([(76,y+3),(87,y+1),(88,y+20),(84,y+34),(78,y+33)],'hide',bias=.05);pt([(78,y+3),(80,y-7),(86,y-9),(88,y-4),(85,y+3)],'tooth',bias=-.1);ac([(X(82)+i,y+36) for i in(-1,0,1)],(120,76,40))
    if 'rope' in g:
        for r in(9,11,13):ac([(X(37)+r*.7*np.cos(a),138+r*np.sin(a)) for a in np.linspace(0,6.3,70)],(176,142,88))
    if 'knife' in g:ln((X(42),124),(X(38),146),(190,200,206),3);ln((X(43),114),(X(42),123),(120,76,40),3)
    if 'chain' in g:ac([(X(x),110+8*np.sin((x-48)/24*np.pi)+j) for x in range(48,73) for j in(0,1) if x%3],GOLDY);ac([(60,96),(60,104),(60,88)],GOLDY)
    if 'star' in g:ac([(70+i,86+j) for i,j in((0,-5),(0,-4),(-1,-3),(0,-3),(1,-3),(-5,-1),(-4,-1),(-3,-1),(-2,-1),(-1,-1),(0,-1),(1,-1),(2,-1),(3,-1),(4,-1),(5,-1),(-1,-2),(0,-2),(1,-2),(-3,0),(-2,0),(-1,0),(0,0),(1,0),(2,0),(3,0),(-2,1),(-1,1),(0,1),(1,1),(2,1),(-3,2),(-2,2),(2,2),(3,2),(-3,3),(3,3))],GOLDY)
    if 'kerch' in g or 'kerchy' in g:
        r='clothr' if 'kerch' in g else 'clothy';f.part([(48,58),(73,58),(75,66),(67,72),(60,84),(54,72),(46,66)],r,bias=.05);ac([(54+k*4,65+(k%2)*4) for k in range(4)],(240,226,196))
    if 'mask' in g:f.part([(49,42),(72,42),(72,54),(61,72),(49,54)],'clothr',bias=.1)
    if 'cameo' in g:circ(f,[(60,68,3)],'tooth')
    if 'noose' in g:
        ln((48,62),(73,62),(190,158,100),3);ln((66,64),(68,100),(190,158,100),2);ac([(65+i,66+k*3) for k in range(5) for i in range(5)],(130,100,58))
    if 'spurs' in g and body not in('gown','robe'):
        for sd in(-1,1):x=60+sd*8+s*5*sd;ac([(x-8*1,216),(x-9,217),(x-7,217),(x-8,217),(x-8,218),(x-9,215),(x-7,215)]+[(x-6+i,214) for i in range(13)],GOLDY)
def after(f,M,X,s,ac,ln,hx,hy,smoke):
    gear(f,f.gear,X,s,ac,ln,f.sp)
    if f.hatk!='-':hat(f,f.hatk,ac)
    if 'clown' in M:
        f.part([(50,30),(70,30),(71,46),(66,56),(55,56),(50,46)],'chalk',bias=.1);circ(f,[(60,43,4)],'clothr',bias=.4);circ(f,[(47,34,6),(44,40,5),(74,34,6),(77,40,5)],'clothr',n=5)
        for x in(54,65):ac([(x+i,36+j) for i in range(2) for j in range(3)],INK);ac([(x,33+j) for j in(0,1,7,8)],(60,90,160))
        ac([(53+i,49+(2 if 3<i<11 else 0)+j) for i in range(15) for j in(0,1,2)],(190,40,34));ac([(56+i*2,51) for i in range(5)],BONE)
    if 'lampcap' in M:
        f.part([(47,32),(48,22),(54,16),(66,16),(73,22),(74,32)],'hide',bias=.1);f.part([(45,31),(76,31),(78,34),(43,34)],'hide',bias=.2);circ(f,[(60,24,5)],'gold',bias=.4);ac([(59+i,23+j) for i in range(3) for j in range(3)],(255,250,220))
        for k in range(6):ac([(60+(k-2.5)*(2+j*.5),16-j) for j in range(2,15,2)],(255,224,130))
    if 'cage' in M:
        im=Image.new('1',(W,H));ImageDraw.Draw(im).ellipse((43,76,78,124),fill=1);pm(f,np.array(im),'black',bias=-.3);circ(f,[(60,104,6),(64,98,4)],'gold',bias=.35);ac([(68,98),(69,98),(69,99)],(220,110,40));ac([(65,97)],INK);[ac([(x,100-int(23*np.sqrt(max(0,1-((x-60)/18)**2)))+k) for k in range(int(46*np.sqrt(max(0,1-((x-60)/18)**2))))],(196,186,150)) for x in range(45,78,5)];ac([(44+i,100) for i in range(34)],(196,186,150))
    if 'gold' in M:
        R=np.random.default_rng(12)
        for k in range(9):
            x,y=X(46+R.random()*30),66+R.random()*20
            for j in range(26):
                circ(f,[(x,y,1.7 if j%5 else 2.6)],'gold',bias=.15) if j%2==0 else None;x+=R.normal(0,2.2);y+=3.4
        circ(f,[(X(84),118,6),(X(86),128,5)],'gold',bias=.2);ac([(56,40),(57,40),(58,42),(58,43),(66,48),(67,49)],(250,220,120))
    if 'cart' in M:
        f.L=[(m&(np.mgrid[:H,:W][0]/K<176),a,b) for m,a,b in f.L];f.part([(26,142),(94,142),(86,204),(34,204)],'steel',bias=.1);f.part([(23,138),(97,138),(97,146),(23,146)],'steel',bias=.35);ac([(30+i*12,150+j*3) for i in range(6) for j in range(17)],(40,44,48));circ(f,[(40,212,11),(80,212,11)],'black',bias=.3);circ(f,[(40,212,5),(80,212,5)],'steel',bias=.3);addhead(f,82,112,1)
    if 'hookup' in M:
        for k in range(24):ac([(60,k*1.0-2),(61,k*1.0-2)],(150,160,166))
        ln((60,20),(72,30),(190,200,206),3);ln((72,30),(74,64),(190,200,206),3);ln((74,64),(66,74),(190,200,206),3);circ(f,[(66,75,3)],'gore',bias=.3)
        for sd in(-1,1):ac([(60+sd*20+np.sin(k*.4),70+k*3) for k in range(30)],(150,44,42))
    if 'feather' in f.gear:tentacle(f,68,24,16,-22,16,3.4,'clothr',.5,2)
    if 'eyes' in M:[eye(f,x,y,r,ac) for x,y,r in((52,38,3),(59,35,3),(67,38,3),(54,46,2),(63,44,3),(70,45,2),(58,52,2),(66,52,2),(61,29+4,2))]
    if 'eyes3' in M:[eye(f,x,y,3,ac) for x,y in((54,38),(61,37),(68,38))]
    if 'belly' in M:mouth(f,60,122,17,15,ac)
    if 'teethcoat' in M:ac([(X(46)+i*7+k,82+j*22+m) for i in range(5) for j in range(1) for k in range(3) for m in range(4)],BONE);ac([(X(44)+i*7+k,150+m) for i in range(6) for k in range(3) for m in range(4)],BONE)
    if 'eels' in M:
        for sd in(-1,1):tentacle(f,60+sd*28,130,sd*14,34,22,4,'sick',sd+s,5);
        tentacle(f,64,68,18,-22,18,3.5,'sick',1,4,curl=.6)
    if 'eggs' in M:circ(f,[(50,108,7),(62,104,8),(73,110,7),(46,120,7),(58,119,8),(70,122,8),(52,132,7),(65,134,8),(76,132,6),(58,145,7),(70,146,6)],'sick',bias=-.1,n=3);[eye(f,x,y,2,ac,INK) for x,y in((62,104),(52,132),(70,122))]
    if 'tongue' in M:tentacle(f,60,51,26,62+s*3,46,4,'gore',.4,7);ac([(84,112+j) for j in range(5)],BONE)
    if 'headtray' in M:
        addhead(f,hx-7,hy-46);hat(f,'gaucho',ac,hx-67,hy-70)
    if 'antenna' in M:ln((66,16),(80,-2),(130,146,152));ac([(80,0),(81,1),(80,1),(79,1)],(230,60,30))
    if 'brain' in M:circ(f,[(53,22,5),(59,17,6),(66,18,6),(70,23,4),(62,23,6)],'gore',n=4,bias=.05);ac([(56,19),(57,20),(58,20),(60,22),(61,21),(63,19),(64,20),(66,22),(67,21)],(90,24,26));ln((50,27),(71,27),(224,150,140))
    if 'bubbles' in M:ac([(62+np.cos(a)*r+k,8+np.sin(a)*r) for k,r in((-8,2),(6,3),(12,1.5)) for a in np.linspace(0,6.2,12)],SICK)
    if 'gills' in M:ac([(54+i,62+j*3+i*.3) for j in range(3) for i in range(5)]+[(63+i,62+j*3-i*.3+1) for j in range(3) for i in range(5)],GORE)
    if 'fishface' in M:
        circ(f,[(50,38,5),(70,38,5)],'eye');ac([(50+i,38+j) for i in(-1,0,1) for j in(-1,0,1)]+[(70+i,38+j) for i in(-1,0,1) for j in(-1,0,1)],INK);f.part([(50,48),(70,48),(73,53),(66,59),(54,59),(47,53)],'sick',bias=-.05);ac([(50+i,53) for i in range(21)],INK);ac([(50+i,52+(i//2%2)*2) for i in range(0,21,2)],BONE)
    if 'nest' in M:
        R=np.random.default_rng(5);f.part([(40,28),(46,20),(75,20),(81,28),(74,34),(48,34)],'wood',n=5)
        ac([(44+R.random()*34,20+R.random()*12) for _ in range(50)],(116,88,54))
        for x in(50,60,70):circ(f,[(x,16+abs(x-60)*.15,4)],'black');ac([(x+4,16),(x+5,16),(x+6,17)],(230,170,60));ac([(x+1,14),(x+1,15)],(255,240,200))
    if 'claw' in M or 'claws' in M:
        for sd in((1,) if 'claw' in M else(-1,1)):
            x=60+sd*37;y=128;circ(f,[(x,y+4,10),(x+sd*2,y+12,9)],'gore',bias=.05);f.part([(x-7,y+14),(x-10,y+30),(x-3,y+40),(x,y+30),(x-1,y+16)],'gore',bias=.1);f.part([(x+7,y+14),(x+11,y+28),(x+6,y+40),(x+3,y+30),(x+2,y+16)],'gore',bias=-.05)
    if 'crabeyes' in M:
        for sd in(-1,1):ln((60+sd*5,32),(60+sd*9,12 if 'claws' in M else 34),(150,60,54),2);eye(f,60+sd*9,11 if 'claws' in M else 37,5 if 'claws' in M else 6,ac,(20,16,14) if 'claws' in M else (150,30,20))
        if 'claws' in M:ac([(54+i,49+(i%3)) for i in range(13)],(230,120,100))
    if 'beam' in M:
        for k in range(38):ac([(78+k,34+j) for j in range(int(-2-k*.22),int(3+k*.22)) if (j+k)%2],(198,180,120))
    if 'roots' in M:
        for a,b_ in(((46,80),(40,110)),((40,110),(46,140)),((74,90),(80,130)),((56,160),(52,190))):ln(a,b_,(120,92,56),2)
        tentacle(f,64,36,16,-14,14,2,'gore',0,3)
    if 'ribs' in M:
        im=Image.new('1',(W,H));ImageDraw.Draw(im).ellipse((44,72,77,134),fill=1);pm(f,np.array(im),'gore',bias=-.2)
        for k in range(6):f.part([(46+k*.6,78+k*8),(58,75+k*8),(58,78+k*8),(46+k*.6,82+k*8)],'tooth',bias=-.05);f.part([(75-k*.6,78+k*8),(63,75+k*8),(63,78+k*8),(75-k*.6,82+k*8)],'tooth',bias=-.15)
        ac([(60+i,y) for y in range(74,132) for i in(0,1)],BONE)
    if 'barn' in M:
        R=np.random.default_rng(9)
        for _ in range(15):
            x,y=X(44+R.random()*34),78+R.random()*80;r=2.5+R.random()*3;circ(f,[(x,y,r)],'tooth',bias=-.18);ac([(x,y),(x+1,y),(x,y+1)],(230,170,60) if R.random()<.35 else INK)
    if 'inkeyes' in M or 'coateyes' in M:
        for k,(x,y) in enumerate(((49,84),(71,82),(60,98),(47,112),(73,116),(58,128),(70,142),(48,146))[:8 if 'coateyes' in M else 5]):eye(f,x,y,4,ac,[(60,140,170),(190,40,30),(120,180,70)][k%3],((k%3)-1,0))
    if 'tentface' in M:
        for k in range(7):tentacle(f,49+k*3.6,50,(k-3)*4+s,34+(k%3)*9,26,3.4,'sick',k*1.3+s*.4,5,(200,240,160))
        [eye(f,x,38,3,ac,(230,170,40)) for x in(54,66)]
    if 'voideyes' in M:[eye(f,x,y,2,ac,(230,170,40)) for x,y in((60,32),(51,44),(69,44))]
    if 'melt' in M or 'drip' in M:
        ra='tooth' if 'drip' in M else 'sick';circ(f,[(60+k*7,222+abs(k)*.4,6) for k in range(-6,7)],ra,bias=-.15)
        for x,l in((40,60),(50,34),(63,70),(76,48),(84,30)):tentacle(f,x,170-l*.4,0,l,16,3.6,ra,x,1.5)
        if 'melt' in M:tentacle(f,53,44,-3,24,12,3,'sick',0,1);circ(f,[(66,46,4)],'eye');ac([(66,47),(67,47),(66,48)],INK)
    if 'lungpet' in M:
        f.L=f.L;circ(f,[(22,204,12),(30,198,10),(16,212,9),(28,212,10)],'gore',n=7);[ac([(18+i*8,220+j) for j in range(4)],GORE) for i in range(3)];eye(f,14,204,3,ac);eye(f,22,199,3,ac);ac([(10+i,212) for i in range(8)],INK)
        for k in range(30):ac([(32-k*.03+k*.0,196-k*2)],(120,64,40))
    if 'heldarm' in M:
        f.part([(hx-4,hy-6),(hx+4,hy-6),(hx+6,hy-40),(hx-2,hy-42)],'face');[ln((hx-2+k*2.4,hy-42),(hx-5+k*4,hy-54+abs(k-1.5)*2),RAMP['skin'][3],2) for k in range(4)];circ(f,[(hx,hy-3,4)],'gore')
    if 'neck' in M or 'long2' in M:f.shift=28 if 'neck' in M else 0
    if 'doorlit' in M or 'door' in M:
        f.part([(47,82),(73,82),(73,136),(47,136)],'wood',bias=.05);im=Image.new('1',(W,H));ImageDraw.Draw(im).rectangle((52,87,69,132),fill=1);yy,xx=np.nonzero(np.array(im));ac(list(zip(xx/K,yy/K)),(222,150,60));ac([(58+i,100+j) for i in range(5) for j in range(32) if j>6 or abs(i-2)<2],INK);f.part([(69,86),(82,80),(82,140),(69,133)],'wood',bias=-.1);ac([(79,110),(80,110),(79,111)],(232,184,60))
    if 'bloom' in M:
        for x,y,r in((44,28,8),(54,14,9),(68,12,9),(78,26,8),(60,24,8),(48,42,6),(74,42,6)):circ(f,[(x+r*.6*np.cos(a),y+r*.6*np.sin(a),r*.5) for a in np.linspace(0,5.2,6)],'gore' if x%4 else 'violet',bias=.1);eye(f,x,y,max(2,r*.32),ac,(60,120,40))
        [tentacle(f,x,176,d,48,16,2.4,'sick',x,4) for x,d in((44,-14),(60,4),(76,16))]
    if 'worms' in M:
        R=np.random.default_rng(6)
        for k in range(12):x,y=50+R.random()*22,62+R.random()*24;tentacle(f,x,y,R.normal(0,16),R.normal(0,16),13,2.2,'gore',k,4)
        for sd in(-1,1):[tentacle(f,60+sd*29,136,sd*(4+k*5),16+k*3,12,2,'gore',k,3) for k in range(3)]
        tentacle(f,57,37,-14,-8,12,2,'gore',1,3);tentacle(f,66,38,12,-10,12,2,'gore',2,3)
    if 'cheeks' in M:circ(f,[(51,49,7),(70,49,7)],'gore',bias=.05)
    if 'jar' in M:
        im=Image.new('1',(W,H));ImageDraw.Draw(im).rounded_rectangle((42,12,78,64),6,fill=1);m=np.array(im);e=m&~(np.roll(m,3,0)&np.roll(m,-3,0)&np.roll(m,3,1)&np.roll(m,-3,1));yy,xx=np.nonzero(e);ac(list(zip(xx/K,yy/K)),(120,160,140));yy,xx=np.nonzero(m);ac([(x,y) for x,y in zip(xx/K,yy/K) if (x+y)%3==0 and y>20],(46,84,58));f.part([(44,6),(76,6),(76,13),(44,13)],'steel');ac([(46,y) for y in range(18,44)],(200,230,210))
    if 'slip' in M:f.part([(56,34),(72,32),(77,48),(74,64),(66,70),(60,62)],'skin',bias=.2);ac([(62+i,42+j) for i in range(4) for j in range(2)]+[(70+i,41+j) for i in range(4) for j in range(2)]+[(65+i,57) for i in range(7)],INK);ac([(52+k*.2,34+k) for k in range(24)],GORE);eye(f,54,38,3,ac)
    if 'stack0' in M or 'peek' in M or 'stack' in M:
        for k,y in enumerate((112,) if 'stack' not in M else (100,150)):
            circ(f,[(60,y+2,13)],'black',bias=-.3);addhead(f,60,y-14,1)
    if 'casemouth' in M:mouth(f,hx,hy+23,14,8,ac);eye(f,hx-8,hy+11,3,ac);eye(f,hx+7,hy+11,3,ac)
    if 'casetent' in M:
        for k in range(4):tentacle(f,hx-2+k*2,hy+36,-10+k*9,-24+k*10,18,3,'violet',k*2+s,5,(190,150,210))
        eye(f,hx,hy+46,4,ac,(230,170,40))
    if 'hairy' in M:
        for k in range(22):tentacle(f,44+k*1.6,18+abs(k-11)*1.2,(k-11)*3.4+s*2,70+(k*37%50),22,2.2,'black',k,6);
        ac([(48+k*1.2,30+(k*13%60)) for k in range(24)],(60,64,74));ln((92,60),(100,42),(170,180,186));ln((98,60),(93,42),(170,180,186))
    if 'hands' in M:
        for k,(x,y) in enumerate(((22,70),(98,66),(16,104),(104,102),(28,136),(94,140),(60,26))):
            y+=int(2*np.sin(k*2+s*2));circ(f,[(x,y,5)],'skin',bias=.22);[ln((x-4+q*2.6,y-3),(x-6+q*4,y-11+abs(q-1.5)),RAMP['skin'][3],2) for q in range(4)];ln((x-4,y+1),(x-9,y-3),RAMP['skin'][3],2)
        f.nohead=True
    if 'palmeye' in M:circ(f,[(hx+3,hy-14,8)],'skin',bias=.2);[ln((hx-3+q*4,hy-20),(hx-6+q*6,hy-32),RAMP['skin'][3],2) for q in range(4)];eye(f,hx+3,hy-14,5,ac,(150,90,190))
    if 'poles' in M:
        for a,b_ in(((30,60),(30,176)),((90,56),(90,180)),((22,84),(100,84)),((22,124),(100,124)),((22,160),(100,160)),((30,84),(90,124))):ln(a,b_,(134,140,142),2)
        ac([(x+i,y+j) for x in(30,90) for y in(84,124,160) for i in(-1,0,1,2) for j in(-1,0,1,2)],(190,140,50));circ(f,[(66,104,4)],'gore')
    if 'inktears' in M:
        for x in(55,65):tentacle(f,x,42,(x-60)*2,120,40,2.6,'black',x,3);ac([(x+(x-60)*.02*k+1,44+k) for k in range(0,110,2)],(84,96,120))
        circ(f,[(60,224,16)],'black',bias=.2)
    if 'swords' in M:
        for a,b_ in(((18,88),(102,104)),((24,132),(98,112)),((40,58),(82,150)),((92,70),(34,150)),((14,110),(104,126)),((60,20),(64,70))):ln(a,b_,(176,190,196));ac([(a[0]+i,a[1]+j) for i in(-1,0,1,2) for j in(-2,-1,0,1,2)],(190,140,50))
        [circ(f,[(x,y,2)],'gore') for x,y in((52,95),(60,122),(68,100),(56,110),(64,86))]
    if 'weed' in M:[tentacle(f,x,62+k*6,d,40,16,2,'sick',k,4) for k,(x,d) in enumerate(((48,-8),(56,4),(70,8),(76,14)))]
    if 'spoon' in M:ac([(30,140+k) for k in range(18)],(190,200,204));circ(f,[(30,160,4)],'steel',bias=.1)
    if 'holes9' in M:f.holes=[(48,82,5),(66,78,4),(58,96,6),(74,100,5),(46,110,5),(62,116,6),(76,124,4),(52,130,5),(66,138,5)]
    if 'holes' in M or 'holes2' in M:
        for x,y in((50,86),(70,92),(56,110),(74,124),(48,134),(64,142)):circ(f,[(x,y,4)],'black',bias=-.4);ac([(x+4*np.cos(a),y+4*np.sin(a)) for a in np.linspace(0,6.2,20)],(190,140,50) if 'holes' in M else (190,170,130))
        if 'holes2' in M:
            for x,y in((44,74),(78,80),(82,108),(40,104),(66,64),(52,146),(74,146)):circ(f,[(x,y,6)],'gore',bias=.05,n=x);ac([(x-2,y-2),(x+2,y-1),(x,y+1)],BONE)
    if 'lure' in M:
        c=[(62+34*np.sin(t*1.7),22-26*np.sin(t*2.4)*(1-t*.2)+t*14) for t in np.linspace(0,1,40)];circ(f,[(x,max(2,y),1.6) for x,y in c],'gore',bias=-.1);x,y=c[-1];y=max(4,y);circ(f,[(x,y,6)],'sick',bias=.5);ac([(x+i,y+j) for i in(-1,0,1) for j in(-1,0,1)],(250,255,220))
    if 'bar' in M:ac([(44+i,35+j) for i in range(34) for j in range(8)],INK);ac([(44+i,34) for i in range(34)]+[(44+i,43) for i in range(34)],(90,92,96));ac([(X(42)+i,y+j) for i in range(20,38) for y in(92,) for j in range(6)],INK);ac([(X(42)+i,y) for i in range(20,38) for y in(91,98)],(90,92,96))
    if 'dogman' in M:
        f.part([(98,190),(116,190),(118,206),(98,208)],'brown',n=2,bias=.1);[f.part([(x,204),(x+3,204),(x+3,222),(x,222)],'brown') for x in(99,104,110,114)];addhead(f,102,164,1)
        f.part([(92,166),(97,163),(95,178)],'brown');f.part([(112,166),(107,163),(110,178)],'brown');circ(f,[(66,41,3)],'black',bias=.2)
    if 'propeller' in M:
        t=.5+s*.9;[f.part([(60+np.cos(t+a)*4-np.sin(t+a)*3,104+np.sin(t+a)*4+np.cos(t+a)*3),(60+np.cos(t+a+.12)*44,104+np.sin(t+a+.12)*44),(60+np.cos(t+a-.12)*44,104+np.sin(t+a-.12)*44),(60+np.cos(t+a)*4+np.sin(t+a)*3,104+np.sin(t+a)*4-np.cos(t+a)*3)],'wood',bias=.2) for a in(0,np.pi)];circ(f,[(60,104,7)],'gore');circ(f,[(60,104,4)],'steel',bias=.2)
    if 'sackhands' in M:
        for x,y in((8,100),(22,92),(38,108),(12,132),(32,140)):circ(f,[(x,y,4)],'brown',bias=.3);[ln((x-3+q*2,y-2),(x-4+q*2.6,y-8),RAMP['brown'][4]) for q in range(4)]
    if 'twohead' in M:
        addhead(f,82,34)
        ac([(79+i,58+j) for i in range(8) for j in range(4)],(40,6,8));ac([(79+i,58) for i in range(0,8,2)],BONE)
    if 'jaw' in M:ac([(55,y) for y in range(46,58)]+[(66,y) for y in range(46,58)],INK);ac([(56+i,51+j) for i in range(10) for j in range(3)],(40,6,8));ac([(56+i,51) for i in range(10)],BONE);circ(f,[(51,46,3),(70,46,3)],'gore',bias=.1)
    if 'longlegs' in M:f.stretch=60
    if 'stitch' in M:
        for x0,y0,x1,y1 in((52,40,52,56),(44,80,76,100),(60,100,58,170),(40,130,80,126)):
            ln((x0,y0),(x1,y1),(190,170,130));n=max(abs(x1-x0),abs(y1-y0))//5
            for k in range(n):x,y=x0+(x1-x0)*k/n,y0+(y1-y0)*k/n;ac([(x-2,y-1),(x-1,y),(x+1,y),(x+2,y+1)],(190,170,130))
    if 'paper2' in M:f.part([(hx-16,hy-22),(hx+8,hy-24),(hx+10,hy+2),(hx-14,hy+4)],'tooth',bias=-.2);ac([(hx-12+k,hy-10+4*np.sin(k*.6)) for k in range(18)],(120,40,30))
    if 'harpoon' in M:ln((hx+5,hy+80),(hx+5,2),(120,96,62),2);ac([(hx+5+i,2+abs(i)*2+j) for i in range(-4,5) for j in range(3)],(190,200,206))
    if 'antennae' in M:
        for sd in(-1,1):
            for k in range(20):x,y=60+sd*(4+k*.9),24-k*.9;ac([(x,y),(x+sd*2,y+1),(x-sd*1,y-2)],(170,150,110))
    if 'rope2' in M:ac([(x,118+int(2*np.sin(x*.4))) for x in range(38,84)],(150,120,76))
exec(b,{**em.__dict__,**globals()},globals())
def cut(o,f,s):
    Y,X=np.mgrid[:H,:W]/K
    for x,y,r in getattr(f,'holes',[]):
        d=np.hypot(X-x,Y-y);A=o[...,3]>0;o[(d<r+1.6)&A]=(150,40,40,255);o[d<r]=0
    M=f.M
    if 'half1' in M or 'half2' in M:
        k=1 if 'half1' in M else -1;edge=61+2*np.sin(Y*.35);keep=(X<edge) if k==1 else (X>edge);A=o[...,3]>0;o[~keep]=0;n=np.abs(X-edge)<4;q=keep&n&A;o[q]=(134,34,36,255);o[q&(np.abs(X-edge)<1.6)]=(214,96,88,255);o[q&(Y%9<3)&(Y>76)&(Y<130)]=(230,220,186,255)
    if getattr(f,'nohead',0):pass
    if getattr(f,'shift',0):
        n=15*K;o=np.concatenate([o[n:56*K],np.repeat(o[56*K:57*K],15,0),o[56*K:]])
    if 'long2' in M:pass
    if getattr(f,'stretch',0):
        n=34*K;top=np.delete(o[:140*K],np.linspace(66*K,138*K,n).astype(int),0);leg=o[140*K:];ins=np.linspace(6*K,60*K,n).astype(int);leg=np.insert(leg,ins,leg[ins],0);o=np.concatenate([top,leg])
        for y in(118,150,182):
            for x in(48,49,50,51,68,69,70,71):
                b=o[(y-1)*K:(y+2)*K,(x-1)*K:(x+2)*K]
                if o[y*K,x*K,3]:b[b[...,3]>0]=(120,134,140,255)
    return o[-H:] if len(o)>=H else np.concatenate([np.zeros((H-len(o),W,4),np.uint8),o])
def shade(f,smoke,seed):
    o=em.ember(f,smoke,seed);T=np.tile(BY,(H//4+1,W//4+1))[:H,:W];acc=np.zeros((H,W),bool)
    for x,y,c in f.acc:
        for a,b in block(x,y):acc[b,a]=1
    n=len(f.L);A=np.zeros((H,W),bool)
    for m,_,_ in f.L:A|=m
    for i,(m,sh,rn) in enumerate(f.L):
        if rn in COL:
            top=m.copy()
            for m2,_,_ in f.L[i+1:]:top&=~m2
            top&=~acc;r=np.array(RAMP[rn]);q=np.clip(sh*4.1+(T-.5)*.9-.25,0,4).round().astype(int);o[top]=np.concatenate([(r[q[top]]*.88).astype(np.uint8),np.full((top.sum(),1),255,np.uint8)],1)
            e=np.zeros_like(m)
            for dx,dy in((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,1),(1,-1),(-1,-1)):e|=np.roll(m,(dy,dx),(0,1))
            e&=~m&~acc
            for m2,_,r2 in f.L[i+1:]:e&=~m2
            o[e]=(6,5,7,255)
    o[:,0]=0;o[:,-1]=0
    return cut(o,f,seed)
def frame(id,sp,sm,M,step,i):
    a=(sp.split('|')+['1','1'])[:8]
    if WHAT[id] !='-':a[2]='-'
    f=build('|'.join(a),sm,step,M);f.M=M;h=float(sp.split('|')[7]) if len(sp.split('|'))>7 else 1
    return em.height(shade(f,sm,i),h)
if __name__=='__main__':
    # one picture a stranger (three frames, full size) in img/spare, and a half-size sheet of everyone for lists
    import os;L=load();C=24;n=len(L)*3;w,h=W//K,H//K;at=Image.new('RGBA',(C*w,-(-n//C)*h));D='../../img/spare/';os.makedirs(D,exist_ok=True);tot=0
    for i,(id,sp,sm,M) in enumerate(L):
        st=Image.new('RGBA',(3*W,H))
        for j,q in enumerate((1,-1,0)):
            o=Image.fromarray(frame(id,sp,sm,M,q,i));st.paste(o,(j*W,0));k=i*3+j;t=np.array(o.resize((w,h),Image.BOX));t[...,3]=np.where(t[...,3]>110,255,0);at.paste(Image.fromarray(t),((k%C)*w,k//C*h))
        st.quantize(96,method=2,dither=0).save(D+id+'.png',optimize=True);tot+=os.path.getsize(D+id+'.png')
    at.quantize(128,method=2,dither=0).save('../../img/spareone-people.png',optimize=True);json.dump([l[0] for l in L],open('ids.json','w'))
    print(len(L),'strangers',tot//1024,'KB')
