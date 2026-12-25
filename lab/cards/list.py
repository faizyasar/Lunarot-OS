# writes art/list.json from the pictures in art/: run after adding or renaming any
import json,os
d=os.path.join(os.path.dirname(os.path.abspath(__file__)),'art')
L={os.path.splitext(f)[0]:f for f in sorted(os.listdir(d)) if f.lower().endswith(('.jpg','.jpeg','.png','.webp'))}
json.dump(L,open(os.path.join(d,'list.json'),'w'),indent=0);print(len(L),'pictures')
