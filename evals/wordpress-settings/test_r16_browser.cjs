/* Run only against the two disposable R16 WordPress hosts. */
const assert = require("node:assert/strict");
const {execFileSync} = require("node:child_process");
const {chromium} = require("playwright");

async function check(browser, service, port) {
    const container = "uiux-r16-wps-" + service + "-1";
    const docker = (...args) => execFileSync("docker", ["exec", container, ...args], {encoding: "utf8"}).trim();
    const meta = JSON.parse(docker("php", "/fixture/bootstrap.php", "--reset"));
    assert.equal(meta.core, service === "current" ? "7.1.3" : "6.8");
    const page = await browser.newPage();
    page.setDefaultTimeout(12000);
    const base = "http://127.0.0.1:" + port;
    await page.goto(base + "/wp-login.php");
    await page.locator("#user_login").fill("wps-admin");
    await page.locator("#user_pass").fill(docker("printenv", "WPS_ADMIN_PASSWORD"));
    await Promise.all([page.waitForURL(/wp-admin/), page.locator("#wp-submit").click()]);
    await page.goto(base + "/wp-admin/options-general.php?page=wps-specimen&variant=discovery&lang=en");
    await page.locator("#wps-root[data-state=ready]").waitFor();
    const click = name => page.getByRole("button", {name, exact: true}).click();
    const save = async name => {
        const response = page.waitForResponse(r => r.url().endsWith("?action=wps_specimen") && r.request().postDataJSON().operation === "save");
        await click(name);
        const r = await response, payload = r.request().postDataJSON(), result = await r.json();
        assert.equal(result.success, true);
        assert.equal(Object.hasOwn(payload, "uiValues"), false);
        await page.locator("#wps-root[data-state=saved]").waitFor();
        return {payload, data: result.data};
    };
    await click("Report delivery");
    const toggle = page.getByRole("checkbox", {name: "Enable email delivery", exact: true});
    await toggle.check();
    await page.locator("#wps-email").fill("");
    await toggle.uncheck();
    const saved = await save("Save delivery");
    assert.deepEqual(saved.payload.values, {enabled: false});
    assert.equal(saved.data.settings.delivery.email, "reports@example.test");
    await click("Technical connection settings");
    const control = page.locator("#wps-credentialAction");
    let last = saved.data;
    for (const action of ["replace", "keep", "remove"]) {
        await control.selectOption("replace");
        await page.locator("#wps-credential").fill(action === "replace" ? "synthetic-only" : "x".repeat(257));
        if (action !== "replace") await control.selectOption(action);
        const endpoint = "https://example.test/" + action;
        await page.locator("#wps-endpoint").fill(endpoint);
        const result = await save("Save technical settings");
        assert.equal(Object.hasOwn(result.payload.values, "credential"), action === "replace");
        assert.equal(result.data.settings.advanced.credentialConfigured, action !== "remove");
        assert.equal(result.data.settings.advanced.endpoint, endpoint);
        last = result.data;
    }
    // Older clients may still send hidden fields. Verify server-side retention independently.
    for (const [section, values] of [["delivery", {enabled: false, email: ""}],
        ["advanced", {credentialAction: "keep", credential: "x".repeat(257)}]]) {
        const reply = await page.evaluate(async body => {
            const response = await fetch(WPSConfig.ajaxUrl + "?action=wps_specimen", {method:"POST",
                headers:{"Content-Type":"application/json","X-WPS-Nonce":WPSConfig.nonce},
                body:JSON.stringify({...body, requestId:crypto.randomUUID(), operation:"save"})});
            return response.json();
        }, {section, values, revision:last.revision});
        assert.equal(reply.success, true);
        assert.deepEqual(reply.data.settings, last.settings);
        last = reply.data;
    }
    await page.close();
    console.log("PASS WordPress", meta.core, "inactive email, replace/keep/remove, legacy payload retention");
}
(async () => {
    const browser = await chromium.launch({channel:process.env.WPS_BROWSER_CHANNEL || "msedge", headless:true});
    try {
        await check(browser, "current", 8790);
        await check(browser, "minimum", 8791);
    } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
