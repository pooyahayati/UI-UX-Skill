/* Isolated R18 fixtures only. Uses the disposable second administrator for revocation. */
const assert = require("node:assert/strict");
const fs = require("node:fs"), path = require("node:path");
const {execFileSync} = require("node:child_process");
const {chromium} = require("playwright");
const {login, ready, hash, source} = require("./r17_measure.cjs");
const out = process.env.WPS_EVIDENCE_DIR;
const button = (p, name) => p.locator("#wps-root").getByRole("button", {name, exact:true});
const state = (p, value) => p.waitForSelector("#wps-root[data-state=" + value + "]");
const ajax = "**/admin-ajax.php?action=wps_specimen";

async function labels(p, host, lang) {
    await ready(p, host, "discovery", lang);
    const ids = ["title", "enabled", "email", "endpoint", "credentialAction"];
    const actual = await p.evaluate(ids => ids.map(id => {
        const node = document.querySelector("#wps-" + id + (id === "enabled" ? " input" : ""));
        return node.labels[0].textContent.trim();
    }), ids);
    const results = p.locator(".wps-search-results li button");
    for (const [index, term] of actual.entries()) {
        await p.fill("#wps-search", term);
        await results.first().waitFor();
        assert.equal(await results.count(), 1, term);
        await results.click();
        const id = ids[index];
        const target = id === "enabled" ? "#wps-enabled input" : id === "email" ? "#wps-email-dependency" : "#wps-" + id;
        await p.waitForSelector(target + ":focus");
        assert.equal(new URL(p.url()).hash, "#wps-field-" + id);
    }
    await p.fill("#wps-search", "where reports get sent back");
    await results.click();
    await p.waitForSelector("#wps-endpoint:focus");
    assert.equal(await p.evaluate(() => document.documentElement.scrollWidth > innerWidth), false);
    return actual;
}

async function recovery(p, host) {
    await ready(p, host, "discovery", "en");
    await button(p,"Report delivery").click();
    const toggle = p.locator("#wps-enabled input");
    await toggle.check();
    await button(p,"Save delivery").click(); await state(p,"saved");
    await p.fill("#wps-email", "updated@example.test");
    await toggle.uncheck();
    await p.click(".wps-review summary");
    await p.selectOption(".wps-review select", "response_loss");
    let release;
    const gate = new Promise(resolve => { release = resolve; });
    await p.route(ajax, async route => {
        const reply = await route.fetch();
        await gate;
        await route.fulfill({response:reply});
    }, {times:1});
    try {
        await button(p,"Save delivery").click(); await state(p,"saving");
        await toggle.check();
    } finally { release(); }
    await state(p,"unknown");
    await button(p,"Check saved outcome").click(); await state(p,"saved");
    assert.equal(await p.inputValue("#wps-email"), "updated@example.test");
    await p.selectOption(".wps-review select", "reject");
    await button(p,"Save delivery").click(); await state(p,"rejected");
    await p.selectOption(".wps-review select", "none");
    await button(p,"Report identity").click();
    await p.fill("#wps-title","Independent change");
    await button(p,"Save report").click(); await state(p,"saved");
    assert.match(await p.innerText(".wps-status.is-error"), /Report delivery/);
    assert.match(await p.innerText(".wps-unsaved"), /Report delivery/);
    await button(p,"Report delivery").click();
    await button(p,"Save delivery").click(); await state(p,"saved");
    assert.equal(await p.locator(".wps-status.is-error").count(), 0);
    await ready(p, host, "discovery", "en");
    await button(p,"Report delivery").click();
    assert.equal(await p.inputValue("#wps-email"), "updated@example.test");
    assert.ok(await toggle.isChecked());
}

