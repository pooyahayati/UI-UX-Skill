/* Synthetic operational examples. No external requests, persistence or job engine. */
(function () {
    "use strict";
    const {createElement: h, useState, useEffect} = wp.element;
    const {TextControl, SelectControl, Button, Notice, Modal, Spinner} = wp.components;
    const words = {
        syncFailed: ["همگام‌سازی ناموفق", "Sync failed"], third: ["گزارش موجودی انبار", "Stock report"],
        fourth: ["گزارش بازگشت کالا", "Returns report"], fifth: ["گزارش درآمد", "Revenue report"],
        pick: ["انتخاب", "Select"], selectedCount: ["انتخاب‌شده در همهٔ صفحه‌های این فیلتر", "Selected across this filter"],
        previous: ["صفحهٔ قبل", "Previous page"], next: ["صفحهٔ بعد", "Next page"],
        order: ["ترتیب شناسه", "ID order"], asc: ["صعودی", "Ascending"], desc: ["نزولی", "Descending"],
        normal: ["عادی", "Normal"], empty: ["هنوز گزارشی ثبت نشده است.", "No reports exist yet."],
        stale: ["این فهرست به‌روز نیست. آخرین نسخهٔ دریافتی را می‌بینید.", "Stale list. Showing the last available snapshot."],
        error: ["دریافت گزارش‌ها انجام نشد. دوباره تلاش کنید.", "Could not load reports. Try again."],
        refresh: ["بازخوانی نمایشی", "Refresh demonstration"], review: ["کنترل‌های آزمون", "Test review controls"],
        condition: ["وضعیت آزمایشی فهرست", "Simulated list state"],
        auth: ["مجوز سرویس بررسی نشده است.", "Service authorization is unverified."],
        checked: ["آخرین بررسی موفق ثبت نشده است.", "No successful check has been recorded."],
        heading: ["مدیریت گزارش‌ها", "Report workspace"], intro: ["گزارش‌ها را مرور کنید و وضعیت اتصال و پردازش را ببینید.", "Review reports and inspect connection and processing status."],
        demo: ["نمونهٔ تعاملی با داده‌های ساختگی؛ تغییر وضعیت‌ها نمایشی است و کاری به سرور ارسال نمی‌شود.", "Interactive demonstration with synthetic data; state changes are simulated and no work is sent to a server."],
        sections: ["بخش‌های مدیریت گزارش", "Workspace sections"], reports: ["گزارش‌ها", "Reports"], connection: ["اتصال سرویس", "Connection"], jobs: ["پردازش گزارش", "Background work"],
        filter: ["جست‌وجوی گزارش", "Find a report"], status: ["وضعیت گزارش", "Report status"], all: ["همهٔ گزارش‌ها", "All reports"], ready: ["آمادهٔ بررسی", "Ready for review"], draft: ["پیش‌نویس", "Draft"],
        first: ["گزارش هفتگی فروش", "Weekly sales report"], second: ["گزارش تحویل سفارش‌ها", "Order delivery report"],
        view: ["مشاهدهٔ گزارش", "View report"], details: ["جزئیات گزارش", "Report details"], close: ["بستن", "Close"],
        noMatch: ["گزارشی با این فیلتر پیدا نشد. جست‌وجو یا وضعیت را تغییر دهید.", "No reports match. Change the search or status filter."],
        clear: ["پاک کردن فیلترها", "Clear filters"], scope: ["فقط گزارش‌های همین سایت آزمایشی نمایش داده می‌شوند.", "Only records from this synthetic site are shown."],
        detail: ["این گزارش ساختگی برای بررسی مسیر فهرست تا جزئیات است؛ دادهٔ واقعی مشتری ندارد.", "This synthetic report demonstrates list-to-detail navigation; it contains no real customer data."],
        configured: ["وضعیت نمایشی: اطلاعات اتصال تنظیم شده است.", "Demonstration: connection configuration is present."],
        health: ["سلامت اتصال بررسی نشده است. وجود کلید به معنی اتصال موفق نیست.", "Connection health has not been checked. A stored credential does not confirm a healthy connection."],
        configure: ["رفتن به تنظیمات اتصال", "Open connection settings"],
        queued: ["در صف نمایشی؛ پردازش هنوز شروع نشده است.", "Demonstration queued; processing has not started."],
        running: ["پردازش نمایشی در جریان است؛ هنوز تکمیل نشده است.", "Demonstration processing; not yet complete."],
        failed: ["پردازش نمایشی ناموفق بود؛ داده‌های گزارش حفظ شده‌اند.", "Demonstration processing failed; report data is retained."],
        completed: ["پردازش نمایشی تکمیل شد؛ این وضعیت تأیید انجام کار در سرور نیست.", "Demonstration completed; this does not confirm a server-side job."],
        start: ["نمایش حالت پردازش", "Simulate processing"], fail: ["نمایش حالت خطا", "Simulate failure"], finish: ["نمایش حالت تکمیل", "Simulate completion"], retry: ["تلاش دوبارهٔ نمایشی", "Retry demonstration"],
        loading: ["در حال آماده‌سازی نمایشی فهرست…", "Preparing the demonstration list…"], loadDemo: ["نمایش حالت بارگذاری", "Simulate loading"],
        export: ["دریافت فایل در این نمونه فعال نیست", "Download is unavailable in this specimen"]
    };
    const t = key => words[key][WPSConfig.lang === "fa" ? 0 : 1];
    const controlStyle = {__next40pxDefaultSize: true, __nextHasNoMarginBottom: true};
    window.WPSWorkspace = function () {
        const fa = WPSConfig.lang === "fa";
        const [tab, setTab] = useState("reports"), [filter, setFilter] = useState(""), [status, setStatus] = useState("all");
        const [selected, setSelected] = useState(null), [job, setJob] = useState("queued"), [loading, setLoading] = useState(false);
        const [page, setPage] = useState(0), [picked, setPicked] = useState([]), [order, setOrder] = useState("asc");
        const [condition, setCondition] = useState("normal");
        const resetList = () => { setPage(0); setPicked([]); };
        const format = value => new Intl.NumberFormat(fa ? "fa" : "en").format(value);
        const [focusTarget, setFocusTarget] = useState(null);
        useEffect(() => {
            if (!focusTarget) { return; }
            document.getElementById(focusTarget)?.focus();
            setFocusTarget(null);
        }, [focusTarget, job, filter, status, page, condition]);
        const changeJob = next => { setJob(next); setFocusTarget("wps-job-state"); };
        useEffect(() => {
            if (!loading) { return; }
            const timer = setTimeout(() => setLoading(false), 600);
            return () => clearTimeout(timer);
        }, [loading]);
        const records = [{id: "REP-204", title: t("first"), status: "ready"}, {id: "REP-205", title: t("second"), status: "draft"},
            ...["third","fourth","fifth"].map((key,i) => ({id:"REP-" + (206+i), title:t(key), status:"failed"}))];
        const matches = records.filter(row => (status === "all" || row.status === status) &&
            (row.title + " " + row.id).toLocaleLowerCase().includes(filter.toLocaleLowerCase().trim()));
        if (order === "desc") { matches.reverse(); }
        const rows = matches.slice(page*2, page*2+2);
        const statusText = row => t(row.status === "failed" ? "syncFailed" : row.status);
        const button = (key, onClick, props = {}) => h(Button, {onClick, variant: "secondary", ...props}, t(key));
        const paginate = next => { setPage(next); setFocusTarget("wps-list-count"); };
        const refresh = () => { setCondition("normal"); setFocusTarget("wps-reports-heading"); };
        const list = () => {
            if (loading) return h("p", {role:"status"}, h(Spinner), t("loading"));
            if (condition === "empty") return h("p", {role:"status"}, t("empty"));
            if (condition === "error") return h(Notice, {status:"error",isDismissible:false}, t("error"), button("refresh",refresh));
            if (!rows.length) return h(Notice, {status:"info", isDismissible:false}, t("noMatch"),
                button("clear", () => {resetList(); setFilter(""); setStatus("all"); setFocusTarget("wps-report-filter");}));
            return h("div", null,
                h("p", {id:"wps-list-count", role:"status", tabIndex:-1, className:"wps-help"},
                    format(page*2+1)+"–"+format(page*2+rows.length)+(fa ? " از " : " of ")+format(matches.length)+" · "+t("selectedCount")+" "+format(picked.length)),
                h("ul", {className:"wps-records"}, ...rows.map(row => h("li", {key:row.id},
                    h("label", null, h("input", {type:"checkbox", checked:picked.includes(row.id),
                        onChange:event=>setPicked(event.target.checked ? [...picked,row.id] : picked.filter(id=>id!==row.id))}),
                        t("pick")+" ", h("bdi",null,row.id)),
                    h("div",null,h("h3",null,row.title),h("p",{className:"wps-help"},statusText(row))),
                    button("view",()=>setSelected(row),{"aria-label":t("view")+": "+row.title})))),
                matches.length > 2 ? h("div",{className:"wps-actions"},
                    button("previous",()=>paginate(page-1),{disabled:page===0}),
                    button("next",()=>paginate(page+1),{disabled:(page+1)*2>=matches.length})) : null);
        };
        const root = document.getElementById("wps-root"); root.dataset.variant = "workspace"; root.dataset.state = "ready";
        const settings = "options-general.php?page=wps-specimen&variant=discovery&lang=" + WPSConfig.lang + "#wps-section-advanced";
        return h("div", null, h("h1", null, t("heading")), h("p", {className: "wps-intro"}, t("intro")), h("p", null, t("demo")),
            h("nav", {className: "wps-section-nav", "aria-label": t("sections")}, ...["reports", "connection", "jobs"].map(key => button(key, () => setTab(key), {key, variant: tab === key ? "primary" : "secondary", "aria-current": tab === key ? "page" : undefined}))),
            tab === "reports" ? h("section", {className: "wps-section", "aria-labelledby": "wps-reports-heading"}, h("h2", {id: "wps-reports-heading", tabIndex:-1}, t("reports")), h("p", {className: "wps-help"}, t("scope")),
                h("div", {className: "wps-filters"}, h(TextControl, {...controlStyle, id: "wps-report-filter", label: t("filter"), value: filter, onChange:v=>{resetList();setFilter(v);}}),
                    h(SelectControl, {...controlStyle, id: "wps-report-status", label: t("status"), value: status, onChange:v=>{resetList();setStatus(v);}, options: ["all", "ready", "draft", "failed"].map(value => ({value, label: value==="failed"?t("syncFailed"):t(value)}))}),
                    h(SelectControl, {...controlStyle, id:"wps-order", label:t("order"), value:order, onChange:v=>{setOrder(v);setPage(0);}, options:["asc","desc"].map(value=>({value,label:t(value)}))})),
                condition==="stale" ? h(Notice,{status:"warning",isDismissible:false}, t("stale"), button("refresh",refresh)) : null,
                list(),
                h("div", {className:"wps-review"}, button("loadDemo", () => setLoading(true), {disabled: loading})),
                h("details", {className:"wps-review"}, h("summary",null,t("review")),
                    h(SelectControl, {...controlStyle,id:"wps-condition",label:t("condition"),value:condition,onChange:setCondition,
                        options:["normal","empty","error","stale"].map(value=>({value,label:t(value)}))}))) : null,
            tab === "connection" ? h("section", {className: "wps-section", "aria-labelledby": "wps-connection-heading"}, h("h2", {id: "wps-connection-heading"}, t("connection")),
                h("p", null, t("auth")), h("p", null, t("checked")),
                h("p", null, t("configured")), h(Notice, {status: "warning", isDismissible: false}, t("health")), h(Button, {variant: "secondary", href: settings}, t("configure"))) : null,
            tab === "jobs" ? h("section", {className: "wps-section", "aria-labelledby": "wps-jobs-heading"}, h("h2", {id: "wps-jobs-heading"}, t("jobs")),
                h("p", null, h("bdi", null, "JOB-204")), h("div", {id: "wps-job-state", tabIndex: -1, role: "status", "data-state": job},
                    h(Notice, {status: job === "failed" ? "error" : job === "completed" ? "success" : "info", isDismissible: false}, t(job))),
                h("div", {className: "wps-actions"}, job === "queued" ? button("start", () => changeJob("running"), {variant: "primary"}) : null,
                    job === "running" ? [button("fail", () => changeJob("failed"), {key: "fail"}), button("finish", () => changeJob("completed"), {key: "finish", variant: "primary"})] : null,
                    job === "failed" ? button("retry", () => changeJob("queued"), {variant: "primary"}) : null),
                h("p", {className: "wps-help"}, t("export"))) : null,
            selected ? h(Modal, {title: t("details"), onRequestClose: () => setSelected(null), className: "wps-modal" + (fa ? " wps-modal-fa" : "") + (root.dataset.motion === "off" ? " wps-motion-off" : ""), dir: fa ? "rtl" : "ltr", lang: WPSConfig.lang},
                h("h2", null, selected.title), h("p", null, h("bdi", null, selected.id), " · ", statusText(selected)), h("p", null, t("detail")), button("close", () => setSelected(null))) : null);
    };
})();
