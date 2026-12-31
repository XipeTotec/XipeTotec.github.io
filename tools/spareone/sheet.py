"""Everyone at half size on one sheet, for lists and for the moment before their own picture comes. Run after portrait.py: python3 sheet.py"""
import json,os
from PIL import Image
ids=json.load(open('ids.json'));C=24;n=len(ids)*3;o=Image.new('RGBA',(C*120,-(-n//C)*236))
for i,k in enumerate(ids):
    p=Image.open(f'../../img/spare/{k}.webp').convert('RGBA').resize((360,236),Image.LANCZOS)
    for j in range(3):t=i*3+j;o.paste(p.crop((j*120,0,j*120+120,236)),(t%C*120,t//C*236))
o.save('../../img/spareone-people.webp',quality=72,method=6,alpha_quality=80);print(o.size,os.path.getsize('../../img/spareone-people.webp')//1024,'KB')
