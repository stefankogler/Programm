const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{const b=await chromium.launch();
for(const n of ['EG','OG1','PH']){const f=path.join(__dirname,'tragwerk_'+n+'.svg');const s=fs.readFileSync(f,'utf8');
const w=+s.match(/width="(\d+)"/)[1],h=+s.match(/height="(\d+)"/)[1];
const p=await b.newPage({viewport:{width:w,height:h}});await p.goto('file://'+f);await p.screenshot({path:path.join(__dirname,'tragwerk_'+n+'.png')});await p.close();}
await b.close();})();
