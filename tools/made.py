"""Splits one Diwali frame into the layers used by "How I made it". Needs numpy, scipy and Pillow."""
import numpy as np
from PIL import Image,ImageFilter
import os; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S=R+"/assets/stills/diwali_ep1/diwali_ep1_"; O=R+"/assets/brands/pine-labs/made-"
L=lambda n:np.asarray(Image.open(S+n+'.webp').convert('RGB')).astype(float)/255
raw,fin,oth=L('bf2'),L('af2'),L('af1'); H,W,_=raw.shape
box={'lamp':(0,105,170,675),'card':(90,470,460,632),'plant':(985,500,1200,675)}
out=np.ones((H,W),bool)
for x0,y0,x1,y1 in box.values(): out[y0:y1,x0:x1]=False
# grade fitted from the real raw -> final pixels, used only where an object hides the graded wall
yy,xx=np.mgrid[0:H,0:W]; 
def feat(a,x,y):
    r,g,b=a[:,0],a[:,1],a[:,2]; x=x/W; y=y/H
    return np.stack([np.ones_like(r),r,g,b,r*r,g*g,b*b,r*g,g*b,r*b,x,y,x*y,x*x,y*y],1)
idx=np.flatnonzero(out.ravel())[::7]; A=feat(raw.reshape(-1,3)[idx],xx.ravel()[idx],yy.ravel()[idx])
M,*_=np.linalg.lstsq(A,fin.reshape(-1,3)[idx],rcond=None)
fit=np.clip(feat(raw.reshape(-1,3),xx.ravel(),yy.ravel())@M,0,1).reshape(H,W,3)
print('fit error',np.abs(fit-fin)[out].mean().round(4))
blur=lambda m,r:np.asarray(Image.fromarray((np.clip(m,0,1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(r)))/255.
hole=blur((~out).astype(float),5)
colour=np.where(out[...,None],fin,fit); 
diff=np.abs(fin-fit).max(2)
def matte(b,lo,hi):
    m=np.zeros((H,W)); x0,y0,x1,y1=b; m[y0:y1,x0:x1]=np.clip((blur(diff,1)[y0:y1,x0:x1]-lo)/(hi-lo),0,1); return m
def fill(m):  # close small gaps
    i=Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(7)); return np.asarray(i)/255.
lamp=fill(matte(box['lamp'],.09,.2)); plant=fill(matte(box['plant'],.09,.2))
cx0,cy0,cx1,cy1=box['card']
right=93+(yy-490)*(130-93)/(675-490); edge=np.clip(right-xx+.5,0,1)
edge=edge*np.clip((blur(oth[...,0],.6)-.42)/.15,0,1); zone=(yy>=cy0)&(yy<cy1)&(xx>=88)
lamp=np.where(zone,edge*(xx<170),lamp); lampc=np.where((zone&(xx<140))[...,None],oth,fin)
base=colour*(1-lamp[...,None])+lampc*lamp[...,None]; base=base*(1-plant[...,None])+fin*plant[...,None]
d=np.abs(fin-base).max(2); card=np.zeros((H,W)); s=(slice(cy0,cy1),slice(cx0,cx1)); card[s]=np.clip((d[s]-.05)/.12,0,1)
from scipy import ndimage as nd
lab,n=nd.label(card>.4); big=lab==1+np.argmax(nd.sum(card>.4,lab,range(1,n+1))); big=nd.binary_fill_holes(big)
card=blur(big.astype(float),.7)
alls=base*(1-card[...,None])+fin*card[...,None]; print('rebuilt vs real final: mean',np.abs(alls-fin).mean().round(4),'max area',(np.abs(alls-fin).max(2)>.12).mean().round(5))
def layer(c,m,n):
    ys,xs=np.where(m>.02); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    a=(np.dstack([c,m])[y0:y1,x0:x1]*255).round().astype('uint8'); Image.fromarray(a,'RGBA').save(O+n+'.webp',quality=86,method=6)
    print(n,x1-x0,y1-y0,f'left {x0/W*100:.3f}% top {y0/H*100:.3f}% width {(x1-x0)/W*100:.3f}%')
sv=lambda a:Image.fromarray((np.clip(a,0,1)*255).round().astype('uint8'))
sv(colour).save(O+'colour.webp',quality=82,method=6)
layer(lampc,lamp,'lamp'); layer(fin,plant,'plant'); layer(fin,card,'card')
