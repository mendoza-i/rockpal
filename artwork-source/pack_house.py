"""Packs the baked room for the page: one file for the shapes, one per hour of light."""
import json, base64, io, os, sys, glob
import numpy as np
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,'.'); from tone import tone
D='../assets/house/'; os.makedirs(D,exist_ok=True); h=json.load(open('out/house-shape.json'))
def uri(im,q): b=io.BytesIO(); im.save(b,'WEBP',quality=q,method=6); return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
h['photos']={}
for n in ('first-day','reunion','beach'):
    i=Image.open(f'../assets/photos/{n}.webp').convert('RGB'); i.thumbnail((420,420)); h['photos'][n]=uri(i,80)
open(D+'room.js','w').write("/* The room's shapes. Made by artwork-source/house.py. */\nconst HOUSE = "+json.dumps(h,separators=(',',':'))+";\n")
# Spots tucked inside other things never saw any light. They borrow their nearest lit color, so no dark lines show at the seams.
from scipy import ndimage as nd
noon=np.load('out/light-12.npy').astype('f4').max(2); lost=nd.binary_dilation(noon<.004,iterations=2); at=nd.distance_transform_edt(lost,return_distances=False,return_indices=True); print('filled',round(lost.mean()*100),'%')
GAIN={'06':1.06,'09':1.0,'12':.94,'17':1.08,'21':1.22,'03':1.32}
for f in sorted(glob.glob('out/light-*.npy')):
    k=f[-6:-4]; a=np.load(f).astype('f4')
    if a.shape[0]<2048: continue
    a=a[at[0],at[1]]
    im=Image.fromarray((np.clip(tone(a,GAIN[k]),0,1)*255+.5).astype('u1')); s=uri(im,82); open(D+f'light-{k}.js','w').write(f'houseLight("{k}", "{s}");\n'); print(k,len(s)//1024,'KB')
