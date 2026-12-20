/* Additional checks for the WordPress design references, with synthetic data. */
const assert=require("node:assert/strict"), fs=require("node:fs"), path=require("node:path");
const {chromium}=require("playwright"), {execFileSync}=require("node:child_process");
const {login,ready,url,base,hash,source,frame}=require("./r17_measure.cjs");
const out=process.env.WPS_EVIDENCE_DIR, stage=Number(process.argv[2]||5);
const state=(p,name)=>p.waitForSelector("#wps-root[data-state="+name+"]");
const root=p=>p.locator("#wps-root");
const button=(p,name)=>root(p).getByRole("button",{name,exact:true});
const focus=(p,selector)=>p.waitForFunction(sel=>document.activeElement.matches(sel),selector);
async function neighbor(p,host){
    await p.goto(base(host)+"/wp-admin/profile.php"); await p.waitForSelector("#your-profile");
    return p.evaluate(()=>{
        if(document.querySelector('[src*="/wps-specimen/"],[href*="/plugins/wps-specimen/"]')) throw Error("Leaked plugin resources");
        const style=getComputedStyle(document.querySelector("h1"));
        return [style.color,style.fontFamily,style.fontSize,style.lineHeight,style.getPropertyValue("--wps-ink")];
    });
}
async function short(p,host){
    const original=await neighbor(p,host);
    assert.equal(original.at(-1),"");
    for(const width of [1440,320]){
        await p.setViewportSize({width,height:960});
        await ready(p,host,"simple","en");
        assert.equal(await root(p).locator(".wps-section").count(),2);
        assert.equal(await root(p).locator("nav,.wps-search").count(),0);
        const title=p.locator("#wps-title"),toggle=p.locator("#wps-enabled input");
        const prior=await toggle.isChecked();
        await toggle.press("Space"); await title.fill("");
        await state(p,"ready"); await button(p,"Save report").click(); await state(p,"rejected");
        await focus(p,"#wps-title");
        const links=await title.evaluate(el=>[el.labels[0].innerText,document.getElementById(el.getAttribute("aria-describedby"))?.innerText,el.getAttribute("aria-invalid")]);
        assert.match(links[0],/weekly reports/i);assert.match(links[1],/80/);assert.equal(links[2],"true");
        assert.equal(await toggle.isChecked(),!prior);
        await title.fill("Digest "+width);
        await p.locator(".wps-review summary").click();
        await p.selectOption(".wps-review select","reject");
        await button(p,"Save report").click(); await p.waitForSelector(".wps-status.is-error");
        await p.waitForFunction(()=>!document.querySelector("#wps-title").hasAttribute("aria-invalid") && !document.querySelector("#wps-root .wps-actions button").disabled);
        assert.equal(await title.inputValue(),"Digest "+width);assert.equal(await toggle.isChecked(),!prior);
        await p.selectOption(".wps-review select","delay");
        await title.focus(); await p.keyboard.press("Tab");
        await focus(p,".wps-actions button:focus-visible");
        assert.ok(await p.evaluate(()=>parseFloat(getComputedStyle(document.activeElement).outlineWidth)>=2));
        await p.keyboard.press("Enter"); await state(p,"saving"); await state(p,"saved");
        assert.equal(await toggle.isChecked(),!prior);
        assert.match(await p.innerText(".wps-status"),/Report identity/);
        await button(p,"Save delivery").click(); await state(p,"saving"); await state(p,"saved");
        await ready(p,host,"simple","en");
        assert.equal(await title.inputValue(),"Digest "+width);assert.equal(await toggle.isChecked(),!prior);
        assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
        assert.equal(await toggle.evaluate(el=>!!el.labels.length && !!document.getElementById(el.getAttribute("aria-describedby"))),true);
    }
    assert.deepEqual(await neighbor(p,host),original);
    return ["two save scopes","linked label/help/error","unrelated edit retained","keyboard and focus","rejected/delayed/reloaded","profile unchanged"];
}
async function advanced(browser,p,host){
    await ready(p,host,"discovery","en");
    const get=async()=>p.evaluate(async()=>(await (await fetch(WPSConfig.ajaxUrl+"?action=wps_specimen",{
        method:"POST",headers:{"X-WPS-Nonce":WPSConfig.nonce},body:JSON.stringify({operation:"load"})})).json()).data);
    const before=await get();
    await p.fill("#wps-title","Unsubmitted draft");
    const search=async term=>p.fill("#wps-search",term);
    const results=root(p).locator(".wps-search-results li button");
    await search("report");assert.ok(await results.count()>1);
    await search("reports@example.test");assert.equal(await results.count(),0);
    await search("callback");assert.equal(await results.count(),1);
    await results.first().click();await focus(p,"#wps-endpoint");
    assert.equal(new URL(p.url()).hash,"#wps-field-endpoint");
    await p.press(".wps-address-help summary","Enter");assert(await p.isVisible(".wps-address-help p"));
    await p.press(".wps-address-help summary","Enter");
    await p.fill("#wps-endpoint","https://example.test/notify");
    await search("inbox");await results.click();await focus(p,"#wps-email-dependency");
    const palette=await p.evaluate(()=>!!wp.commands?.useCommand);
    assert.equal(palette,host==="current");
    if(palette){
        await p.keyboard.press("Control+k");await p.waitForSelector("[role=dialog]");
        await p.keyboard.type("callback");await p.getByText("Report settings · Report endpoint",{exact:true}).waitFor();
        await p.keyboard.press("Enter");
    }else{
        await search("webhook");await results.click();
    }
    await focus(p,"#wps-endpoint");assert.equal(await p.inputValue("#wps-endpoint"),"https://example.test/notify");
    await button(p,"Save technical settings").click();await state(p,"saved");
    const after=await get();
    assert.deepEqual(after.settings,{...before.settings,advanced:{...before.settings.advanced,endpoint:"https://example.test/notify"}});
    assert.equal(await p.inputValue("#wps-title"),"Unsubmitted draft");
    const leave=p.waitForEvent("dialog").then(async d=>{assert.equal(d.type(),"beforeunload");await d.dismiss();});
    await p.evaluate(()=>{location.href="profile.php";});await leave;
    assert.equal(await p.inputValue("#wps-title"),"Unsubmitted draft");
    await p.goto(url(host,"discovery","fa")+"#wps-field-email");
    await focus(p,"#wps-email-dependency");
    for(const [term,id] of [["وب هوك","endpoint"],["وب‌هوک","endpoint"],["كليد","credentialAction"],["گیرنده","email-dependency"]]){
        await search(term);assert.equal(await results.count(),1);await results.click();await focus(p,"#wps-"+id);
    }
    await p.goto(url(host,"discovery","en")+"#wps-field-endpoint");await focus(p,"#wps-endpoint");
    await p.fill("#wps-endpoint","http://invalid.example.test");
    let release;
    const barrier=new Promise(resolve=>{release=resolve;});
    await p.route("**/admin-ajax.php?action=wps_specimen",async route=>{await barrier;await route.continue();},{times:1});
    await button(p,"Save technical settings").click();await state(p,"saving");
    await button(p,"Report identity").click();await p.fill("#wps-title","Kept");release();
    await state(p,"rejected");await focus(p,"#wps-title");
    assert.equal(await p.isVisible("#wps-endpoint"),false);
    assert.equal(new URL(p.url()).hash,"#wps-section-general");
    await button(p,"Review error: Report endpoint").press("Enter");
    await focus(p,"#wps-endpoint");
    assert.equal(await p.getAttribute("#wps-endpoint","aria-invalid"),"true");
    assert.equal(await p.inputValue("#wps-title"),"Kept");
    await p.fill("#wps-endpoint","https://example.test/retry");
    const peer=await login(browser,host,"wps-second");
    await ready(peer.p,host,"discovery","en");await peer.p.fill("#wps-title","Concurrent edit");
    await button(peer.p,"Save report").click();await state(peer.p,"saved");await peer.ctx.close();
    await button(p,"Save technical settings").click();await state(p,"conflict");
    assert.equal(await p.inputValue("#wps-endpoint"),"https://example.test/retry");
    assert.equal((await get()).settings.advanced.endpoint,after.settings.advanced.endpoint);
    const reader=await login(browser,host,"wps-reader");
    const response=await reader.p.goto(url(host,"discovery","en")+"#wps-field-endpoint");
    assert.equal(response.status(),403);assert.equal(await reader.p.locator("#wps-root, #wps-app-js, #wps-discovery-js").count(),0);
    assert.doesNotMatch(await reader.p.content(),/wps-specimen\/endpoint|example\.test\/notify|WPSConfig/);
    await reader.ctx.close();
    return [palette?"native command":"search fallback","direct fragment","ambiguous and private terms","Persian aliases","dependency","guard","late validation","conflict","denied role"];
}
async function operations(browser,p,host){
    await ready(p,host,"workspace","en");
    const calls=[];
    p.on("request",r=>{if(r.url().includes("action=wps_specimen"))calls.push(r.method());});
    await p.fill("#wps-report-filter","REP"); await p.selectOption("#wps-report-status","failed");
    await p.selectOption("#wps-order","desc");
    const opener=root(p).getByRole("button",{name:/^View report:/});
    await p.locator(".wps-records input").first().check();
    await button(p,"Next page").click();await focus(p,"#wps-list-count");
    await p.locator(".wps-records input").check();
    await opener.press("Enter");
    await p.waitForSelector("[role=dialog]");assert.match(await p.innerText("[role=dialog]"),/REP-206.*Sync failed/s);
    await p.keyboard.press("Escape");await p.waitForSelector("[role=dialog]",{state:"hidden"});
    assert(await opener.evaluate(el=>el===document.activeElement));
    assert.equal(await p.inputValue("#wps-report-filter"),"REP");assert.equal(await p.inputValue("#wps-report-status"),"failed");
    assert.equal(await p.inputValue("#wps-order"),"desc"); assert(await p.locator(".wps-records input").isChecked());
    assert.match(await p.innerText("#wps-list-count"),/3–3 of 3.*2$/);
    await button(p,"Previous page").click();assert(await p.locator(".wps-records input").first().isChecked());
    await p.fill("#wps-report-filter","not-present"); assert.match(await root(p).innerText(),/No reports match/);
    await button(p,"Clear filters").click(); assert.match(await p.innerText("#wps-list-count"),/filter 0/);
    await p.click(".wps-review summary");
    for(const mode of ["empty","error","stale"]){
        await p.selectOption("#wps-condition",mode);
        assert.equal(await p.locator(".wps-records li").count(),mode==="stale"?2:0);
        if(mode==="empty")assert.match(await root(p).innerText(),/No reports exist yet/);
        else{await button(p,"Refresh demonstration").click(); await focus(p,"#wps-reports-heading");assert.equal(await p.locator(".wps-records li").count(),2);}
    }
    await button(p,"Connection").click();assert.match(await root(p).innerText(),/unverified.*No successful check.*configuration is present.*not been checked/s);
    assert.deepEqual(calls,[]);
    await p.getByRole("link",{name:"Open connection settings"}).click();
    await p.waitForSelector("#wps-endpoint:visible");assert(await button(p,"Save technical settings").isDisabled());
    const reader=await login(browser,host,"wps-reader");
    const denied=await reader.p.goto(url(host,"workspace","en"));assert.equal(denied.status(),403);
    assert.doesNotMatch(await reader.p.content(),/wps-workspace-js|REP-204/);await reader.ctx.close();
    return ["filtered and sorted two pages","stable selection and focus","empty vs no match","stale and failed recovery","independent connection facts","hybrid link","denied operator"];
}
async function feedback(browser,host){
    const traces=[];
    for(const mode of ["standard","reduced","ownerMotion","userMotion"]){
        const {p,ctx,errors}=await login(browser,host);
        try{
            if(mode==="reduced")await p.emulateMedia({reducedMotion:"reduce"});
            await p.addInitScript(mode=>{
                // Simulate resolved settings before the no-build entry runs.
                Object.defineProperty(window,"WPSConfig",{configurable:true,set(config){
                    if(mode.endsWith("Motion"))config[mode]="off";
                    if(mode!=="standard")config.icons="unavailable";
                    Object.defineProperty(window,"WPSConfig",{value:config,writable:true});
                }});
            },mode);
            const writes=[];
            p.on("request",r=>{
                if(r.url().includes("action=wps_specimen") && r.postDataJSON().operation!=="load") writes.push(r.postDataJSON().operation);
            });
            await ready(p,host,"discovery","en");
            await button(p,"Technical connection settings").press("Enter");
            const summary=p.locator(".wps-address-help summary");
            await summary.press("Enter");await summary.press("Enter");
            assert.equal(await summary.evaluate(el=>el.parentElement.open),false);
            await button(p,"Report delivery").press("Enter");
            const reset=button(p,"Reset delivery section");
            if(mode!=="standard")assert.equal(await reset.evaluate(el=>getComputedStyle(el).transitionDuration),"0s");
            await reset.press("Enter");await p.waitForSelector(".wps-modal");
            assert.equal(await p.getByRole("dialog",{name:"Reset delivery settings?"}).count(),1);
            if(mode!=="standard"){
                assert(await p.locator(".wps-modal").evaluate(el=>getComputedStyle(el).animationName==="none"));
            }
            await p.keyboard.press("Escape");await p.waitForSelector(".wps-modal",{state:"hidden"});
            assert(await reset.evaluate(el=>el===document.activeElement));
            await p.locator("#wps-search").focus();await p.waitForTimeout(300);await focus(p,"#wps-search");
            await button(p,"Report identity").press("Enter");
            await p.fill("#wps-title","Review "+mode);
            await p.press(".wps-review summary","Enter");await p.selectOption(".wps-review select","delay");
            await button(p,"Save report").evaluate(el=>{el.click();el.click();});
            await state(p,"saving");assert.match(await p.innerText(".wps-status"),/Saving/);
            await p.fill("#wps-title","Later draft "+mode);
            await p.focus("#wps-search");await state(p,"saved");await focus(p,"#wps-search");
            assert.equal(await p.inputValue("#wps-title"),"Later draft "+mode);
            assert.equal(await p.locator(".wps-mark[aria-hidden=true]").count(),mode==="standard"?1:0);
            assert(await p.isVisible(".wps-unsaved"));
            await p.selectOption(".wps-review select","response_loss");
            await button(p,"Save report").press("Enter");await state(p,"unknown");
            assert.match(await p.innerText(".wps-status"),/unknown/);
            assert(await button(p,"Save report").isDisabled());
            await button(p,"Check saved outcome").press("Enter");await state(p,"saved");
            assert.equal(await p.locator(".wps-unsaved").count(),0);
            assert.deepEqual(writes,["save","save"]);assert.deepEqual(errors,[]);
            traces.push({mode,writes,returnedFocus:true,reconciled:true});
        }finally{await ctx.close();}
    }
    return traces;
}
async function main(){
    assert(out && !path.resolve(out).startsWith(path.resolve(__dirname,"../..")) && stage>=2 && stage<=5);
    const browser=await chromium.launch({channel:"msedge"});
    const report={browser:browser.version(),fixture:source(),producer:hash(__filename),hosts:{}};
    try{
        for(const host of ["minimum","current"]){
            const project=process.env.WPS_R18==="1"?"uiux-r18-audit":"uiux-r17-eval";
            const env=JSON.parse(execFileSync("docker",["exec",project+"-"+host+"-1","php","/fixture/bootstrap.php","--reset","--persian"]));
            assert.equal(env.core,host==="minimum"?"6.8":"7.2");
            const {p,errors,ctx}=await login(browser,host);
            const row=report.hosts[host]={env};
            row.short=await short(p,host);console.log(host,row.short);
            if(stage>=3){ row.advanced=await advanced(browser,p,host);console.log(host,row.advanced); }
            if(stage>=4){ row.operations=await operations(browser,p,host);console.log(host,row.operations); }
            if(stage>=5){ row.feedback=await feedback(browser,host);console.log(host,row.feedback); }
            // Additional stage checks
            assert.deepEqual([...new Set(errors)],[]);await ctx.close();
        }
        assert.deepEqual(source(),report.fixture);
        fs.writeFileSync(path.join(out,"checks-"+stage+".json"),JSON.stringify(report,null,2)+"\n");
    }finally{await browser.close();}
}
main().catch(e=>{console.error(e);process.exitCode=1;});
