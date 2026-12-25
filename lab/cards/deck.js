/* the deck, in the order and file names of the reference set: 00-TheFool … 21-TheWorld, then each suit 01-14, then the back */
const ROM=['0','I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV','XV','XVI','XVII','XVIII','XIX','XX','XXI'];
const MAJ=['The Fool','The Magician','The High Priestess','The Empress','The Emperor','The Hierophant','The Lovers','The Chariot','Strength','The Hermit','Wheel of Fortune','Justice','The Hanged Man','Death','Temperance','The Devil','The Tower','The Star','The Moon','The Sun','Judgement','The World'];
const RANK=['Ace','Two','Three','Four','Five','Six','Seven','Eight','Nine','Ten','Page','Knight','Queen','King'];
const SUIT=['Cups','Pentacles','Swords','Wands'];
const DECK=[...MAJ.map((n,i)=>({file:`${String(i).padStart(2,'0')}-${n.replace(/ /g,'').replace('of','Of')}`,name:n,num:ROM[i],major:true})),
 ...SUIT.flatMap(s=>RANK.map((r,i)=>({file:`${s}${String(i+1).padStart(2,'0')}`,name:`${r} of ${s}`,num:i>0&&i<10?ROM[i+1]:'',suit:s,rank:i+1})))];
if(typeof module!='undefined')module.exports={DECK};
