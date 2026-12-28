import cv2,os,sys
from film_t import mid
os.makedirs('P2',exist_ok=True)
a,b=cv2.imread('t42N.png'),cv2.imread('t41.png');cv2.imwrite('P2/A00.png',a);cv2.imwrite('P2/A32.png',b)
for st in(16,8,4,2,1):
    for i in range(st,32,2*st):
        f=f'P2/A{i:02d}.png'
        if os.path.exists(f):continue
        o=cv2.imread('P/A12.png') if i==16 else mid(cv2.imread(f'P2/A{i-st:02d}.png'),cv2.imread(f'P2/A{i+st:02d}.png'),.5);cv2.imwrite(f,o);print(i,flush=True)
