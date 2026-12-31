"""The six stones on the board: a mark cut in weathered rock, with pigment left in the cut. Run: python3 gems.py (writes img/spare-gems.png, 6 across, 192 pixels each)."""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
N=192;Z=3;M=N*Z
rng=np.random.default_rng(7)
def blur(a,r):
    k=np.arange(-int(r*3),int(r*3)+1);w=np.exp(-k*k/(2*r*r));w/=w.sum();p=len(k)//2
    for ax in(0,1):a=np.apply_along_axis(lambda v:np.convolve(np.pad(v,p,'edge'),w,'valid'),ax,a)
    return a
def cloud(seed,*oct):
    g=np.random.default_rng(seed);o=np.zeros((N,N))
    for n,amp in oct:
        s=g.random((n,n)).astype('f4');o+=amp*(np.asarray(Image.fromarray(s).resize((N,N),3))-.5)
    return o
# the marks. (points, width, closed) for a cut; ('fill',points) for a pit
G=dict(
 tooth=[([(27,30),(38,23),(50,33),(62,23),(73,30),(70,51),(62,80),(54,60),(50,54),(46,60),(38,80),(30,51)],6.4,1),([(38,42),(62,42)],4.6,0)],
 tongue=[([(20,22),(80,22)],7.4,0),([(32,22),(30,52),(37,69),(50,79),(63,69),(70,52),(68,22)],6.6,0),([(50,34),(48,60)],5,0),([(50,79),(50,92)],4.6,0),([(26,22),(26,33)],4.6,0),([(74,22),(74,30)],4.6,0)],
 worm=[([(73,80),(27,80),(27,62),(66,62),(66,44),(27,44),(27,24),(56,24)],7,0),('fill',[(56,15),(76,24),(56,33),(62,24)])],
 eye=[([(15,50),(50,24),(85,50),(50,76)],6.4,1),('fill',[(50,33),(58,50),(50,67),(42,50)]),([(50,16),(50,10)],4.6,0),([(27,24),(22,18)],4.6,0),([(73,24),(78,18)],4.6,0),([(50,84),(50,90)],4.6,0)],
 bone=[([(33,67),(67,33)],8,0),([(33,67),(17,63)],6.4,0),([(33,67),(37,83)],6.4,0),([(67,33),(83,37)],6.4,0),([(67,33),(63,17)],6.4,0),([(40,46),(54,60)],4.4,0)],
 skull=[([(28,48),(38,37),(62,37),(72,48),(70,63),(61,69),(61,83),(39,83),(39,69),(30,63)],6.2,1),('fill',[(36,51),(47,54),(41,62)]),('fill',[(64,51),(53,54),(59,62)]),([(50,71),(50,83)],3.8,0),([(35,26),(29,14)],5,0),([(50,25),(50,9)],5.4,0),([(65,26),(71,14)],5,0)])
# rock (dark, light), pigment (deep, bright)
C=dict(tooth=((44,37,26),(118,100,70),(126,84,22),(255,214,122)),tongue=((38,14,15),(104,42,40),(112,8,14),(255,74,62)),worm=((22,30,20),(66,84,54),(52,92,26),(172,226,96)),
 eye=((16,28,36),(54,84,98),(18,88,106),(126,226,236)),bone=((33,32,40),(84,82,98),(148,142,128),(255,250,232)),skull=((27,21,19),(78,64,56),(142,48,8),(255,150,54)))
def line(d,p,w,cl):
    p=[(x*M/100,y*M/100) for x,y in p];w=w*1.22*M/100
    if cl:p=p+[p[0],p[1]]
    for a,b in zip(p,p[1:]):d.line([a,b],fill=255,width=int(w))
    for x,y in(p if cl else p[1:-1]):d.ellipse((x-w/2,y-w/2,x+w/2,y+w/2),fill=255)
