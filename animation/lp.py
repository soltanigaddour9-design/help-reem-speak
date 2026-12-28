"""Reem's neural face: LivePortrait (MIT) with ONNX on the CPU."""
import numpy as np, cv2, onnxruntime as ort
D='/home/claude/lp/m/'
def S(n,t=2):
    o=ort.SessionOptions();o.intra_op_num_threads=t;o.inter_op_num_threads=1;return ort.InferenceSession(D+n+'.onnx',o,providers=['CPUExecutionProvider'])
_s={}
def ses(n):
    if n not in _s:_s[n]=S(n)
    return _s[n]
def rot(p,y,r):
    p,y,r=[np.deg2rad(float(v)) for v in (p,y,r)]
    X=np.array([[1,0,0],[0,np.cos(p),-np.sin(p)],[0,np.sin(p),np.cos(p)]]);Y=np.array([[np.cos(y),0,np.sin(y)],[0,1,0],[-np.sin(y),0,np.cos(y)]]);Z=np.array([[np.cos(r),-np.sin(r),0],[np.sin(r),np.cos(r),0],[0,0,1]])
    return (Z@Y@X).T.astype(np.float32)
def prep(im512):
    a=cv2.resize(im512,(256,256),interpolation=cv2.INTER_AREA)[:,:,::-1].astype(np.float32)/255;return a.transpose(2,0,1)[None]
def motion(im512):
    o=ses('motion_extractor').run(None,{'input':prep(im512)});k=['pitch','yaw','roll','scale','t','exp','kp'];d=dict(zip(k,o));
    for q in('pitch','yaw','roll'):d[q]=float(np.array(d[q]).reshape(-1)[0])
    d['scale']=float(d['scale'].reshape(-1)[0]);return d
def feat(im512):return ses('feature_extractor').run(None,{'input':prep(im512)})[0]
def points(kp,exp,p,y,r,s,t):
    t=np.array(t,np.float32).reshape(1,3).copy();t[0,2]=0
    return (s*(kp.reshape(21,3)@rot(p,y,r)+exp.reshape(21,3))+t).astype(np.float32)[None]
def stitch(src,dst):return ses('stitcher').run(None,{'source':dst,'target':src})[0]
def gen(f,src,dst):
    o=ses('generator').run(None,{'feature_volume':f,'source':dst,'target':src})[0][0];return (np.clip(o.transpose(1,2,0),0,1)*255).round().astype(np.uint8)[:,:,::-1].copy()
def crop(im,cx,cy,size):
    M=np.array([[512/size,0,256-cx*512/size],[0,512/size,256-cy*512/size]],np.float32);return cv2.warpAffine(im,M,(512,512),flags=cv2.INTER_AREA if size>512 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),M
import openvino as ov
_o={}
def fast():
    if not _o:
        c=ov.Core();_o['w']=c.compile_model(c.read_model(D+'warp.onnx'),'CPU',{'INFERENCE_PRECISION_HINT':'f32','INFERENCE_NUM_THREADS':2}).create_infer_request()
        _o['g']=c.compile_model(c.read_model(D+'spade.onnx'),'CPU',{'INFERENCE_PRECISION_HINT':'bf16','INFERENCE_NUM_THREADS':2}).create_infer_request()
    return _o
def genf(f,src,dst):
    o=fast();w=o['w'].infer({'feature_volume':f,'source':dst,'target':src});w=list(w.values())[0];r=list(o['g'].infer([w]).values())[0][0]
    return (np.clip(r.astype(np.float32).transpose(1,2,0),0,1)*255).round().astype(np.uint8)[:,:,::-1].copy()
