const fs=require('fs');
const {JSDOM,VirtualConsole}=require('jsdom');
const html=fs.readFileSync('/home/sandbox/essentials-page/dist/hpage_protected_test.html','utf8');
function load(url){
  return new Promise((resolve)=>{
    const vc=new VirtualConsole(); vc.on('jsdomError',()=>{});
    const dom=new JSDOM(html,{url,runScripts:'dangerously',virtualConsole:vc});
    dom.window.addEventListener('load',()=>setTimeout(()=>resolve(dom),300));
  });
}
(async()=>{
  let fail=0;
  // 1) allowed host: decode must happen (this is the regression case)
  let d=await load('https://almoatn1.yoo7.com/h99-test');
  let w=d.window;
  const data=w.DATA, cats=w.CATS;
  console.log('T1 allowed host: DATA isArray',Array.isArray(data),'len',data&&data.length,'| CATS decoded:',typeof cats!=='undefined');
  if(!Array.isArray(data)||data.length!==117){fail++;console.log('  FAIL: DATA not decoded on allowed host');}
  const cards=w.document.querySelectorAll('.card, [data-prog], .prog').length;
  console.log('  rendered card-ish nodes:',cards,'| cards container children:',(w.document.getElementById('cards')||{}).childElementCount);
  const credit=w.document.getElementById('awad-credit');
  console.log('  credit present:',!!credit,'| body not wiped:',!((w.document.body.textContent||'').includes('غير أصلية')));
  d.window.close();
  // 2) foreign host: wipe
  d=await load('https://copycat.example.com/h99-test'); w=d.window;
  const wiped=(w.document.body.textContent||'').includes('غير أصلية')||w.document.title==='الصفحة الأصلية';
  console.log('T2 foreign host: wiped =',wiped); if(!wiped)fail++;
  d.window.close();
  // 3) credit removal within 5s interval -> wipe
  d=await load('https://almoatn.yoo7.com/h18-x'); w=d.window;
  const c2=w.document.getElementById('awad-credit'); if(c2)c2.remove();
  await new Promise(r=>setTimeout(r,5600));
  const wiped2=(w.document.body.textContent||'').includes('غير أصلية');
  console.log('T3 credit removed: wiped within 5s =',wiped2); if(!wiped2)fail++;
  d.window.close();
  console.log(fail===0?'ALL REAL-DOM TESTS PASS':'FAILURES: '+fail);
  process.exit(fail?1:0);
})();
