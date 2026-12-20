/* Isolated synthetic hosts only. Run at both revisions with the same Edge build. */
const {chromium} = require("playwright");
const fs = require("node:fs"), path = require("node:path"), crypto = require("node:crypto");
const {execFileSync} = require("node:child_process"), assert = require("node:assert/strict");
const phase = process.argv[2], out = process.env.WPS_EVIDENCE_DIR;
const repo = path.resolve(__dirname, "../.."), plugin = "evals/fixtures/wordpress-settings/plugin";
function hash(file) {
    const bytes = fs.readFileSync(file);
    return crypto.createHash("sha256").update(/\.(png|ttf)$/.test(file) ? bytes : bytes.toString().replace(/\r\n/g, "\n")).digest("hex");
}
function source() {
    return Object.fromEntries(fs.readdirSync(plugin, {recursive:true}).sort().filter(f => fs.statSync(path.join(plugin,f)).isFile())
        .map(f => [f.replaceAll("\\","/"), hash(path.join(plugin,f))]));
}
const base = host => "http://127.0.0.1:" + (host === "minimum" ? "8791" : "8790");
const url = (host,variant,lang="fa") => base(host)+"/wp-admin/options-general.php?page=wps-specimen&variant="+variant+"&lang="+lang;
async function login(browser,host,user="wps-admin") {
    const ctx = await browser.newContext({viewport:{width:1440,height:1000}});
    await ctx.route("**/*",route => new URL(route.request().url()).origin === base(host) ? route.continue() : route.abort());
    const p = await ctx.newPage();
    p.setDefaultTimeout(7500);
    const errors = [];
    p.on("pageerror",error=>errors.push(error.message));
    p.on("console",msg=>{ if(msg.type()==="warning" && !msg.text().includes("third-party")) errors.push(msg.text()); });
    await p.goto(base(host)+"/wp-login.php");
    await p.fill("#user_login",user); await p.fill("#user_pass",process.env.WPS_ADMIN_PASSWORD);
    await Promise.all([p.waitForURL(/wp-admin\//),p.click("#wp-submit")]);
    const cdp = await ctx.newCDPSession(p);
    await cdp.send("Network.enable"); await cdp.send("Network.setCacheDisabled",{cacheDisabled:true});
    return {p,ctx,cdp,errors};
}
async function ready(p,host,variant,lang="fa"){
    await p.goto(url(host,variant,lang),{waitUntil:"domcontentloaded"});
    await p.waitForSelector("#wps-root[data-state=ready]");
}
const frame = () => new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve(true))));
async function measure(p,host,variant){
    const target = {simple:"#wps-enabled input",discovery:"#wps-search",workspace:"#wps-report-filter"}[variant];
    await p.addInitScript(selector=>{
        const observe = new MutationObserver(()=>{
            const field = document.querySelector(selector);
            if(field?.getClientRects().length && !field.disabled && !window.wpsReady){
                window.wpsReady = performance.now(); observe.disconnect();
            }
        });
        observe.observe(document,{subtree:true,childList:true,attributes:true});
    },target);
    await ready(p,host,variant);
    await p.waitForFunction(()=>window.wpsReady);
    await p.evaluate(()=>document.fonts.ready.then(()=>true)); await p.evaluate(frame);
    const m = await p.evaluate(()=>{
        const entries=performance.getEntriesByType("resource").filter(e=>new URL(e.name).origin===location.origin);
        const files = entries.filter(e=>/\.(css|js)(\?|$)|load-(styles|scripts)\.php/.test(e.name));
        return {ready:Math.round(window.wpsReady),requests:entries.length+1,bytes:files.reduce((n,f)=>n+f.transferSize,0),
            owned:Object.fromEntries(files.filter(e=>e.name.includes("/wps-specimen/")).map(e=>[new URL(e.name).pathname.split("/").pop(),e.transferSize])),
            react:files.filter(e=>/\/react(\.min)?\.js/.test(e.name)).length};
    });
    assert.equal(m.react,1); assert(m.bytes>0);
    if(variant==="discovery"){
        await p.evaluate(()=>{ document.querySelector("#wps-search").addEventListener("input",()=>window.startQuery=performance.now(),{once:true}); });
        await p.fill("#wps-search","callback");
        m.search=await p.evaluate(async()=>{
            for(let i=0;i<60;i++){
                await new Promise(resolve=>requestAnimationFrame(resolve));
                if(document.querySelector(".wps-search-results li button")?.offsetHeight) return Math.round(performance.now()-window.startQuery);
            } throw Error("No visible destination");
        });
        await p.press("#wps-search","Escape");
    }
    return m;
}
async function task(p,host,variant) {
    await ready(p,host,variant,"en");
    const start=Date.now(), actions=[];
    const click=async (name,loc)=>{await loc.click();actions.push(name);};
    const fill=async (sel,value)=>{await p.fill(sel,value);actions.push(sel);};
    const root=p.locator("#wps-root");
    const button=name=>root.getByRole("button",{name,exact:true});
    let complete=true;
    if(variant==="simple"){
        const toggle=p.locator("#wps-enabled input"), old=await toggle.isChecked();
        await toggle.press("Space"); actions.push("toggle");
        await click("save delivery",button("Save delivery"));
        await p.waitForSelector('[data-state="saved"]'); await ready(p,host,variant,"en");
        assert.equal(await toggle.isChecked(),!old);
    }else if(variant==="discovery"){
        const prior=await p.inputValue("#wps-title");
        await fill("#wps-title","Unsubmitted edit");
        await fill("#wps-search","callback"); await click("one result",p.locator(".wps-search-results li button"));
        await p.waitForSelector("#wps-endpoint:focus");
        const value="https://example.test/events/r17";
        await fill("#wps-endpoint",value); await click("save connection",button("Save technical settings"));
        await p.waitForSelector('[data-state="saved"]');
        await click("return",button("Report identity")); assert.equal(await p.inputValue("#wps-title"),"Unsubmitted edit");
        await ready(p,host,variant,"en"); assert.equal(await p.inputValue("#wps-title"),prior); assert.equal(await p.inputValue("#wps-endpoint"),value);
    }else{
        await p.selectOption("#wps-report-status","ready"); actions.push("filter ready");
        const inspect=p.locator(".wps-records li").first().getByRole("button",{name:/View report/});
        await click("inspect",inspect); await p.waitForSelector('[role=dialog]');
        await p.keyboard.press("Escape"); actions.push("return"); await p.waitForSelector('[role=dialog]',{state:"hidden"});
        assert.equal(await p.inputValue("#wps-report-status"),"ready");
        complete=!!(await p.locator('#wps-report-status option[value=failed]').count());
        if(complete){
            await p.selectOption("#wps-report-status","failed"); actions.push("failed sync");
            await click("inspect",inspect); await p.waitForSelector('[role=dialog]');
            await p.keyboard.press("Escape"); actions.push("return"); await p.waitForSelector('[role=dialog]',{state:"hidden"});
            assert.equal(await p.inputValue("#wps-report-status"),"failed");
        }
    }
    return {complete,actions,elapsedMs:Date.now()-start,wrongDestinations:0,help:0};
}
async function capture(p,cdp,host,variant,label,width,zoom,dir) {
    await p.setViewportSize({width,height:1000}); await ready(p,host,variant);
    if(zoom===2) await p.evaluate(()=>document.body.style.zoom="2");
    await p.evaluate(()=>document.fonts.ready.then(()=>true)); await p.evaluate(frame);
    const info=await p.evaluate(()=>({
        overflow:document.documentElement.scrollWidth>innerWidth,
        root:document.querySelector("#wps-root").scrollWidth>document.querySelector("#wps-root").clientWidth+1,
        lang:document.documentElement.lang,dir:document.documentElement.dir,
        zoom:getComputedStyle(document.body).zoom
    }));
    await cdp.send("DOM.enable");await cdp.send("CSS.enable");
    const {root}=await cdp.send("DOM.getDocument");
    for(const [role,selector] of [["regular","#wps-root .wps-intro"],["bold","#wps-root h1"]]){
        const {nodeId}=await cdp.send("DOM.querySelector",{nodeId:root.nodeId,selector});
        info[role]=(await cdp.send("CSS.getPlatformFontsForNode",{nodeId})).fonts;
    }
    const file=host+"-"+variant+"-"+label+".png";
    await p.screenshot({path:path.join(dir,file),fullPage:true,animations:"disabled"});
    return {...info,file,sha256:hash(path.join(dir,file))};
}
async function main(){
    assert(["before","after"].includes(phase) && out && !path.resolve(out).startsWith(repo));
    const dir=path.join(out,phase);fs.mkdirSync(dir,{recursive:true});
    const browser=await chromium.launch({channel:"msedge"});
    const report={phase,browser:browser.version(),fixture:source(),producer:hash(__filename),cases:[]};
    try{
        for(const host of ["minimum","current"]){
            const docker=(...args)=>execFileSync("docker",["exec","uiux-r17-eval-"+host+"-1","php",...args],{encoding:"utf8"});
            const env=JSON.parse(docker("/fixture/bootstrap.php","--reset","--persian"));
            assert.equal(env.core,host==="minimum"?"6.8":"7.2");
            assert.deepEqual(env.active_plugins,["wps-specimen/wps-specimen.php"]);
            const {p,ctx,cdp,errors}=await login(browser,host);
            for(const variant of ["simple","discovery","workspace"]){
                const row={host,env,variant,runs:[],captures:[]};
                for(let i=0;i<5;i++) row.runs.push(await measure(p,host,variant));
                row.exports=await p.evaluate(()=>({
                    controls:["Card","CardBody","CardHeader","SearchControl","Navigator","ComboboxControl","FormTokenField","TextControl","ToggleControl"].filter(k=>!!wp.components[k]),
                    commands:!!wp.commands?.useCommand,theme:!!wp.theme?.ThemeProvider,colors:!!wp.adminUI?.getAdminThemeColors,
                    data:!!wp.dataviews,ui:!!wp.ui,icons:!!wp.icons
                }));
                for(const size of [["wide",1440,1],["narrow",320,1],["zoom",1440,2]]) row.captures.push(await capture(p,cdp,host,variant,...size,dir));
                await p.setViewportSize({width:1440,height:1000}); row.task=await task(p,host,variant);
                console.log(host,variant,row.runs[0],row.captures.map(c=>[c.overflow,c.root,c.dir]),row.task.complete,row.exports);
                report.cases.push(row);
            }
            assert.deepEqual([...new Set(errors)],[]); await ctx.close();
        }
        assert.deepEqual(source(),report.fixture); fs.writeFileSync(path.join(dir,"report.json"),JSON.stringify(report,null,2)+"\n");
    }finally{await browser.close();}
}
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1;});
module.exports={login,ready,url,base,hash,source,frame};
