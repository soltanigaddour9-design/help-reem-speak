"""Stage 2: body + head + weight + breath + camera -> pictures for the film, and where the mouth is."""
import sys,os,json,subprocess,importlib;sys.path.insert(0,'/home/claude/lp')
import cv2,numpy as np
from body import body;import warp as w
from rig import PM,CX,CY,SZ
P=importlib.import_module(sys.argv[1] if len(sys.argv)>1 else 'perf');F=sys.argv[2] if len(sys.argv)>2 else 'F';OUT=sys.argv[3] if len(sys.argv)>3 else 'film.mp4';ONLY=[int(q) for q in sys.argv[4].split(',')] if len(sys.argv)>4 else None
B42=cv2.imread('/home/claude/reem/src/r42.png').astype(np.float32);B41=cv2.imread('/home/claude/reem/src/r41.png').astype(np.float32)
G41=cv2.imread('/home/claude/lp/bg41.png').astype(np.float32);G42=cv2.imread('/home/claude/lp/bg42.png').astype(np.float32);SD=np.load('/home/claude/lp/sdf.npz')
MP=np.array([[SZ/512,0,CX-SZ/2],[0,SZ/512,CY-SZ/2]],np.float32);pm=cv2.warpAffine(PM,MP,(1000,941))[...,None]
def frame(i):
    t=i/30;K=[0] if (abs(P.s[min(i+1,P.N-1)]-P.s[max(i-1,0)])<.012 and abs(P.g[min(i+1,P.N-1)]-P.g[max(i-1,0)])<.03) else [-.33,0,.33];b=0
    for k in K:
        q=lambda a:float(np.interp(i+k*.8,np.arange(P.N),a));tr=P.trem[i];b=b+body(q(P.s),q(P.sl),q(P.g),(tr[0]*.75,tr[1]*.75,tr[2]*.22),float(P.fin[i]))/len(K)
    h=cv2.imread(f'{F}/h{i:04d}.png').astype(np.float32);b=b*(1-pm)+cv2.warpAffine(h,MP,(1000,941),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)*pm
    s=float(P.s[i]);full=(B42*(1-s)+B41*s);e=np.clip(np.minimum(np.arange(1000),999-np.arange(1000))/30,0,1)[None,:,None];full[:,560:1560]=full[:,560:1560]*(1-e)+b*e
    dx,dy=w.field(t,P);C=w.cam(t,P,P.D);g=float(P.g[i]);sd=SD['s42']*(1-s)+SD['s41']*s;sd=sd+(SD['s44']-SD['s41'])*g;ma=np.clip((sd+5)/4,0,1)[...,None]
    four=w.render(np.dstack([full,ma]).astype(np.float32),dx,dy,C);a_=np.clip(four[...,3:],0,1);z=dx*0;o=four[...,:3]*a_+w.render((G42*(1-s)+G41*s).astype(np.float32),z,z,C)*(1-a_)
    # three points around the mouth, from the 512 face picture to the screen
    pts=[w.point(MP[0,0]*a+MP[0,2]+560,MP[1,1]*b_+MP[1,2],dx,dy,C) for a,b_ in((180,320),(330,320),(255,430))];A=cv2.getAffineTransform(np.float32([(180,320),(330,320),(255,430)]),np.float32(pts))
    return o.clip(0,255).round().astype(np.uint8),A
if ONLY is not None:
    R=[cv2.resize(frame(i)[0],(600,450),interpolation=cv2.INTER_AREA) for i in ONLY]
    while len(R)%4:R.append(R[-1]*0)
    cv2.imwrite('/tmp/r2.jpg',np.vstack([np.hstack(R[k:k+4]) for k in range(0,len(R),4)]));sys.exit()
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1200x900','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-b:v',os.environ.get('BR','3400k'),'-maxrate','7000k','-bufsize','12000k','-g','600','-keyint_min','600','-sc_threshold','0','-x264-params','aq-mode=3:aq-strength=1.1:deblock=-1,-1','-color_primaries','bt709','-color_trc','iec61966-2-1','-colorspace','bt709','-movflags','+faststart',OUT],stdin=subprocess.PIPE);AF=[]
for i in range(P.N):
    o,A=frame(i);ff.stdin.write(o.tobytes());AF.append(A.round(5).tolist())
    if i%60==0:print(i,flush=True)
ff.stdin.close();ff.wait();json.dump(AF,open(OUT.replace('.mp4','_m.json'),'w'))
