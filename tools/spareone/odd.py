"""What comes at you: the great face, the hand from behind, the gallery ducks and the hook, painted with the light of portrait.py.
Run: python3 odd.py (writes img/spare-odd.webp and prints the ODD table for spareone.html)."""
import relight as r,sculpt
from relight import C,OUT
from parts import circ,RAMP
from PIL import Image
import os
RAMP['drown']=r.parts.hx('10130f 39403a 727a6e a6ac9c dcdfcc');r.p.FLESH|={'drown'}
def face():
    c=C(0,0,2);P=c.poly;D=(26,8,10)
    c.caps([(30,24,21),(30,44,24),(30,64,20),(30,82,12)],'drown',bias=-.06)
    for x in(4.6,55.4):c.caps([(x,40,3),(x,50,2.4)],'drown',bias=-.2)
    c.caps([(11,30,3.4),(19,26.6,3.8),(26,30,3)],'drown',bias=.04);c.caps([(49,30,3.4),(41,26.6,3.8),(34,30,3)],'drown',bias=.04)
    for x in(18.4,41.6):
        circ(c.f,[(*c.P(x,39),16.4)],'drown',bias=-.34);circ(c.f,[(*c.P(x,39),12.6)],'black',bias=-.6)
        for i in range(6):c.ln((x-5+i*2,45),(x-5.6+i*2.2,55+i*5%11),(74,20,20),.55)
    c.eye(18.4,39.4,2.5,(210,214,190));c.eye(41.6,39.4,2.5,(210,214,190))
    c.caps([(30,34,2),(29.4,47,2.8),(30,50.6,3.4)],'drown',bias=.05);c.dot([(28.2,52),(28.7,52),(31.4,52),(31.9,52),(28.4,52.6),(31.7,52.6)],(8,6,6))
    c.caps([(30,63,15.6),(30,74,13)],'drown',bias=-.24);c.caps([(30,64,13),(30,74,10.6)],'gore',bias=-.62);c.caps([(30,65,11.4),(30,74,9)],'black',bias=-.7)
    c.caps([(30,80,6),(30,76,5)],'gore',bias=-.1)
    for i in range(9):
        u=(i-4)/4;x=30+u*10.6;y=54.4+u*u*5.4;L=6.4+(i*7%4)*.9;P([(x-1.25,y),(x+1.25,y),(x+.5,y+L),(x-.4,y+L)],'tooth',bias=-.08)
    for i in range(8):
        u=(i-3.5)/3.5;x=30+u*8.6;y=83.6-u*u*5.6;L=5.4+(i*5%3)*.9;P([(x-1.1,y),(x+1.1,y),(x+.3,y-L),(x-.4,y-L)],'tooth',bias=-.14)
    for i in range(9):c.ln((14+i*4,5.6+abs(i-4)*1.2),(12+i*4.5,17+i*7%9),(20,20,18),.45)
    for a,b in(((9,56),(13,66)),((51,56),(47,66))):c.ln(a,b,(50,54,46),.5)
    return c,60,97
def hand():
    c=C(0,0,2)
    c.caps([(-4,30,8),(14,29,9.4),(22,28,9)],'drown',bias=-.16);c.poly([(-4,18),(7,19),(8.6,41),(-4,43)],'black',bias=.1)
    F=[((21,20,3.6),(34,10,3),(46,9,2.5),(55,14,2)),((24,25,3.7),(40,19,3),(51,20,2.6),(59,26,2)),((23,31,3.6),(38,30,3),(49,33,2.5),(56,40,2)),((20,35,3.2),(33,40,2.6),(42,45,2.2),(47,51,1.7))]
    for f in F:
        c.caps(f,'drown',bias=.02);(x,y,_),(a,b,_)=f[2],f[3];dx,dy=a-x,b-y;q=(dx*dx+dy*dy)**.5;dx/=q;dy/=q;c.poly([(a-dy*1.7,b+dx*1.7),(a+dx*5.4,b+dy*5.4),(a+dy*1.7,b-dx*1.7),(a-dx*1.4,b-dy*1.4)],'nail',bias=-.2)
        for (x,y,k) in f[1:3]:circ(c.f,[(*c.P(x,y-.3),k*2.2)],'drown',bias=.08);c.ln((x-1,y-1.4),(x+1,y-1),(40,42,36),.4)
    for i in range(3):c.ln((8,24+i*4.4),(21,22+i*5),(48,52,46),.45)
    return c,64,56