async function verifyHost(browser, host) {
    const php = (...args) => execFileSync("docker", ["exec", "uiux-r18-audit-" + host + "-1", "php", ...args], {encoding:"utf8"});
    const setup = "/fixture/bootstrap.php";
    const env = JSON.parse(php(setup,"--reset","--persian"));
    assert.equal(env.core, host === "current" ? "7.2" : "6.8");
    assert.deepEqual(env.active_plugins, ["wps-specimen/wps-specimen.php"]);
    const {p, ctx, errors} = await login(browser,host);
    const fields = {};
    for (const lang of ["fa","en"]) {
        await p.setViewportSize({width:lang === "fa" ? 320 : 1440, height:1000});
        fields[lang] = await labels(p,host,lang);
    }
    await recovery(p, host);
    await ready(p, host, "discovery", "en");
    await button(p,"Report delivery").click();
    await button(p,"Reset delivery section").click();
    const reset = p.getByRole("dialog");
    await reset.waitFor();
    assert.equal(await reset.evaluate(el => getComputedStyle(el).direction), "ltr");
    await p.keyboard.press("Escape");
    await reset.waitFor({state:"hidden"});
    assert.deepEqual(errors, []);
    await ctx.close();
    const peer = await login(browser,host,"wps-second");
    try {
        await ready(peer.p,host,"discovery","fa");
        await button(peer.p,"ارسال گزارش").click();
        await button(peer.p,"بازنشانی بخش ارسال").click();
        const localized = peer.p.getByRole("dialog");
        await localized.waitFor();
        assert.equal(await localized.evaluate(el => getComputedStyle(el).direction), "rtl");
        await peer.p.keyboard.press("Escape");
        await localized.waitFor({state:"hidden"});
        await ready(peer.p,host,"discovery","en");
        await peer.p.fill("#wps-search", "callback");
        await peer.p.click(".wps-search-results li button");
        await peer.p.selectOption("#wps-credentialAction","replace");
        await peer.p.fill("#wps-credential","synthetic-only");
        const load = 'require "/var/www/html/wp-load.php"; ';
        const revision = () => php("-r", load + 'echo json_decode(get_option("wps_specimen_state"),true)["revision"];');
        const prior = revision();
        assert.ok(Number(prior)>0);
        php("-r", load + 'get_user_by("login","wps-second")->set_role("subscriber");');
        const denied = peer.p.waitForResponse(r => r.url().includes("action=wps_specimen") && r.status() === 403);
        await button(peer.p,"Save technical settings").click();
        assert.equal((await (await denied).json()).data.code, "denied");
        await peer.p.waitForSelector("#wps-denied:focus");
        assert.equal(await peer.p.locator("#wps-root input,#wps-root button,#wps-root nav").count(), 0);
        assert.equal(new URL(peer.p.url()).hash, "");
        if (host === "current") {
            await peer.p.keyboard.press("Control+k");
            const palette = peer.p.getByRole("dialog");
            await palette.waitFor();
            await peer.p.keyboard.type("callback");
            await peer.p.waitForFunction(() => document.querySelector('[role=dialog] input')?.value === "callback");
            await peer.p.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
            assert.equal(await palette.getByText("Report settings · Report endpoint", {exact:true}).count(), 0);
            await peer.p.keyboard.press("Escape");
        }
        assert.equal(revision(),prior);
        assert.deepEqual(peer.errors, []);
    } finally {
        php(setup,"--persian");
        await peer.ctx.close();
    }
    return {env, fields, recovery:"recipient persisted after retry", rejected:"preserved until own retry",
        revocation:"denied, removed controls, safe focus, unchanged revision"};
}

(async () => {
    assert(out && !path.resolve(out).startsWith(path.resolve(__dirname,"../..")) && process.env.WPS_R18 === "1");
    const browser = await chromium.launch({channel:"msedge"});
    const report = {browser:browser.version(), producer:hash(__filename), helper:hash(require.resolve("./r17_measure.cjs")), fixture:source(), hosts:{}};
    try {
        for (const host of ["minimum","current"]) {
            report.hosts[host] = await verifyHost(browser,host);
            console.log("PASS", host, "labels, recipient, independent failure and in-session revocation");
        }
        assert.deepEqual(report.fixture,source());
        fs.writeFileSync(path.join(out,"browser.json"),JSON.stringify(report,null,2)+"\n");
    } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
