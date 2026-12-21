# edge padding: olive background joined to a cell's border is refilled from the page beside it
import sys, numpy as np
from PIL import Image
src, out, viz = sys.argv[1:4]
A=np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
W,H=217,314; OL=np.array([139,139,116],np.float32)
def sh(m,dy,dx):
    r=np.zeros_like(m); hh,ww=m.shape[:2]
    r[max(dy,0):hh+min(dy,0),max(dx,0):ww+min(dx,0)]=m[max(-dy,0):hh+min(-dy,0),max(-dx,0):ww+min(-dx,0)]; return r
V=np.zeros(A.shape[:2],bool); tot=[]
for r in range(4):
  for c in range(5):
    y0,x0=r*H,c*W; C=A[y0:y0+H,x0:x0+W]
    ol=np.abs(C-OL).max(2)<30
    seed=ol.copy(); edge=np.zeros_like(ol); edge[0,:]=edge[-1,:]=edge[:,0]=edge[:,-1]=True; seed&=edge
    while True:
        g=seed|sh(seed,1,0)|sh(seed,-1,0)|sh(seed,0,1)|sh(seed,0,-1); g&=ol
        if (g==seed).all(): break
        seed=g
    m=seed.copy()
    for _ in range(2): m=m|sh(m,1,0)|sh(m,-1,0)|sh(m,0,1)|sh(m,0,-1)   # take the blended rim too
    tot.append(int(m.sum())); V[y0:y0+H,x0:x0+W]=m
    if not m.any(): continue
    # fill inward-out: each pass, masked pixels next to known ones take their known neighbours' mean
    for _ in range(400):
        if not m.any(): break
        acc=np.zeros_like(C); n=np.zeros(m.shape,np.float32); k=~m
        for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
            kk=sh(k,dy,dx); acc+=sh(C,dy,dx)*kk[...,None]; n+=kk
        f=m&(n>0); C[f]=acc[f]/n[f][:,None]; m=m&~f
    A[y0:y0+H,x0:x0+W]=C
print('pixels refilled per cell:',tot)
Image.fromarray(A.clip(0,255).astype(np.uint8)).save(out)
vz=np.asarray(Image.open(src).convert('RGB')).copy(); vz[V]=[255,0,0]; Image.fromarray(vz).save(viz)
