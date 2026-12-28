import cv2,numpy as np,torch
torch.set_num_threads(2)
X0=560
SRC=lambda i:cv2.imread(f'/home/claude/reem/src/r{i}.png')[:,X0:X0+1000]
# hands and paper, points in the 1000 x 941 picture
PAPER={42:[(408,530),(622,527),(630,600),(585,664),(436,664),(405,600)],41:[(470,728),(714,744),(712,880),(460,868)],44:[(470,728),(712,745),(708,880),(460,870)]}
def skin(im):
    L=cv2.cvtColor((im/255).astype(np.float32),cv2.COLOR_BGR2LAB);return ((L[...,0]>30)&(L[...,1]>4)&(L[...,1]<34)&(L[...,2]>8)&(L[...,2]<44)).astype(np.uint8)
BOX={42:[(340,550,462,752),(560,550,680,752)],41:[(236,735,436,895),(596,790,752,915)],44:[(140,555,330,745),(600,790,756,915)]}
def poly(q,h=941,w=1000):
    m=np.zeros((h,w),np.uint8);cv2.fillPoly(m,[np.array(q,np.int32)],1);return m
def big(m):
    n,l,s,_=cv2.connectedComponentsWithStats(m);return (l==1+np.argmax(s[1:,4])).astype(np.uint8) if n>1 else m
def hand(i,k):
    im=SRC(i);x0,y0,x1,y1=BOX[i][k];m=np.zeros(im.shape[:2],np.uint8);m[y0:y1,x0:x1]=skin(im)[y0:y1,x0:x1]
    m[poly(PAPER[i])>0]&=0 if False else 1
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8));m=big(m);return cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
def paper(i):
    im=SRC(i);L=cv2.cvtColor((im/255).astype(np.float32),cv2.COLOR_BGR2LAB);m=((L[...,0]>70)&(np.abs(L[...,1])<9)&(L[...,2]<24)&(L[...,2]>-4)).astype(np.uint8)&cv2.dilate(poly(PAPER[i]),np.ones((9,9)));return cv2.morphologyEx(big(m),cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
_L=None
@torch.inference_mode()
def lama(im,m):
    global _L
    if _L is None:_L=torch.jit.load('/home/claude/lp/m/lama.pt',map_location='cpu').eval()
    h,w=m.shape;H,W=(h+7)//8*8,(w+7)//8*8;a=cv2.copyMakeBorder(im,0,H-h,0,W-w,cv2.BORDER_REFLECT);b=cv2.copyMakeBorder(m,0,H-h,0,W-w,cv2.BORDER_REFLECT)
    o=_L(torch.from_numpy(a[:,:,::-1].copy()).permute(2,0,1)[None].float()/255,torch.from_numpy((b>0).astype(np.float32))[None,None])[0].permute(1,2,0).numpy();return (o[:h,:w,::-1]*255).clip(0,255).round().astype(np.uint8).copy()
