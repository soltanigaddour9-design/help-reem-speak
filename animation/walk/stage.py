import cv2,numpy as np,onnxruntime as ort
ss=lambda a,b,v:(lambda u:u*u*(3-2*u))(np.clip((v-a)/(b-a),0,1))
W,H=1920,1080;HZ=612;X0,Y0=150,112
def sr(im):
    s=ort.InferenceSession('real_esrgan_x2_fp16.onnx');h,w=im.shape[:2];o=np.zeros((h*2,w*2,3),np.float32);k=np.zeros((h*2,w*2,1),np.float32);T=256;P=32
    for y in range(0,h,T-2*P):
        for x in range(0,w,T-2*P):
            y1=min(h,y+T);x1=min(w,x+T);y_=max(0,y1-T);x_=max(0,x1-T);t=im[y_:y1,x_:x1,::-1].astype(np.float32)/255
            r=s.run(None,{'input':t.transpose(2,0,1)[None]})[0][0].transpose(1,2,0)[...,::-1]*255;m=np.minimum(np.minimum(np.arange(T*2)+1,2*T-np.arange(T*2)),2*P).astype(np.float32)/(2*P);m=(m[:,None]*m[None])[...,None]+1e-4
            o[y_*2:y1*2,x_*2:x1*2]+=r*m;k[y_*2:y1*2,x_*2:x1*2]+=m
            if x1==w:break
        if y1==h:break
    return np.clip(o/k,0,255)
def stage():
    a=cv2.imread('/home/claude/reem/src/r19.png')[Y0:Y0+540,X0:X0+960];b=sr(a);rng=np.random.default_rng(1)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    # front edge of the stage (lower left corner) -> floor
    fl=ss(880,900,yy)[...,None]
    # pink light from the right on the floor and in the air, as in her close pictures
    g=np.exp(-(((xx-1780)/620)**2+((yy-1060)/120)**2));b+=g[...,None]*np.array([120,22,190])*fl*.62*(.55+b.mean(-1,keepdims=True)/90)
    sp=np.exp(-(((xx-985)/330)**2+((yy-1012)/52)**2));b+=sp[...,None]*np.array([120,60,70])*fl*.42
    h=np.exp(-(((xx-1700)/520)**2+((yy-520)/520)**2));b+=h[...,None]*np.array([46,8,62])*.42*(1-fl)
    b+=rng.normal(0,1.1,(H,W,1));return np.clip(b,0,255)
if __name__=='__main__':cv2.imwrite('stage.png',stage())
