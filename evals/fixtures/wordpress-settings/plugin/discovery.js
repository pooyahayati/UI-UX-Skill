/* Curated metadata only: never pass drafts, saved values or secrets to search. */
(function (root) {
    "use strict";
    const {fieldLabels} = typeof module !== "undefined" && module.exports ? require("./model.js") : root.WPSModel;
    function normalize(value) {
        return String(value).normalize("NFKC").toLowerCase().replace(/ي/g, "ی").replace(/ك/g, "ک")
            .replace(/[\u064b-\u065f\u0670\u0640]/g, "").replace(/[\s\u200c\u200d-]+/g, "").trim();
    }
    function search(catalog, query, capabilities) {
        const term = normalize(query);
        if (!term) { return []; }
        const words = String(query).split(/\s+/).map(normalize).filter(Boolean);
        const permitted = catalog.filter(item => capabilities.includes(item.capability) && item.visible !== false);
        const matches = permitted.map(item => {
            const parts = [item.label, item.help, ...(item.aliases || [])].map(normalize);
            const rank = parts.includes(term) ? 3 : parts.some(part => part.includes(term)) ? 2 :
                words.length > 1 && words.every(word => parts.some(part => part.includes(word))) ? 1 : 0;
            return {item, rank};
        });
        const best = matches.reduce((max, row) => Math.max(max, row.rank), 0);
        return matches.filter(row => row.rank && row.rank === best)
            .map(({item:{id, group, label, help}}) => ({id, group, label, help}));
    }
    function catalog(fa) {
        const label = id => fieldLabels[id === "credentialAction" ? "secretAction" : id][fa ? 0 : 1];
        return [
            {id: "title", group: "general", label: label("title"), help: fa ? "نامی برای شناسایی گزارش" : "Name used to identify this report", aliases: ["name", "heading", "نام گزارش"]},
            {id: "enabled", group: "delivery", label: fa ? "ارسال ایمیلی گزارش" : "Email delivery", help: fa ? "فعال‌سازی ارسال گزارش" : "Enable report delivery", aliases: ["notification", "alerts", "اعلان", "ارسال"]},
            {id: "email", group: "delivery", label: fa ? "دریافت‌کنندهٔ گزارش" : "Recipient address", help: fa ? "نشانی ایمیل دریافت‌کننده" : "Email recipient for scheduled reports", aliases: ["inbox", "recipient email", "گیرنده", "دریافت کننده"]},
            {id: "endpoint", group: "advanced", label: label("endpoint"), help: fa ? "نشانی امن اتصال فنی" : "Secure technical connection address", aliases: ["webhook", "callback", "where reports get sent back", "وب‌هوک", "وب هوک"]},
            {id: "credentialAction", group: "advanced", label: fa ? "کلید اتصال" : "Connection credential", help: fa ? "حفظ، جایگزینی یا حذف مقدار حساس" : "Keep, replace or remove the credential", aliases: ["API key", "token", "کلید", "توکن"]}
        ].map(item => ({...item, aliases: [...item.aliases, label(item.id)], capability: "manage_options"}));
    }
    function permitted(fa, capabilities) {
        return catalog(fa).filter(item => item.visible !== false && capabilities.includes(item.capability));
    }
    const api = {normalize, search, catalog, permitted};
    if (typeof module !== "undefined" && module.exports) { module.exports = api; }
    else { root.WPSDiscovery = api; }
})(typeof window === "undefined" ? globalThis : window);
