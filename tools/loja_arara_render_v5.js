const {chromium}=require('playwright');const fs=require('fs');
(async()=>{
  const out='/tmp/claude-0/s/626882520215/scratchpad/frames5';fs.mkdirSync(out,{recursive:true});
  const b=await chromium.launch();const p=await b.newPage({viewport:{width:540,height:960},deviceScaleFactor:2});
  p.on('pageerror',e=>console.log('ERR',e.message));
  await p.goto('http://localhost:8769/index.html?render');await p.waitForFunction('window.READY===true',null,{timeout:30000});
  const FPS=30,N=Math.round(await p.evaluate('DUR')*FPS);
  for(let i=0;i<N;i++){await p.evaluate(t=>setTime(t),i/FPS);await p.screenshot({path:`${out}/f${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:93})}
  console.log('frames',N);await b.close();
})();
