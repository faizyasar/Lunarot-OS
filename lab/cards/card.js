/* one card, drawn at 300 x 527 like the reference set: a thin ink margin, the bone card with round corners,
   the picture in an ink frame, the number at its head, the name on a plate at the foot. The back is one design for all 78,
   the same either way up so a reversed card cannot be told before it turns. */
const INK='#000',BONE='#efede8',W=300,H=527;
const css=`
.cd{position:relative;width:${W}px;height:${H}px;background:${INK};flex:none;font-family:'Cormorant Garamond',Georgia,serif}
.cd .bd{position:absolute;inset:6px;border-radius:10px;background:${BONE};overflow:hidden}
.cd .art{position:absolute;left:4px;right:4px;top:4px;bottom:40px;border:1.6px solid ${INK};overflow:hidden;background:${BONE}}
.cd .art canvas,.cd .art img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.cd .ph{position:absolute;inset:0;display:grid;place-items:center;background:repeating-linear-gradient(45deg,#0000 0 6px,#00000012 6px 7px),${BONE};color:#0004;font:400 64px 'Cormorant Garamond',serif}
.cd .no{position:absolute;left:50%;top:0;transform:translateX(-50%);min-width:30px;padding:1px 9px 3px;background:${BONE};border:1.6px solid ${INK};border-top:0;color:${INK};font:600 17px/1 'Cormorant Garamond',serif;letter-spacing:.08em;text-align:center}
.cd .nm{position:absolute;left:4px;right:4px;bottom:4px;height:33px;display:flex;align-items:center;justify-content:center;gap:.34em;color:${INK};font:600 20px/1 'Cormorant Garamond',serif;letter-spacing:.09em;text-transform:uppercase;white-space:nowrap}
.cd .nm i{font:italic 500 15px/1 'Cormorant Garamond',serif;letter-spacing:0;text-transform:none;margin:0 -.05em}
.cd .nm.sm{font-size:17px}
.cd.back .bd{background:${INK}}
.cd.back svg{position:absolute;inset:0;width:100%;height:100%}`;
/* the picture: a photo cut to the frame, then turned to ink on bone. 'dither' is dots of ink, 'tone' keeps the greys between ink and bone */
function paint(cv,img,mode,{x=.5,y=.5,zoom=1,contrast=1.15,bright=0}={}){
 const w=cv.width,h=cv.height,c=cv.getContext('2d',{willReadFrequently:true}),s=M.max(w/img.width,h/img.height)*zoom,dw=img.width*s,dh=img.height*s;
 c.fillStyle=BONE;c.fillRect(0,0,w,h);c.drawImage(img,(w-dw)*x,(h-dh)*y,dw,dh);
 const d=c.getImageData(0,0,w,h),p=d.data,L=new Float32Array(w*h);
 for(let i=0;i<w*h;i++){let v=(.299*p[i*4]+.587*p[i*4+1]+.114*p[i*4+2])/255;L[i]=M.min(1,M.max(0,(v-.5)*contrast+.5+bright))}
 const ink=[0,0,0],bone=[0xef,0xed,0xe8];
 if(mode=='dither'){ /* Atkinson: an old printer's dots, light and open */
  for(let yy=0;yy<h;yy++)for(let xx=0;xx<w;xx++){let i=yy*w+xx,o=L[i]<.5?0:1,e=(L[i]-o)/8;L[i]=o;
   for(const[a,b]of[[1,0],[2,0],[-1,1],[0,1],[1,1],[0,2]]){let X=xx+a,Y=yy+b;if(X>=0&&X<w&&Y<h)L[Y*w+X]+=e}}}
 for(let i=0;i<w*h;i++){let v=L[i];for(let k=0;k<3;k++)p[i*4+k]=ink[k]+(bone[k]-ink[k])*v}
 c.putImageData(d,0,0)}
const M=Math;
function backSVG(){
 /* rings at the centre, and a lattice of turned lines mirrored both ways, so the back reads the same upside down */
 const cx=144,cy=257.5,q=[];
 for(let k=0;k<5;k++){let y=40+k*44;q.push(`M${cx} ${y}C${cx-30} ${y+10} ${cx-60} ${y-6} ${cx-96} ${y+18}S${cx-120} ${y+50} ${cx-136} ${y+30}`)}
 for(let k=0;k<4;k++){let x=24+k*28;q.push(`M${x} 14C${x+14} 40 ${x-10} 70 ${x+6} 100`)}
 const quad=q.join(''),mir=t=>`<path d="${quad}" transform="${t}"/>`;
 return `<svg viewBox="0 0 288 515" fill="none" stroke="${BONE}" stroke-linecap="round">
 <rect x="7" y="7" width="274" height="501" rx="6" stroke-width="1.2" opacity=".8"/><rect x="12" y="12" width="264" height="491" rx="4" stroke-width=".5" opacity=".5"/>
 <g stroke-width="1.1" opacity=".55">${mir('')}${mir(`matrix(-1 0 0 1 ${2*cx} 0)`)}${mir(`matrix(1 0 0 -1 0 ${2*cy})`)}${mir(`matrix(-1 0 0 -1 ${2*cx} ${2*cy})`)}</g>
 <g transform="translate(${cx} ${cy})"><circle r="104" fill="${INK}" stroke="none"/><circle r="100" stroke-width=".7" stroke-dasharray="3 3"/><circle r="88" stroke-width=".5"/><circle r="60" stroke-width="1"/><circle r="36" stroke-width=".6"/>
 ${[...Array(12)].map((_,i)=>{let a=i/12*M.PI*2;return`<path d="M${(36*M.cos(a)).toFixed(2)} ${(36*M.sin(a)).toFixed(2)}L${(60*M.cos(a)).toFixed(2)} ${(60*M.sin(a)).toFixed(2)}" stroke-width=".6"/>`}).join('')}
 <circle r="7" stroke-width="1.2"/><path d="M0 -7V7M-7 0H7" stroke-width=".8"/></g></svg>`}
/* build one card's element; card is an entry of DECK or 'back' */
function cardEl(card){
 const e=document.createElement('div');e.className='cd';
 if(card=='back'){e.classList.add('back');e.innerHTML=`<div class="bd">${backSVG()}</div>`;return e}
 const nm=card.name.replace(/ of /,' <i>of</i> ');
 e.innerHTML=`<div class="bd"><div class="art"><div class="ph">${card.num||(card.rank==1?'A':card.name.split(' ')[0][0])}</div></div>${card.num?`<div class="no">${card.num}</div>`:''}<div class="nm${card.name.length>17?' sm':''}">${nm}</div></div>`;
 return e}
/* put a photo into a card: art/<file>.jpg, then .png, then .webp; nothing found leaves the placeholder */
function fill(e,card,mode,opt){return new Promise(res=>{const art=e.querySelector('.art');let ex=['jpg','jpeg','png','webp'],i=0;
 const tr=()=>{if(i>=ex.length)return res(false);const im=new Image;im.onload=()=>{const cv=document.createElement('canvas'),r=art.getBoundingClientRect(),k=2;cv.width=M.round((art.clientWidth)*k);cv.height=M.round((art.clientHeight)*k);paint(cv,im,mode,opt);art.querySelector('.ph')?.remove();art.prepend(cv);res(true)};im.onerror=()=>{i++;tr()};im.src=`art/${card.file}.${ex[i]}`};tr()})}
