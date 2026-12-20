/* Real settings handlers with deterministic transport. Browser checks cover actual focus. */
const assert = require("node:assert/strict");
const {test} = require("node:test");
const {host, mount} = require("./test_conflict.cjs");
const nodes = n => !n || typeof n !== "object" ? [] : [n, ...n.children.flatMap(nodes)];
const text = n => typeof n === "string" ? n : (n.children || []).map(text).join(" ");
const notices = ui => nodes(ui.tree).filter(n => n.type === "Notice").map(text);
const error = (code, status, fields) => ({ok:false, status, json:async () => ({success:false, data:{code, fields}})});
const email = "Recipient email address for scheduled reports", enabled = "Enable email delivery";
const next = () => new Promise(setImmediate);

test("delayed field error respects navigation, search and ongoing typing", async () => {
    const service = host(), fetch = service.fetch;
    let release;
    const held = new Promise(resolve => { release = resolve; });
    service.fetch = async (url, opts) => {
        if (JSON.parse(opts.body).operation !== "save") return fetch(url, opts);
        await held;
        return error("validation", 422, {endpoint:"invalid"});
    };
    const ui = await mount(service, "discovery");
    await ui.click("Technical connection settings");
    await ui.change("Report endpoint", "http://example.test");
    const pending = ui.click("Save technical settings");
    await next();
    await ui.click("Report identity");
    await ui.change("Report title", "Still typing");
    await ui.change("Search settings", "callback");
    release();
    await pending;
    const visible = () => nodes(ui.tree).filter(n => n.type === "section" && !n.props.hidden).map(n => n.props.key);
    assert.deepEqual(visible(), ["general"]);
    assert.equal(ui.value("Search settings"), "callback");
    await ui.click("Review error: Report endpoint");
    assert.deepEqual(visible(), ["technical"]);
    assert.equal(ui.value("Report title"), "Still typing");
    assert.equal(ui.value("Report endpoint"), "http://example.test");
});

for (const lost of [false, true]) {
    test("reactivated recipient survives " + (lost ? "recovery" : "delayed acknowledgement"), async () => {
        const service = host(), fetch = service.fetch;
        let release, sent;
        const held = new Promise(resolve => { release = resolve; });
        service.fetch = async (url, opts) => {
            const req = JSON.parse(opts.body);
            const reply = await fetch(url, opts);
            if (req.operation === "save" && req.values.enabled === false) {
                sent = req.values;
                await held;
                if (lost) return error("outcome_unknown", 504);
            }
            return reply;
        };
        const ui = await mount(service, "discovery");
        await ui.click("Report delivery");
        await ui.change(enabled, true);
        await ui.click("Save delivery");
        await ui.change(email, "new@example.test");
        await ui.change(enabled, false);
        const pending = ui.click("Save delivery");
        await next();
        assert.deepEqual(sent, {enabled:false});
        await ui.change(enabled, true);
        release();
        await pending;
        if (lost) {
            assert.equal(ui.state, "unknown");
            assert.equal(ui.disabled("Save delivery"), true);
            await ui.click("Check saved outcome");
        }
        assert.equal(service.state.settings.delivery.email, "stored@example.test");
        assert.equal(ui.value(email), "new@example.test");
        assert.equal(ui.disabled("Save delivery"), false);
        await ui.click("Save delivery");
        assert.deepEqual(service.state.settings.delivery, {enabled:true, email:"new@example.test"});
    });
}

test("an explicit reset owns delivery only, including the omitted address", async () => {
    const service = host(), fetch = service.fetch;
    service.fetch = (url, opts) => {
        const req = JSON.parse(opts.body);
        if (req.operation !== "reset") return fetch(url, opts);
        assert.equal(req.section, "delivery");
        assert.deepEqual(req.values, {});
        const data = service.state;
        data.revision++;
        data.settings.delivery = {enabled:false, email:""};
        return {ok:true, status:200, json:async () => ({success:true, data})};
    };
    const ui = await mount(service, "discovery");
    await ui.change("Report title", "Keep this title");
    await ui.change(enabled, true);
    await ui.change(email, "local@example.test");
    await ui.click("Reset delivery section");
    const dialog = nodes(ui.tree).find(n => n.type === "Modal");
    await nodes(dialog).find(n => n.children.includes("Reset delivery section")).props.onClick();
    await ui.flush();
    assert.equal(ui.value(email), "");
    assert.equal(ui.disabled("Save delivery"), true);
    assert.equal(ui.value("Report title"), "Keep this title");
    assert.equal(ui.disabled("Save report"), false);
});

test("a successful save cannot clear a different section's transport rejection", async () => {
    const service = host(), fetch = service.fetch;
    let reject = true;
    service.fetch = (url, opts) => reject && JSON.parse(opts.body).section === "delivery"
        ? error("rejected", 503) : fetch(url, opts);
    const ui = await mount(service, "discovery");
    await ui.click("Report delivery");
    await ui.change(enabled, true);
    await ui.click("Save delivery");
    assert.ok(notices(ui).some(s => /Report delivery.*rejected/.test(s)));
    await ui.click("Report identity");
    await ui.change("Report title", "Updated title");
    await ui.click("Save report");
    assert.ok(notices(ui).some(s => /Report identity.*confirmed/.test(s)));
    assert.ok(notices(ui).some(s => /Report delivery.*rejected/.test(s)));
    assert.equal(ui.disabled("Save delivery"), false);
    assert.ok(nodes(ui.tree).some(n => n.props.className === "wps-unsaved" && text(n).includes("Report delivery")));
    reject = false;
    await ui.click("Report delivery");
    await ui.click("Save delivery");
    assert.equal(notices(ui).some(s => /rejected/.test(s)), false);
    assert.equal(service.state.settings.delivery.enabled, true);
});

for (const stage of ["initial", "save", "recovery"]) {
    test("capability revoked during " + stage + " removes drafts and blocks later writes", async () => {
        const service = host(), fetch = service.fetch;
        let deny = stage === "initial", attempts = 0;
        service.fetch = (url, opts) => {
            const req = JSON.parse(opts.body);
            if (req.operation === "save") attempts++;
            if (deny) return error("denied", 403);
            if (stage === "recovery" && req.operation === "save") return error("outcome_unknown", 504);
            return fetch(url, opts);
        };
        const ui = await mount(service, "discovery");
        if (stage !== "initial") {
            await ui.click("Technical connection settings");
            await ui.change("Credential action", "replace");
            await ui.change("Replacement credential", "synthetic-only");
            await ui.change("Search settings", "callback");
            const save = nodes(ui.tree).find(n => n.children.includes("Save technical settings")).props.onClick;
            deny = stage === "save";
            await ui.click("Save technical settings");
            if (stage === "recovery") {
                assert.equal(ui.state, "unknown");
                deny = true;
                await ui.click("Check saved outcome");
            }
            await save(); // Even a retained pre-denial handler cannot write.
            assert.equal(attempts, 1);
        }
        assert.equal(ui.state, "denied");
        assert.equal(ui.tree.props.role, "alert");
        assert.match(text(ui.tree), /revoked/);
        assert.doesNotMatch(JSON.stringify(ui.tree), /synthetic-only|callback|SearchControl|Button|Replacement credential/);
        assert.deepEqual(service.writes, []);
    });
}
