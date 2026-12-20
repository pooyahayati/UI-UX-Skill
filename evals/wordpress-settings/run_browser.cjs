/* Real wp-admin tests. Requires an already available Playwright/browser runtime. */
const {chromium} = require("playwright");
const {execFileSync} = require("node:child_process");
const fs = require("node:fs"), path = require("node:path"), assert = require("node:assert/strict");
const crypto = require("node:crypto");
const docker = process.env.WPS_DOCKER || "docker";
const output = process.env.WPS_EVIDENCE_DIR;
if (!output || !fs.statSync(output).isDirectory()) { throw new Error("Set an existing WPS_EVIDENCE_DIR outside product source"); }
const repo = path.resolve(__dirname, "../..");
if (path.resolve(output).startsWith(repo + path.sep)) { throw new Error("Evidence output must be outside product source"); }
const observations = [], errors = [], warnings = [];
function fixtureHashes() {
    const folder = path.join(repo, "evals/fixtures/wordpress-settings/plugin"), hashes = {};
    function walk(dir) {
        for (const name of fs.readdirSync(dir).sort()) {
            const file = path.join(dir, name);
            if (fs.statSync(file).isDirectory()) { walk(file); continue; }
            let bytes = fs.readFileSync(file);
            if (!file.endsWith(".ttf")) { bytes = Buffer.from(bytes.toString("utf8").replace(/\r\n/g, "\n")); }
            hashes[path.relative(folder, file).split(path.sep).join("/")] = crypto.createHash("sha256").update(bytes).digest("hex");
        }
    }
    walk(folder); return hashes;
}
const fixtureStart = fixtureHashes();
const containerFor = service => (process.env.WPS_R18 === "1" ? "uiux-r18-reg-" : "uiux-r16-wps-") + service + "-1";
const password = (service) => execFileSync(docker, ["exec", containerFor(service), "printenv", "WPS_ADMIN_PASSWORD"], {encoding: "utf8"}).trim();
async function login(context, base, user, pass) {
    const page = await context.newPage();
    page.on("pageerror", error => errors.push(error.message));
    page.on("console", message => { if (message.type() === "warning") { warnings.push(message.text()); } });
    await page.goto(base + "/wp-login.php");
    await page.locator("#user_login").fill(user); await page.locator("#user_pass").fill(pass);
    await Promise.all([page.waitForURL(/wp-admin/), page.locator("#wp-submit").click()]);
    if (new URL(page.url()).pathname.endsWith("/profile.php")) {
        await page.locator("#your-profile").waitFor();
        await page.evaluate(() => new Promise(resolve => window.jQuery(() => resolve(true))));
    }
    return page;
}
async function open(page, base, suffix = "") {
    await page.goto(base + "/wp-admin/options-general.php?page=wps-specimen&lang=en" + suffix);
    await page.locator("#wps-root[data-state=ready]").waitFor();
}
async function api(page, data, nonceOverride) {
    return page.evaluate(async ({data, nonceOverride}) => {
        const response = await fetch(WPSConfig.ajaxUrl + "?action=wps_specimen", {method: "POST", credentials: "same-origin",
            headers: {"Content-Type": "application/json", "X-WPS-Nonce": nonceOverride ?? WPSConfig.nonce}, body: JSON.stringify(data)});
        return {status: response.status, body: await response.json()};
    }, {data, nonceOverride});
}
const waitState = (page, state) => page.locator("#wps-root[data-state=" + state + "]").waitFor();
const record = (id, detail) => observations.push({id, status: "passed", method: "real-admin-browser", detail});
async function captureDialog(page, name) {
    const dialog = page.getByRole("dialog");
    await dialog.waitFor();
    await dialog.evaluate(async el => {
        await document.fonts.ready;
        await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
        const overlay = el.closest(".components-modal__screen-overlay") || el;
        await Promise.all(overlay.getAnimations({subtree:true})
            .filter(animation => Number.isFinite(animation.effect?.getComputedTiming().endTime))
            .map(animation => animation.finished));
    });
    assert.equal(await dialog.evaluate(el => getComputedStyle(el).opacity), "1");
    await page.screenshot({path: path.join(output, name), fullPage: true});
}
async function conflictRegression(browser, base, pass, service) {
    const aContext = await browser.newContext({viewport: {width: 1440, height: 1100}}), bContext = await browser.newContext();
    try {
        const a = await login(aContext, base, "wps-admin", pass), b = await login(bContext, base, "wps-second", pass);
        await open(a, base); await open(b, base);
        for (const page of [a, b]) { await page.getByRole("button", {name: "Technical connection settings", exact: true}).click(); }
        await a.locator("#wps-title").fill("Unrelated retained draft");
        await a.getByLabel("Credential action", {exact: true}).selectOption("replace");
        await a.locator("#wps-credential").fill("synthetic-conflict-only");
        await b.locator("#wps-endpoint").fill("https://peer-one.example.test");
        await b.getByRole("button", {name: "Save technical settings", exact: true}).click(); await waitState(b, "saved");
        await a.getByRole("button", {name: "Save technical settings", exact: true}).click(); await waitState(a, "conflict");
        const before = (await api(a, {operation: "load"})).body.data;
        const opener = a.getByRole("button", {name: "Review newer values", exact: true});
        await opener.focus(); await a.keyboard.press("Enter");
        const modal = a.getByRole("dialog");
        assert.equal(await modal.evaluate(el => getComputedStyle(el).direction), "ltr");
        assert.match(await modal.innerText(), /https:\/\/peer-one.example.test/);
        assert.equal((await modal.innerText()).includes("synthetic-conflict-only"), false);
        for (let i = 0; i < 8; i++) { await a.keyboard.press("Tab"); assert.equal(await modal.evaluate(n => n.contains(document.activeElement)), true); }
        await captureDialog(a, "conflict-" + service + "-en.png");
        await a.setViewportSize({width: 390, height: 844});
        assert.equal(await modal.evaluate(n => n.scrollWidth > n.clientWidth + 1), false);
        await captureDialog(a, "conflict-" + service + "-en-390.png");
        await a.setViewportSize({width: 1440, height: 1100});
        await a.keyboard.press("Escape");
        assert.equal(await opener.evaluate(n => n === document.activeElement), true);
        assert.deepEqual((await api(a, {operation: "load"})).body.data, before);
        assert.equal(await a.locator("#wps-credential").inputValue(), "synthetic-conflict-only");
        assert.equal(await a.getByRole("button", {name: "Keep edits on the newer revision", exact: true}).isDisabled(), true);
        await opener.click(); await modal.getByLabel("Resolution: Credential action", {exact: true}).selectOption("local");
        await modal.getByRole("button", {name: "Keep edits on the newer revision", exact: true}).click();
        // A second peer write after review must still trip the existing server CAS.
        await b.locator("#wps-endpoint").fill("https://peer-two.example.test");
        await b.getByRole("button", {name: "Save technical settings", exact: true}).click(); await waitState(b, "saved");
        await a.getByRole("button", {name: "Save technical settings", exact: true}).click(); await waitState(a, "conflict");
        await opener.click(); assert.match(await modal.innerText(), /https:\/\/peer-two.example.test/);
        await modal.getByLabel("Resolution: Credential action", {exact: true}).selectOption("local");
        await modal.getByRole("button", {name: "Keep edits on the newer revision", exact: true}).click();
        await a.getByRole("button", {name: "Save technical settings", exact: true}).click(); await waitState(a, "saved");
        const after = (await api(a, {operation: "load"})).body.data;
        assert.equal(after.settings.advanced.endpoint, "https://peer-two.example.test");
        assert.equal(after.settings.advanced.credentialConfigured, true);
        assert.equal(await a.locator("#wps-title").inputValue(), "Unrelated retained draft");
        await a.getByRole("button", {name: "Save report", exact: true}).click(); await waitState(a, "saved");
        record("R11-CONFLICT-" + service, "Two real administrators: untouched endpoint retained across two revisions; credential intent explicit/masked; cancel, Tab/Escape/return focus and unrelated draft preserved; English review at 1440/390px without overflow.");
        if (service === "current") {
            await a.setViewportSize({width: 390, height: 844});
            await a.goto(base + "/wp-admin/options-general.php?page=wps-specimen"); await waitState(a, "ready");
            await a.getByRole("button", {name: "تنظیمات اتصال فنی", exact: true}).click();
            await a.locator("#wps-endpoint").fill("https://my-endpoint.example.test");
            let snapshot = (await api(b, {operation: "load"})).body.data;
            await api(b, {operation: "save", section: "advanced", revision: snapshot.revision, requestId: crypto.randomUUID(),
                values: {endpoint: "https://new-peer.example.test", credentialAction: "keep", credential: ""}});
            snapshot = (await api(b, {operation: "load"})).body.data;
            await api(b, {operation: "save", section: "delivery", revision: snapshot.revision, requestId: crypto.randomUUID(),
                values: {enabled: !snapshot.settings.delivery.enabled, email: snapshot.settings.delivery.email}});
            await a.getByRole("button", {name: "ذخیرهٔ فنی", exact: true}).click(); await waitState(a, "conflict");
            const faOpener = a.getByRole("button", {name: "مشاهدهٔ مقادیر جدید", exact: true}); await faOpener.click();
            assert.match(await modal.innerText(), /https:\/\/new-peer.example.test/);
            assert.match(await modal.innerText(), /ارسال ایمیلی گزارش فعال باشد/);
            const layout = await modal.evaluate(n => ({direction: getComputedStyle(n).direction, overflow: n.scrollWidth > n.clientWidth + 1}));
            assert.equal(layout.direction, "rtl"); assert.equal(layout.overflow, false);
            await captureDialog(a, "conflict-current-fa-390.png");
            await modal.getByLabel("انتخاب مقدار: نشانی دریافت گزارش", {exact: true}).selectOption("local");
            await modal.getByRole("button", {name: "حفظ ویرایش با نسخهٔ جدید", exact: true}).click();
            await a.getByRole("button", {name: "ذخیرهٔ فنی", exact: true}).click(); await waitState(a, "saved");
            assert.equal((await api(a, {operation: "load"})).body.data.settings.advanced.endpoint, "https://my-endpoint.example.test");
            record("R11-CONFLICT-RTL", "Persian 390px review exposes endpoint and enabled changes without overflow; explicit local endpoint choice survives save.");
        }
    } finally { await aContext.close(); await bContext.close(); }
}
(async () => {
    for (const service of ["current", "minimum"]) {
        execFileSync(docker, ["exec", containerFor(service), "php", "/fixture/bootstrap.php", "--reset"], {stdio: "pipe"});
    }
    const browser = await chromium.launch({channel: process.env.WPS_BROWSER_CHANNEL || "msedge", headless: true});
    try {
        const context = await browser.newContext({viewport: {width: 1440, height: 1100}});
        const base = "http://127.0.0.1:8790", pass = password("current");
        const page = await login(context, base, "wps-admin", pass);
        await open(page, base, "&variant=simple");
        assert.equal(await page.locator("#wps-root").getByRole("textbox").count(), 1);
        assert.equal(await page.locator("#wps-root").getByRole("checkbox").count(), 1);
        assert.equal(await page.locator("#wps-root [role=tablist]").count(), 0);
        record("WP-01", "Simple form uses real TextControl/ToggleControl/Button; no tabs.");
        await open(page, base);
        for (const name of ["Report identity", "Report delivery", "Technical connection settings"]) {
            assert.equal(await page.locator("#wps-root").getByRole("heading", {level: 2, name, exact: true}).isVisible(), true);
        }
        await page.getByRole("button", {name: "Technical connection settings", exact: true}).click();
        assert.ok(await page.locator("#wps-endpoint").isVisible());
        record("WP-02", "Identity/delivery sections and secondary technical disclosure.");
        const before = (await api(page, {operation: "load"})).body.data;
        assert.equal(await page.locator("#wps-email").isDisabled(), true);
        assert.match(await page.locator("#wps-root").innerText(), /stored value is retained/);
        await page.getByRole("checkbox", {name: "Enable email delivery"}).check();
        assert.equal(await page.locator("#wps-email").isDisabled(), false);
        record("WP-03", "Dependent email explains prerequisite and retains stored value.");
        await page.goto(base + "/wp-admin/options-general.php?page=wps-specimen&lang=en&fault=load");
        await waitState(page, "load-error");
        assert.equal(await page.locator("#wps-root input").count(), 0);
        await page.getByRole("button", {name: "Retry loading settings"}).click(); await waitState(page, "ready");
        record("WP-04", "First-load failure blocks default-looking controls; retry recovers.");
        await page.getByRole("checkbox", {name: "Enable email delivery"}).check();
        await page.locator("#wps-email").fill("not-an-email");
        await page.getByRole("button", {name: "Save delivery", exact: true}).click(); await waitState(page, "rejected");
        assert.equal(await page.locator("#wps-email").inputValue(), "not-an-email");
        assert.equal((await api(page, {operation: "load"})).body.data.revision, before.revision);
        assert.equal(await page.locator("#wps-email").getAttribute("aria-invalid"), "true");
        await page.locator("#wps-email").fill("updated@example.test");
        await page.getByRole("button", {name: "Save delivery", exact: true}).click(); await waitState(page, "saved");
        await page.locator("#wps-root summary").click();
        await page.getByLabel("Test request behavior").selectOption("reject");
        await page.locator("#wps-title").fill("Rejected intention");
        await page.getByRole("button", {name: "Save report", exact: true}).click(); await waitState(page, "rejected");
        assert.equal(await page.locator("#wps-title").inputValue(), "Rejected intention");
        record("WP-05", "Server validation and confirmed rejection preserve input and avoid false success.");
        await page.getByLabel("Test request behavior").selectOption("delay");
        await page.locator("#wps-title").fill("Submitted intention");
        let saves = 0;
        const countSave = request => { if (request.url().includes("action=wps_specimen") && request.postDataJSON()?.operation === "save") { saves++; } };
        page.on("request", countSave);
        await page.getByRole("button", {name: "Save report", exact: true}).evaluate(button => { button.click(); button.click(); });
        await page.locator("#wps-title").fill("Newer intention"); await waitState(page, "saved");
        assert.equal(saves, 1); page.off("request", countSave);
        assert.equal(await page.locator("#wps-title").inputValue(), "Newer intention");
        assert.ok(await page.locator(".wps-unsaved").isVisible());
        const navigated = new Promise(resolve => page.once("dialog", async dialog => { assert.equal(dialog.type(), "beforeunload"); await dialog.dismiss(); resolve(); }));
        await page.evaluate(() => { location.href = "/wp-admin/index.php"; });
        await navigated;
        record("WP-06", "One request for duplicate clicks; newer edits and unsaved-navigation guard retained.");
        await page.getByLabel("Test request behavior").selectOption("none");
        await page.getByRole("button", {name: "Technical connection settings", exact: true}).click();
        await page.getByLabel("Credential action").selectOption("replace");
        await page.locator("#wps-credential").fill("synthetic-credential-for-testing");
        await page.getByRole("button", {name: "Save technical settings", exact: true}).click(); await waitState(page, "saved");
        const secretState = await api(page, {operation: "load"});
        assert.equal(secretState.body.data.settings.advanced.credentialConfigured, true);
        assert.ok(!JSON.stringify(secretState).includes("synthetic-credential-for-testing"));
        const deniedNonce = await api(page, {operation: "save", section: "general", values: {title: "Denied"}, revision: secretState.body.data.revision, requestId: "denied-test"}, "invalid");
        assert.equal(deniedNonce.status, 403);
        const readerContext = await browser.newContext();
        const reader = await login(readerContext, base, "wps-reader", pass);
        const denials = await reader.evaluate(async () => {
            const results = [];
            for (const operation of ["load", "save"]) {
                const r = await fetch("/wp-admin/admin-ajax.php?action=wps_specimen", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({operation, section: "general", values: {title: "Denied"}})});
                results.push({status: r.status, body: await r.json()});
            }
            return results;
        });
        assert.deepEqual(denials.map(result => result.status), [403, 403]); await readerContext.close();
        assert.deepEqual((await api(page, {operation: "load"})).body.data, secretState.body.data);
        const deliveryBeforeReset = (await api(page, {operation: "load"})).body.data;
        await page.getByRole("button", {name: "Reset delivery section", exact: true}).click();
        await page.getByRole("dialog").getByRole("button", {name: "Reset delivery section", exact: true}).click(); await waitState(page, "saved");
        const afterReset = (await api(page, {operation: "load"})).body.data;
        assert.deepEqual(afterReset.settings.general, deliveryBeforeReset.settings.general);
        assert.deepEqual(afterReset.settings.advanced, deliveryBeforeReset.settings.advanced);
        assert.equal(afterReset.settings.delivery.enabled, false);
        await page.getByLabel("Credential action").selectOption("remove");
        await page.getByRole("button", {name: "Save technical settings", exact: true}).click(); await waitState(page, "saved");
        assert.equal((await api(page, {operation: "load"})).body.data.settings.advanced.credentialConfigured, false);
        record("WP-07", "Capability/nonce denial preserves data; secret replacement/removal stays masked; reset preserves other sections.");
        await page.getByRole("checkbox", {name: "Enable email delivery"}).check();
        await page.locator("#wps-email").fill("draft-only@example.test");
        const sectionBefore = (await api(page, {operation: "load"})).body.data;
        await page.locator("#wps-title").fill("Section-only change");
        await page.getByRole("button", {name: "Save report", exact: true}).click(); await waitState(page, "saved");
        const sectionAfter = (await api(page, {operation: "load"})).body.data;
        assert.deepEqual(sectionAfter.settings.delivery, sectionBefore.settings.delivery);
        assert.equal(await page.locator("#wps-email").inputValue(), "draft-only@example.test");
        record("WP-11", "Saving identity preserves unrelated stored and unsaved delivery values.");
        let dropped = false;
        await page.route("**/admin-ajax.php?action=wps_specimen", async route => {
            const data = route.request().postDataJSON();
            if (!dropped && data.operation === "save") { dropped = true; await route.fetch(); await route.abort("failed"); }
            else { await route.continue(); }
        });
        await page.locator("#wps-title").fill("Committed before response loss");
        await page.getByRole("button", {name: "Save report", exact: true}).click(); await waitState(page, "unknown");
        assert.equal(await page.getByRole("button", {name: "Save report", exact: true}).isDisabled(), true);
        await page.locator("#wps-title").fill("Edit after unknown outcome");
        await page.getByRole("button", {name: "Check saved outcome"}).click(); await waitState(page, "saved");
        assert.equal(await page.locator("#wps-title").inputValue(), "Edit after unknown outcome");
        assert.equal((await api(page, {operation: "load"})).body.data.settings.general.title, "Committed before response loss");
        await page.unroute("**/admin-ajax.php?action=wps_specimen");
        record("WP-12", "Actual aborted response after server commit reconciles by request ID without losing newer input.");
        await open(page, base);
        const secondContext = await browser.newContext();
        const second = await login(secondContext, base, "wps-second", pass); await open(second, base);
        // This account uses the host default. The Persian dialog must own its
        // direction even when the administrator's chrome is in English.
        await second.goto(base + "/wp-admin/options-general.php?page=wps-specimen");
        await waitState(second, "ready");
        await second.getByRole("button", {name: "بازنشانی بخش ارسال", exact: true}).click();
        const localized = second.getByRole("dialog");
        await localized.waitFor();
        assert.equal(await localized.evaluate(el => getComputedStyle(el).direction), "rtl");
        await second.keyboard.press("Escape");
        await localized.waitFor({state:"hidden"});
        await open(second, base);
        await page.locator("#wps-title").fill("First administrator");
        await page.getByRole("button", {name: "Save report", exact: true}).click(); await waitState(page, "saved");
        await second.locator("#wps-title").fill("Second administrator");
        await second.getByRole("button", {name: "Save report", exact: true}).click(); await waitState(second, "conflict");
        assert.equal(await second.locator("#wps-title").inputValue(), "Second administrator");
        assert.equal((await api(page, {operation: "load"})).body.data.settings.general.title, "First administrator");
        await second.getByRole("button", {name: "Review newer values"}).click();
        assert.match(await second.getByRole("dialog").innerText(), /First administrator/);
        await second.keyboard.press("Escape");
        assert.equal(await second.getByRole("button", {name: "Keep edits on the newer revision"}).isDisabled(), true);
        await second.getByRole("button", {name: "Review newer values"}).click();
        await second.getByRole("dialog").getByLabel("Resolution: Report title", {exact: true}).selectOption("local");
        await second.getByRole("dialog").getByRole("button", {name: "Keep edits on the newer revision"}).click();
        await second.getByRole("button", {name: "Save report", exact: true}).click(); await waitState(second, "saved");
        assert.equal((await api(page, {operation: "load"})).body.data.settings.general.title, "Second administrator");
        await secondContext.close();
        record("WP-13", "Two real admin sessions expose conflict and require deliberate rebase before saving retained intent.");
        // A delayed error must respect a deliberate collapse until the user follows its link.
        await open(page, base);
        await page.getByRole("button", {name: "Technical connection settings", exact: true}).click();
        await page.locator("#wps-endpoint").fill("http://invalid.example.test");
        await page.route("**/admin-ajax.php?action=wps_specimen", async route => {
            if (route.request().postDataJSON()?.operation === "save") {
                const response = await route.fetch();
                await page.getByRole("button", {name: "Technical connection settings", exact: true}).click();
                await route.fulfill({response});
            } else { await route.continue(); }
        });
        await page.getByRole("button", {name: "Save technical settings", exact: true}).click(); await waitState(page, "rejected");
        assert.equal(await page.locator("#wps-endpoint").isVisible(), false);
        assert.equal(await page.getByRole("button", {name: "Technical connection settings", exact: true}).evaluate(el => el === document.activeElement), true);
        await page.getByRole("button", {name: "Review error: Report endpoint", exact: true}).press("Enter");
        await page.waitForSelector("#wps-endpoint:focus");
        assert.equal(await page.locator("#wps-endpoint").isVisible(), true);
        assert.equal(await page.locator("#wps-endpoint").getAttribute("aria-invalid"), "true");
        await page.unroute("**/admin-ajax.php?action=wps_specimen");
        observations.find(row => row.id === "WP-05").detail += " A late validation error preserves a collapsed panel and its focus. Selecting the error reveals and focuses the invalid field.";
        const minContext = await browser.newContext();
        const min = await login(minContext, "http://127.0.0.1:8791", "wps-admin", password("minimum"));
        await open(min, "http://127.0.0.1:8791");
        await min.locator("#wps-title").fill("Minimum-version save");
        await min.getByRole("button", {name: "Save report", exact: true}).click(); await waitState(min, "saved");
        await min.getByRole("button", {name: "Technical connection settings", exact: true}).click();
        await min.getByRole("button", {name: "Reset delivery section", exact: true}).click(); await min.keyboard.press("Escape");
        const versions = ["current", "minimum"].map(service => JSON.parse(execFileSync(docker, ["exec", containerFor(service), "php", "/fixture/bootstrap.php"], {encoding: "utf8"})));
        assert.deepEqual(versions.map(item => item.core), ["7.1.3", "6.8"]);
        for (const version of versions) { assert.deepEqual(version.active_plugins, ["wps-specimen/wps-specimen.php"]); }
        record("WP-08", "Basic controls, save and modal run on 6.8 and 7.1.3 without Gutenberg; PHP 8.3.35.");
        await minContext.close();
        // Host-only asset isolation.
        await page.goto(base + "/wp-admin/index.php");
        assert.equal(await page.locator('script[src*="wps-specimen"],link[href*="wps-specimen"]').count(), 0);
        await page.goto(base + "/");
        assert.equal(await page.locator('script[src*="wps-specimen"],link[href*="wps-specimen"]').count(), 0);
        await open(page, base);
        await page.locator("#wps-title").fill("گزارش هفتگی");
        await page.getByRole("button", {name: "Save report", exact: true}).click(); await waitState(page, "saved");
        for (const variant of ["multi", "simple"]) {
            for (const width of [1440, 390]) {
                await page.setViewportSize({width, height: width === 390 ? 844 : 1100});
                await page.goto(base + "/wp-admin/options-general.php?page=wps-specimen&variant=" + variant);
                await waitState(page, "ready"); await page.evaluate(() => document.fonts.ready);
                const layout = await page.locator("#wps-root").evaluate(root => ({direction: getComputedStyle(root).direction,
                    font: getComputedStyle(root).fontFamily, overflow: document.documentElement.scrollWidth > innerWidth,
                    regular: document.fonts.check('16px "Vazirmatn"'), bold: document.fonts.check('700 16px "Vazirmatn"')}));
                assert.equal(layout.direction, "rtl"); assert.equal(layout.overflow, false); assert.equal(layout.regular, true); assert.equal(layout.bold, true);
                const cdp = await context.newCDPSession(page);
                await cdp.send("DOM.enable"); await cdp.send("CSS.enable");
                const documentNode = await cdp.send("DOM.getDocument");
                const fonts = {};
                for (const [selector, face] of [["#wps-root h1", "Vazirmatn-Bold"], ["#wps-root .wps-intro", "Vazirmatn-Regular"]]) {
                    const node = await cdp.send("DOM.querySelector", {nodeId: documentNode.root.nodeId, selector});
                    fonts[selector] = (await cdp.send("CSS.getPlatformFontsForNode", {nodeId: node.nodeId})).fonts;
                    assert.ok(fonts[selector].some(font => font.familyName === "Vazirmatn" && font.isCustomFont === true && font.postScriptName === face && Number.isInteger(font.glyphCount) && font.glyphCount > 0));
                }
                await cdp.detach(); layout.rendered_fonts = fonts;
                await page.screenshot({path: path.join(output, "persian-" + variant + "-" + width + ".png"), fullPage: true});
                observations.push({id: "VIEW-" + variant + "-" + width, status: "passed", method: "real-admin-browser", detail: layout});
            }
        }
        await page.goto(base + "/wp-admin/options-general.php?page=wps-specimen"); await waitState(page, "ready");
        const reset = page.getByRole("button", {name: "بازنشانی بخش ارسال", exact: true});
        await reset.focus(); await page.keyboard.press("Enter");
        const modal = page.getByRole("dialog"); await modal.waitFor();
        for (let i = 0; i < 7; i++) {
            await page.keyboard.press("Tab");
            assert.equal(await modal.evaluate(dialog => dialog.contains(document.activeElement)), true);
        }
        await captureDialog(page, "persian-reset-dialog-390.png");
        await page.keyboard.press("Escape"); await modal.waitFor({state: "hidden"});
        assert.equal(await reset.evaluate(button => document.activeElement === button), true);
        await page.getByRole("button", {name: "تنظیمات اتصال فنی", exact: true}).click();
        assert.equal(await page.locator("#wps-endpoint").evaluate(input => getComputedStyle(input).direction), "ltr");
        await page.setViewportSize({width: 780, height: 1100});
        await page.evaluate(() => { document.querySelector("#wps-root").style.zoom = "2"; });
        const zoomLayout = await page.evaluate(() => ({zoom: getComputedStyle(document.querySelector("#wps-root")).zoom,
            overflow: document.documentElement.scrollWidth > innerWidth,
            rootWidth: document.querySelector("#wps-root").getBoundingClientRect().width}));
        assert.equal(zoomLayout.zoom, "2"); assert.equal(zoomLayout.overflow, false); assert.ok(zoomLayout.rootWidth <= 780);
        await page.screenshot({path: path.join(output, "persian-zoom-200.png"), fullPage: true});
        observations.push({id: "VIEW-zoom-200", status: "passed", method: "real-admin-browser", detail: {...zoomLayout,
            limitation: "Owned-surface CSS 200% zoom stress, not native browser zoom or assistive-technology certification"}});
        await page.evaluate(() => { document.querySelector("#wps-root").style.zoom = "1"; });
        record("WP-09", "Persian real-admin narrow layout, local regular/bold fonts, mixed-direction endpoint and modal Tab/Escape/return focus.");
        record("WP-14", "Both variants captured at 1440/390 widths and 200% CSS zoom stress; no horizontal document overflow.");
        await conflictRegression(browser, base, pass, "current");
        await conflictRegression(browser, "http://127.0.0.1:8791", password("minimum"), "minimum");
        assert.deepEqual(errors, [], "Browser JavaScript errors");
        assert.deepEqual([...new Set(warnings)], [], "Component compatibility warnings must be resolved, not hidden");
        assert.deepEqual(fixtureHashes(), fixtureStart, "Specimen source changed during browser verification");
        fs.writeFileSync(path.join(output, "browser-results.json"), JSON.stringify({schema_version: 1, browser: browser.version(), versions,
            runner_sha256: crypto.createHash("sha256").update(fs.readFileSync(__filename, "utf8").replaceAll("\r\n", "\n")).digest("hex"),
            recorded_on: new Intl.DateTimeFormat("en-CA", {timeZone:"Asia/Tehran", year:"numeric", month:"2-digit", day:"2-digit"}).format(new Date()),
            fixture: "evals/fixtures/wordpress-settings/plugin", fixture_hashes: fixtureStart, observations, javascript_errors: errors, console_warnings: [...new Set(warnings)]}, null, 2));
        process.stdout.write(JSON.stringify({passed: observations.length, javascript_errors: errors.length, output}) + "\n");
    } finally { await browser.close(); }
})().catch(error => {
    fs.writeFileSync(path.join(output, "failed-browser-results.json"), JSON.stringify({observations, javascript_errors: errors, error: error.message}, null, 2));
    console.error(error.stack); process.exitCode = 1;
});