def small(im):return np.asarray(im.resize((N,N),1),'f4')/255
def stone(n,i):
    g=np.random.default_rng(40+i);im=Image.new('L',(M,M));d=ImageDraw.Draw(im);pts=[];q=[(9,3),(91,3),(97,9),(97,91),(91,97),(9,97),(3,91),(3,9)]
    for a,b in zip(q,q[1:]+q[:1]):
        L=np.hypot(b[0]-a[0],b[1]-a[1]);k=max(1,int(L/11))
        for t in range(k):
            x=a[0]+(b[0]-a[0])*t/k;y=a[1]+(b[1]-a[1])*t/k;j=g.random()*1.9*(g.random()<.75);cx,cy=50-x,50-y;r=np.hypot(cx,cy);pts.append(((x+cx/r*j)*M/100,(y+cy/r*j)*M/100))
    d.polygon(pts,fill=255);body=small(im)
    im=Image.new('L',(M,M));d=ImageDraw.Draw(im)
    for m in G[n]:
        if m[0]=='fill':d.polygon([(x*M/100,y*M/100) for x,y in m[1]],fill=255)
        else:line(d,*m)
    # the cut wanders a little, as a hand would
    cut=small(im);wx=cloud(90+i,(9,3.4),(22,2.2));wy=cloud(120+i,(9,3.4),(22,2.2));Y,X=np.mgrid[:N,:N];cut=cut[np.clip(Y+wy,0,N-1).astype(int),np.clip(X+wx,0,N-1).astype(int)]
    rough=cloud(10+i,(5,6),(12,2.8),(30,1.2),(96,.8))
    # cracks
    cr=Image.new('L',(M,M));d=ImageDraw.Draw(cr)
    for _ in range(2):
        s=g.integers(4);x,y=[(g.random()*100,2),(98,g.random()*100),(g.random()*100,98),(2,g.random()*100)][s];a=np.arctan2(50-y,50-x)+(g.random()-.5)
        for k in range(int(5+g.random()*4)):
            nx,ny=x+np.cos(a)*6,y+np.sin(a)*6;d.line([(x*M/100,y*M/100),(nx*M/100,ny*M/100)],fill=255,width=int(M*.009*(1-k*.08)));x,y=nx,ny;a+=(g.random()-.5)*1.3
    crack=small(cr)
    h=np.minimum(blur(body,5.5)*2-1,.93).clip(0)*30+rough-blur(cut,1.3)*17-blur(crack,.8)*6
    gy,gx=np.gradient(h);nz=1/np.sqrt(gx*gx+gy*gy+1);lam=(-gx*-.55+-gy*-.68)*-1
    lam=((gx*.55+gy*.68)*nz+.52*nz);spec=np.clip(lam-.86,0,1)*1.5
    lo,hi,p0,p1=[np.array(c,'f4') for c in C[n]];t=np.clip(lam*.78+rough*.012+.02,0,1)[...,None];rgb=lo*.4+(hi*.86-lo*.4)*t+spec[...,None]*110
    shade=np.clip(cut-np.roll(blur(cut,1.6),(5,4),(0,1)),0,1);lip=np.clip(np.roll(blur(cut,1.2),(3,2),(0,1))-cut,0,1)
    # pigment lies thickest at the bottom of the cut and has worn from its edges
    core=np.clip(blur(cut,1.1)*1.5-.42,0,1)*np.clip(.92+cloud(60+i,(26,.4),(70,.5)),.5,1);tone=np.clip(.62+lam*.5+cloud(70+i,(12,.5)),0,1)[...,None];pig=p0+(p1-p0)*tone
    rgb=rgb*(1-core[...,None])+pig*core[...,None];rgb*=(1-.6*shade)[...,None];rgb+=(hi*.34)*lip[...,None]
    glow=blur(cut,8)*(1-core);rgb+=p1*(glow*.16)[...,None];edge=np.clip(blur(body,3)*1.7-.6,0,1);rgb*=(.45+.55*edge)[...,None]
    stain=np.clip(cloud(200+i,(5,1.5),(17,.9))-.32,0,1)*(1-core);rgb=rgb*(1-stain[...,None]*.8)+np.array((58,8,8))*stain[...,None]*.8
    return Image.fromarray(np.dstack([np.clip(rgb,0,255),body*255]).astype('u1'))
if __name__=='__main__':
    o=Image.new('RGBA',(N*6,N))
    for i,n in enumerate(G):o.paste(stone(n,i),(i*N,0))
    o.quantize(255,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE).save('../../img/spare-gems.png',optimize=True)
    v=Image.new('RGBA',(1152,270),(20,17,16,255));v.alpha_composite(o);v.alpha_composite(o.resize((300,50),1),(0,205));v.alpha_composite(o.resize((132,22),1),(330,216));v.save('/tmp/gems.png')
