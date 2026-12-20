/* Supplemental Persian operator traces. No section names or field IDs in the route. */
const {chromium} = require("playwright");
const {login, ready, hash, source} = require("./r17_measure.cjs");
const {execFileSync} = require("node:child_process");
const assert = require("node:assert/strict");
const fs = require("node:fs"), path = require("node:path");

const tasks = {
    simple: "وضعیت ارسال ایمیلی گزارش را تغییر بده و بررسی کن که تغییر ماندگار است.",
    discovery: "عنوان را تغییر بده ولی ذخیره نکن. نشانی وب هوك را پیدا کن و فقط نشانی را ذخیره کن. به عنوان برگرد.",
    workspace: "گزارشی با همگام‌سازی ناموفق پیدا کن، جزئیاتش را ببین و به فهرست برگرد."
};

async function trace(p, host, view) {
    await ready(p, host, view);
    const ui = p.locator("#wps-root");
    const start = Date.now(), actions = [], wrong = [];
    await p.evaluate(() => {
        window.helpOpened = [];
        document.addEventListener("toggle", event => {
            if (event.target.matches("details[open]")) window.helpOpened.push(event.target.innerText);
        }, true);
    });
    const check = (condition, name) => { if (!condition) wrong.push(name); };
    const act = async (label, action) => { await action; actions.push(label); };
    const save = async () => {
        const button = ui.getByRole("button", {name:/^ذخیره/}).and(p.locator(":enabled"));
        assert.equal(await button.count(), 1);
        await act(await button.innerText(), button.click());
        await ui.getByText(/با تأیید سرور/).first().waitFor();
    };
    let verify;
    if (view === "simple") {
        const toggle = ui.getByRole("checkbox");
        const original = await toggle.isChecked();
        await act("Space", toggle.press("Space"));
        await save();
        verify = async () => assert.equal(await toggle.isChecked(), !original);
    } else if (view === "discovery") {
        const title = ui.getByRole("textbox").first();
        const original = await title.inputValue(), draft = "گزارش تازه";
        const address = "https://example.test/qa/trial";
        await act("draft", title.fill(draft));
        const phrase = tasks[view].match(/وب\s+\S+/)[0];
        await act(phrase, ui.getByRole("searchbox").fill(phrase));
        const result = ui.getByRole("listitem").getByRole("button");
        assert.equal(await result.count(), 1);
        await act(await result.innerText(), result.click());
        const focused = ui.locator("input:focus");
        await focused.waitFor();
        check((await focused.inputValue()).startsWith("https://"), "unrelated result");
        await act("address", focused.fill(address));
        await save();
        await act("Back", p.goBack());
        await title.waitFor();
        check(await title.inputValue() === draft, "draft on return");
        verify = async () => {
            assert.equal(await title.inputValue(), original);
            await ui.getByRole("searchbox").fill(phrase);
            await result.click();
            assert.equal(await focused.inputValue(), address);
        };
    } else {
        const choice = ui.getByRole("combobox").filter({has:p.locator("option", {hasText:"ناموفق"})});
        const failed = await choice.locator("option", {hasText:"ناموفق"}).innerText();
        await act(failed, choice.selectOption({label:failed}));
        const open = ui.getByRole("listitem").first().getByRole("button");
        await act(await open.innerText(), open.press("Enter"));
        const dialog = p.getByRole("dialog");
        await dialog.waitFor();
        check((await dialog.innerText()).includes(failed), "unrelated record");
        await act("Escape", p.keyboard.press("Escape"));
        await dialog.waitFor({state:"hidden"});
        check(await open.evaluate(el => document.activeElement === el), "lost opener");
        check(await choice.locator("option:checked").innerText() === failed, "filter reset");
    }
    const result = {view, brief:tasks[view], elapsedMs:Date.now()-start, actions,
        wrong, help:await p.evaluate(() => window.helpOpened), persisted:null};
    assert.deepEqual(result.wrong, []);
    assert.deepEqual(result.help, []);
    if (verify) {
        await ready(p,host,view);
        await verify();
        result.persisted = true;
    }
    return result;
}

(async () => {
    const out = process.env.WPS_EVIDENCE_DIR;
    assert(out && !path.resolve(out).startsWith(path.resolve(__dirname, "../..")));
    const browser = await chromium.launch({channel:"msedge"});
    try {
        const report = {producer:hash(__filename), fixture:source(), browser:browser.version(), hosts:{}};
        for (const host of ["minimum","current"]) {
            const env = JSON.parse(execFileSync("docker", ["exec","uiux-r17-eval-"+host+"-1","php",
                "/fixture/bootstrap.php","--reset","--persian"], {encoding:"utf8"}));
            assert.equal(env.core,host === "minimum" ? "6.8" : "7.2");
            const {p,ctx,errors} = await login(browser,host);
            const traces = [];
            for (const view of Object.keys(tasks)) {
                traces.push(await trace(p,host,view));
                console.log(host,view,traces.at(-1).elapsedMs,traces.at(-1).actions.length);
            }
            assert.deepEqual(errors, []);
            report.hosts[host] = {env, traces};
            await ctx.close();
        }
        assert.deepEqual(report.fixture,source());
        fs.writeFileSync(path.join(out,"persian-tasks.json"), JSON.stringify(report,null,2)+"\n");
    } finally { await browser.close(); }
})().catch(error => {console.error(error);process.exitCode=1;});
