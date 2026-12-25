/* writes every card to out/<file>.webp at twice the size (600 x 1054): node make.cjs [asis|dither|tone]
   serve this folder first: python3 -m http.server 8792 */
const { chromium } = require('playwright');const fs=require('fs'),vm=require('vm'),{execFileSync}=require('child_process');
const c={};vm.runInNewContext(fs.readFileSync(__dirname+'/deck.js','utf8')+';this.D=DECK',c);
const mode=process.argv[2]||'asis';fs.mkdirSync(__dirname+'/out',{recursive:true});
(async()=>{const b=await chromium.launch();const p=await (await b.newContext({viewport:{width:320,height:560},deviceScaleFactor:2})).newPage();
 for(const f of ['CardBacks',...c.D.map(d=>d.file)]){await p.goto(`http://localhost:8792/card.html?f=${f}&m=${mode}`);await p.waitForSelector('body[data-done]');
  const png=__dirname+`/out/${f}.png`;await (await p.$('#card')).screenshot({path:png});
  execFileSync('python3',['-c',`from PIL import Image;im=Image.open('${png}').convert('RGB');im.save('${png.replace('.png','.webp')}',quality=82,method=6)`]);fs.unlinkSync(png)}
 await b.close()})();
