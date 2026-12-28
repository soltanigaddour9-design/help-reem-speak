import torch,cv2,numpy as np,time,sys
torch.set_num_threads(2);M=torch.jit.load('/home/claude/lp/m/film.pt',map_location='cpu').eval()
def T(im):
    h,w=im.shape[:2];H,W=(h+63)//64*64,(w+63)//64*64;x=cv2.copyMakeBorder(im,0,H-h,0,W-w,cv2.BORDER_REPLICATE);return torch.from_numpy(x[:,:,::-1].copy()).permute(2,0,1)[None].float()/255
@torch.inference_mode()
def mid(a,b,t=.5):
    h,w=a.shape[:2];o=M(T(a),T(b),torch.full((1,1),t))[0].clamp(0,1).permute(1,2,0).numpy();return (o[:h,:w,::-1]*255).round().astype(np.uint8).copy()
if __name__=='__main__':
    L=lambda i:cv2.imread(f'/home/claude/reem/src/r{i}.png')[:,560:1560]
    R=[]
    for a,b in((41,44),(42,41)):
        x,y=L(a),L(b)
        for t in(.25,.5,.75):
            t0=time.time();R.append(mid(x,y,t));print(a,b,t,round(time.time()-t0,1),flush=True)
    cv2.imwrite('/tmp/film.jpg',np.vstack([np.hstack(R[:3]),np.hstack(R[3:])]))
