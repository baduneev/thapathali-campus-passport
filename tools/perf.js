// Run the packaged game's existing 60-second fixed-resolution route on loopback.
// Optional argument is a local saved production folder, never an external URL.
const fs=require('node:fs'), path=require('node:path'), http=require('node:http'), assert=require('node:assert/strict');
const hd=process.env.TEST_1080==='1';
const root=path.resolve(process.argv[2] || 'dist/campus-passport');
const out=path.resolve('build/perf',path.basename(root)+'-results');
fs.mkdirSync(out,{recursive:true});
const types={'.js':'text/javascript','.html':'text/html','.css':'text/css','.jpg':'image/jpeg','.svg':'image/svg+xml'};
const server=http.createServer((req,res)=>{
  const name=req.url.split('?')[0], file=path.resolve(root,'.'+(name==='/'?'/index.html':name));
  if(!file.startsWith(root+path.sep)||!fs.existsSync(file)){res.writeHead(404);return res.end()}
  res.setHeader('Content-Type',types[path.extname(file)]||'application/octet-stream');
  if(hd && file.endsWith('.js')){
    // Test-only resolution override. Leave the packaged game unchanged.
    return res.end(fs.readFileSync(file,'utf8').replace('benchmark ? 1280','benchmark ? 1920').replace('benchmark ? 720','benchmark ? 1080'));
  }
  fs.createReadStream(file).pipe(res);
});
server.listen(0,'127.0.0.1',async()=>{
  process.env.PAGE='http://127.0.0.1:'+server.address().port+'/';
  let browser;
  try{
    browser=await require('../tests/browser.js').launch();
    if(!process.env.SHOTS_ONLY){
      const p=await browser.page('?bench',hd?{w:1920,h:1080}:{});
      await p.until('alive && realistic && photosUsed');
      await p.until('$("bench").dataset.done',90000);
      const report=await p.run('JSON.parse($("bench").dataset.done)');
      assert.equal(await p.run('sharpness'),1);
      assert.deepEqual(p.errors,[]);console.log(report);
      fs.writeFileSync(path.join(out,hd?'1080.json':'bench.json'),JSON.stringify(report,null,2));await p.close();
    }
    if(hd)return;
    const p=await browser.page('?at=1',{calm:true});
    await p.until('alive && realistic && photosUsed');
    // Let the keyboard focus ring finish fading before the matched captures.
    await new Promise(ok=>setTimeout(ok,1800));
    for(const [id,key] of [[1,'golden'],[7,'midday'],[15,'night'],[17,'morning']]){
      await p.run(`picked=${id-1};$('jump').onclick();lighting.value="${key}";lighting.onchange();wake()`);
      await p.until('sharpness===1 && !queued && !flight');
      assert.equal(await p.run("view.getContext('webgl2').getError()"),0);
      const pic=await p.cmd('Page.captureScreenshot',{format:'png'});
      fs.writeFileSync(path.join(out,key+'.png'),Buffer.from(pic.data,'base64'));
    }
    assert.deepEqual(p.errors,[]);await p.close();
  }catch(e){console.error(e);process.exitCode=1}
  finally{if(browser)await browser.close();server.close()}
});
