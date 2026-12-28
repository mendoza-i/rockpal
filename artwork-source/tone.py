import numpy as np, sys
from PIL import Image
def tone(a,g=1):
    a=np.maximum(a*g,0);k=.76;a=np.where(a>k,k+(1-k)*(1-np.exp(-(a-k)/(1-k))),a);return np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,1e-6)**(1/2.4)-.055)
if __name__=='__main__':
    a=np.load(sys.argv[1]).astype('f4');print(a.shape,a.max(),a.mean());Image.fromarray((tone(a)*255).astype('u1')).save(sys.argv[2])
