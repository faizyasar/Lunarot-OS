# generic bindings: the back leather mirrored onto the front, then a duotone per book through the leather only
import numpy as np, base64, io, sys
from PIL import Image, ImageOps
src=Image.open('/home/user/Lunarot-OS/lab/skin-cats.webp').convert('RGB')   # 1080x740, 10 px per map unit
u=10
back=src.crop((64*u,10*u,108*u,74*u))
sk=src.copy(); sk.paste(ImageOps.mirror(back),(10*u,10*u))
A=np.asarray(sk).astype(np.float32)/255
leather=np.zeros(A.shape[:2],bool); leather[10*u:74*u,0:10*u]=True; leather[10*u:74*u,10*u:54*u]=True; leather[10*u:74*u,64*u:108*u]=True
L=(A*[.299,.587,.114]).sum(2)
lo,hi=np.percentile(L[leather],2),np.percentile(L[leather],98); Ln=np.clip((L-lo)/(hi-lo),0,1)
BOOKS={  # dark, light of the duotone; contrast curve
 'deka-archives':((34,8,10),(168,92,70),1.0),
 'dossier':((14,22,16),(132,140,98),1.0),
 'metamorphosis':((8,8,14),(96,98,124),1.15),
}
for name,(d,l,g) in BOOKS.items():
    t=Ln**g; d=np.array(d)/255; l=np.array(l)/255
    C=A.copy(); C[leather]=(d+(l-d)*t[...,None])[leather]
    im=Image.fromarray((C*255).clip(0,255).astype(np.uint8)).resize((540,370),Image.LANCZOS)
    b=io.BytesIO(); im.save(b,'webp',quality=62,method=6); open(name+'.uri','w').write('data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode())
    im.save(name+'.png'); print(name,len(b.getvalue()))