def duck():
    c=C(0,0,3);P=c.poly
    P([(2,14),(6,17),(10,16.4),(24,17),(29,13),(32,18),(29,25),(22,28),(9,28),(4,23)],'clothy',bias=.06)
    c.caps([(26,15,4.4),(27.6,9,5.4)],'clothy',bias=.12);P([(8,18.4),(19,18),(22,21),(17,25),(9,24)],'gold',bias=.02);[c.ln((10+i*3,20),(9+i*3.2,23.6),(90,56,12),.45) for i in range(3)]
    P([(31.6,7.4),(38.6,8.8),(38,11),(31.6,11.4)],'clothr',bias=.12);P([(31.4,11.8),(37,13),(35.6,15),(31,14.6)],'clothr',bias=-.1)
    for i in range(4):P([(32+i*1.5,10.4),(33.3+i*1.5,10.5),(32.6+i*1.5,13)],'tooth',bias=.1)
    c.eye(28.6,7.6,2.1,(196,40,30),(.5,.2));c.stitch((13,28),(20,17),4,(40,24,14),1)
    c.ln((6,26),(24,27.6),(96,50,16),.5);c.dot([(8+i*5%17,18+i*3%8) for i in range(7)],(110,70,30))
    P([(16.6,28),(18.4,28),(18.6,34),(16.4,34)],'steel',bias=-.1)
    return c,40,34
def hook():
    c=C(0,0,2);[c.caps([(14+(i%2)*.5,-2+i*4.6,1.2),(15-(i%2)*.5,3+i*4.6,1.2)],'hide',bias=.02) for i in range(11)]
    c.caps([(14.5,49,2),(14.5,56,2.3)],'steel',bias=.1);circ(c.f,[(*c.P(14.5,49),5)],'steel',bias=.05);circ(c.f,[(*c.P(14.5,49),2.2)],'black',bias=-.6)
    c.caps([(14.5,55,2),(14.5,71,2.2),(16,79,2.4),(21,83.4,2.4),(27.6,82,2.2),(31,76,1.8),(31.4,69,.5)],'steel',bias=.12)
    c.caps([(31.6,68,.6),(31.2,74,1.1)],'gore',bias=.1);c.ln((30.6,76),(30.4,88),(120,16,16),.6);c.poly([(24,84.6),(28,84),(27,91),(25,90)],'gore',bias=.06)
    return c,40,93
if __name__=='__main__':
    C.dirt=.55;G=dict(face=(600,970),hand=(512,448),duck=(320,272),hook=(240,558));x=0;T={};o=Image.new('RGBA',(1408,970))
    im={}
    for n,f in dict(face=face,hand=hand,duck=duck,hook=hook).items():
        C.prop=int(n=='hook');c,w,h=f();im[n]=c.crop(w,h).resize(G[n],Image.LANCZOS)
    for n,p in dict(face=(0,0),hand=(604,0),duck=(604,452),hook=(1120,0)).items():o.paste(im[n],p);T[n]=(*p,*G[n])
    o.save(OUT+'spare-odd.webp',quality=82,method=6,alpha_quality=92);v=Image.new('RGBA',o.size,(52,56,64,255));v.alpha_composite(o);v.save('/tmp/odd.png')
    print('ODD={'+','.join(f"{n}:{list(t)}".replace(' ','') for n,t in T.items())+'}',os.path.getsize(OUT+'spare-odd.webp')//1024,'KB')
