"""Read/modify/write the __bundler single-file format (manifest of base64[/gzip] assets + JSON template)."""
import json,base64,gzip,re
OPEN_M='<script type="__bundler/manifest">'
OPEN_T='<script type="__bundler/template">'
def _span(s,open_tag):
    i=s.find(open_tag)
    if i<0: return None
    b=i+len(open_tag); e=s.find('</script>',b); return b,e
class Bundle:
    def __init__(self,text):
        self.text=text
        self.mspan=_span(text,OPEN_M); self.tspan=_span(text,OPEN_T)
        self.manifest=json.loads(text[self.mspan[0]:self.mspan[1]]) if self.mspan else {}
        self.template=json.loads(text[self.tspan[0]:self.tspan[1]]) if self.tspan else None
        self.orig_template=self.template
    def get(self,uuid):
        v=self.manifest[uuid]; d=base64.b64decode(v['data'])
        return gzip.decompress(d) if v.get('compressed') else d
    def put(self,uuid,data:bytes):
        v=self.manifest[uuid]
        if v.get('compressed'): data=gzip.compress(data,9,mtime=0)
        v['data']=base64.b64encode(data).decode()
    def dump(self):
        s=self.text
        parts=[]
        spans=sorted([(self.mspan,'m'),(self.tspan,'t')],key=lambda x:x[0][0] if x[0] else -1)
        out=[];pos=0
        for sp,k in spans:
            if not sp: continue
            out.append(s[pos:sp[0]])
            if k=='m': out.append(json.dumps(self.manifest,separators=(',',':')))
            else:
                if self.template==self.orig_template: out.append(s[sp[0]:sp[1]])
                else: out.append(json.dumps(self.template,ensure_ascii=False).replace('</','<\\/'))
            pos=sp[1]
        out.append(s[pos:]); return ''.join(out)
