/* Independent check of browser zoom and field reachability in real admin pages. */
const {chromium}=require("playwright"), assert=require("node:assert/strict");
const fs=require("node:fs"),path=require("node:path");
const {base,url,hash,source,frame}=require("./r17_measure.cjs");
const out=process.env.WPS_EVIDENCE_DIR;
(async()=>{
    assert(out && !path.resolve(out).startsWith(path.resolve(__dirname,"../..")));
    const ext=path.join(out,"zoom-extension");fs.mkdirSync(ext,{recursive:true});
    fs.writeFileSync(path.join(ext,"manifest.json"), JSON.stringify({name:"Local admin zoom check",version:"1",manifest_version:3,background:{service_worker:"zoom.js"}}));
    fs.writeFileSync(path.join(ext,"zoom.js"),"chrome.runtime.onInstalled.addListener(()=>{});");
    const ctx=await chromium.launchPersistentContext("",{channel:"msedge",headless:true,viewport:null,
        args:["--disable-extensions-except="+ext,"--load-extension="+ext,"--window-size=1440,1000"]});
    try{
        const worker=ctx.serviceWorkers()[0]||await ctx.waitForEvent("serviceworker",{timeout:8000});
        const data={producer:hash(__filename),fixture:source(),cases:[]};
        await ctx.route("**/*",route=>["127.0.0.1"].includes(new URL(route.request().url()).hostname)?route.continue():route.abort());
        for(const host of ["minimum","current"]){
            const p=await ctx.newPage();p.setDefaultTimeout(7500);
            await p.goto(base(host)+"/wp-login.php");await p.fill("#user_login","wps-admin");await p.fill("#user_pass",process.env.WPS_ADMIN_PASSWORD);
            await Promise.all([p.waitForURL(/wp-admin\//),p.click("#wp-submit")]);
            for(const view of ["simple","discovery","workspace"]){
                await p.goto(url(host,view,"fa"));await p.waitForSelector("#wps-root[data-state=ready]");
                const zoom=await worker.evaluate(async()=>{
                    const [tab]=await chrome.tabs.query({active:true,currentWindow:true});
                    await chrome.tabs.setZoom(tab.id,2);return chrome.tabs.getZoom(tab.id);
                });
                assert.equal(zoom,2);await p.evaluate(frame);
                const target={simple:"#wps-title",discovery:"#wps-search",workspace:"#wps-report-filter"}[view];
                await p.focus(target);
                const check=await p.evaluate(()=>{
                    const el=document.activeElement;el.scrollIntoView({block:"center"});
                    const r=el.getBoundingClientRect();
                    return {width:innerWidth,scale:devicePixelRatio,overflow:document.documentElement.scrollWidth>innerWidth,
                        unobscured:document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)===el};
                });
                console.log(host,view,zoom,check);
                assert(check.unobscured&&!check.overflow);
                const file=host+"-"+view+"-browser.png";
                const dir=path.join(out,"native");fs.mkdirSync(dir,{recursive:true});
                // Native zoom changes CSS coordinates. Capture the full physical viewport.
                const session=await ctx.newCDPSession(p);
                const {data:png}=await session.send("Page.captureScreenshot",{format:"png",fromSurface:true});
                const bytes=Buffer.from(png,"base64");
                assert(bytes.readUInt32BE(16)>=check.width*2);
                fs.writeFileSync(path.join(dir,file),bytes);
                await session.detach();
                data.cases.push({host,view,zoom,...check,file,sha256:hash(path.join(dir,file))});
            }
            await p.close();
        }
        fs.writeFileSync(path.join(out,"native/report.json"),JSON.stringify(data,null,2)+"\n");
    }finally{await ctx.close();}
})().catch(err=>{console.error(err);process.exitCode=1;});
