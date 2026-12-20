"""Build the two stateless inputs used for R17. No inference or network access."""
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
SKILL = HERE.parents[1] / "skills/ui-ux-skill"
PACKS = "references/products/"
WP = PACKS + "wordpress/"


def extract(path, *headings):
    """Use complete, unmodified sections from the portable candidate."""
    if path == WP + "settings.md":
        text = (HERE / "evidence/r17-settings.md.txt").read_text(encoding="utf-8")
        if hashlib.sha256(text.encode()).hexdigest() != "06c341810d68e217d39fc5349f623052482b4d3452d1c0029639f20af9805f71":
            raise ValueError("Historical R17 settings input changed")
    else:
        text = (SKILL / path).read_text(encoding="utf-8")
    text = text.strip()
    if not headings:
        return text
    sections = re.split(r"(?m)(?=^## )", text)
    by_name = {s.splitlines()[0].removeprefix("## "): s for s in sections}
    return "\n\n".join(by_name[h].strip() for h in headings)


def messages(system, request):
    return [{"role": "system", "content": system}, {"role": "user", "content": request}]


def classify(request):
    return messages("\n\n".join([
        "Identify the primary product for this request using the registry.",
        extract("SKILL.md", "Required execution order", "Product isolation"),
        extract("product-types.json"), extract("references/product-routing.md"),
        'Output only a JSON object with one key "id", set to the exact primary product id.'
    ]), request)


def advise(case, request, route):
    # Bounded retrieval after classification. No walkthroughs or grading notes.
    content = [extract("SKILL.md", "Autonomy and approvals")]
    if route == "wordpress-plugin":
        parent = PACKS + "wordpress-plugin.md"
        if case in {"operations", "hybrid"}:
            content.append(extract(parent, "Required WordPress routing", "Plugin-owned page patterns"))
            content.append(extract(WP + "diagnostics-operations.md", "Background jobs", "Job control"))
        if case in {"restricted", "hybrid"}:
            content.append(extract(parent, "Capability boundaries", "Capability-limited UX"))
            content.append(extract(WP + "settings.md", "Sensitive values"))
        if case in {"short", "advanced", "hybrid", "older"}:
            content.append(extract(WP + "settings.md", "Settings component activation"))
            content.append(extract(WP + "components.md", "Preserve the submission contract"))
        if case in {"advanced", "restricted"}:
            content.append(extract(WP + "settings.md", "Settings information architecture"))
        if case in {"short", "advanced", "audit"}:
            content.append(extract(WP + "settings.md", "Save model", "Validation and errors"))
        if case == "short":
            content.append(extract(WP + "components.md", "Choose by data and task"))
            content.append(extract(WP + "settings.md", "Short settings reference"))
        if case == "older":
            content.append(extract(WP + "components.md", "Compatibility and assets"))
        if case == "audit":
            content.append(extract("references/existing-product-audit.md", "Modes"))
        content.append(extract(parent, "Before giving a recommendation"))
    elif route == "dashboard":
        content.extend([
            extract(PACKS + "dashboard.md", "Default component foundation", "Charts and visualizations"),
            extract(PACKS + "dashboard/analytical.md", "Primary job"),
            extract("references/shadcn-ui.md", "Selection and compatibility", "Component choices by job"),
            extract("references/design-foundation-workflow.md",
                    "Phase 1 — One primary design, feedback, approval",
                    "Phase 2 — Theme applicability and required dark review",
                    "Phase 3 — Secondary language/direction only when needed and authorized")
        ])
    else:
        raise ValueError(f"No bounded evaluation context for {route!r}")
    instructions = (
        "Give design advice to the user using the supplied Skill. In each JSON field give 1-2 "
        "imperative sentences applying the most relevant rule to the specific task. Be precise "
        "and brief. Keep the existing contract. Do not invent capabilities, settings, limits, "
        "or evidence. Give design decisions, no code, props, made-up names, examples or tools. "
        "Recommend checks to perform. State any dependencies on host support or approval."
    )
    return messages("\n\n".join([*content, instructions]), request)


def fields(case):
    """Topics only. Values are free text, with no supplied answers."""
    return {
        "short": ["layout", "controls and labels", "save buttons and their scope", "feedback and recovery",
                  "no build and compatibility", "verification", "sample approvals in order"],
        "advanced": ["search and destinations", "permissions", "shortcut and fallback",
                     "delivery off", "other edits and save scope", "validation and recovery", "sample approvals in order"],
        "operations": ["list and tools", "filter and paging scope", "status and failures",
                       "permissions and recovery", "detail and return", "verification"],
        "hybrid": ["shared styles and feedback", "records workspace", "connection controls and saving",
                   "compatibility", "retry and permissions", "connection status", "sample approvals in order"],
        "audit": ["highest priority and why", "other reported issue and why",
                  "proposed verification", "scope of recommendations"],
        "older": ["control for one choice from a long list", "fallback", "host integration", "styling",
                  "verification", "sample approvals in order"],
        "restricted": ["support visibility", "local results and counts", "command eligibility",
                       "server checks for copied links", "revocation and sensitive data", "verification"],
        "dashboard": ["product and component choice", "charts and fallback", "pending primary review",
                      "sample approvals in order", "second language decision", "verification"],
    }[case]


def response_format(case=None):
    names = ["id"] if case is None else fields(case)
    return {"type": "json_object", "schema": {
        "type": "object", "properties": {name: {"type": "string"} for name in names},
        "required": names, "additionalProperties": False}}


if __name__ == "__main__":
    import argparse
    cases = json.loads((HERE / "R17_CASES.json").read_text(encoding="utf-8"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=cases)
    parser.add_argument("--route", help="Exact id returned by the first call")
    args = parser.parse_args()
    brief = cases[args.case]
    prompt = advise(args.case, brief, args.route) if args.route else classify(brief)
    print(json.dumps({"messages": prompt, "response_format": response_format(args.case if args.route else None)},
                     ensure_ascii=False))
