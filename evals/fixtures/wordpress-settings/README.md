# Real WordPress settings specimen

Synthetic evaluation plugin, not a production settings engine. Uses WordPress's
public shared controls and a no-build JavaScript entry; no npm/Composer dependency
is added. The two hosts are WordPress 6.8 (compatibility floor) and 7.1.3 (stable
verified 2026-10-10), PHP 8.3, and MariaDB 11.4. Update execution-time versions
deliberately and retain the new compatibility evidence.

## Start

For the R17 comparison use a fresh, isolated project and the additional
[override](compose.r17.yaml) to select 7.2. The commands below this section
retain 7.1.3 for compatibility. Both use the same local ports, so run one
project at a time. Set the three synthetic passwords described below, load
official fa_IR admin translations on both hosts and keep the evidence folder
outside the source tree. No production data is needed.

```sh
docker compose -p uiux-r17-eval -f evals/fixtures/wordpress-settings/compose.yaml -f evals/fixtures/wordpress-settings/compose.r17.yaml up -d
docker exec uiux-r17-eval-current-1 php /fixture/bootstrap.php --persian
docker exec uiux-r17-eval-minimum-1 php /fixture/bootstrap.php --persian
node evals/wordpress-settings/r17_checks.cjs 5
node evals/wordpress-settings/r17_measure.cjs after
node evals/wordpress-settings/r17_zoom.cjs
node evals/wordpress-settings/r17_tasks.cjs
python -B -X utf8 evals/wordpress-settings/test_r17_evidence.py
```

The browser commands use installed Edge and Playwright. Set WPS_EVIDENCE_DIR
to a fresh directory. The zoom check uses a temporary extension in a disposable
browser context. Run the measurement with `before` only against an isolated
copy with the original plugin from 6bdf174 and the same R17 harness. Do not
replace a working plugin. Each run resets only synthetic settings. Keep the
same host, translations, browser and cache conditions. See the [comparison
protocol](../../../docs/R17_EXECUTION.md#comparison-protocol).

### Compatibility hosts

Use an existing Docker installation and set random **synthetic**
`WPS_DB_PASSWORD`, `WPS_DB_ROOT_PASSWORD`, and `WPS_ADMIN_PASSWORD` in your process
environment. Do not commit them. Inspect available images and ports first.

```sh
docker compose -p uiux-r16-wps -f evals/fixtures/wordpress-settings/compose.yaml up -d
docker exec uiux-r16-wps-current-1 php /fixture/bootstrap.php
docker exec uiux-r16-wps-minimum-1 php /fixture/bootstrap.php
```

Core downloads come from WordPress.org into fresh fixture volumes. Bootstrap is
CLI-only, idempotent and cannot send mail. It creates synthetic administrator,
second administrator and subscriber accounts. `--reset` resets only this fixture's
own synthetic settings option; never run it against a real site. `--persian`
selects the administrator's Persian locale after official translation files are
available in that host's languages directory. Browser tests reset synthetic
settings on both hosts at their start to make repeat runs reproducible.

Open the owned settings page:

- [Current specimen](http://127.0.0.1:8790/wp-admin/options-general.php?page=wps-specimen)
- [Minimum-version specimen](http://127.0.0.1:8791/wp-admin/options-general.php?page=wps-specimen)

Use `variant=simple` for the short form, `lang=en` for the English compatibility
variant and `fault=load` for initial-load failure. Test review controls provide
rejection, delay and uncertain-response demonstrations. Normal requests remain
independent of them; no external service/mail request occurs.

R12 adds two opt-in variants, preserving the original default and short form:

- [Findable settings](http://127.0.0.1:8790/wp-admin/options-general.php?page=wps-specimen&variant=discovery): curated intent search, section navigation and existing per-section saves.
- [Internal workspace](http://127.0.0.1:8790/wp-admin/options-general.php?page=wps-specimen&variant=workspace): synthetic report filters/detail, connection status and background-work state transitions. It has no external service or job engine.

Append `&lang=en` for LTR content or use port `8791` for the minimum host.
The configured 7.1.3 host is a retained test target, not a claim of latest stable
WordPress. The selected component exports/props are verified on both actual hosts.

## Verify

Using an already available Node/Playwright and Chromium-family browser runtime:

```sh
node evals/wordpress-settings/test_model.cjs
# Set WPS_EVIDENCE_DIR to an existing directory outside the product checkout.
# WPS_BROWSER_CHANNEL defaults to msedge; WPS_DOCKER defaults to docker.
node evals/wordpress-settings/test_r16_browser.cjs
node evals/wordpress-settings/run_browser.cjs
node evals/wordpress-settings/run_validation.cjs
node evals/wordpress-settings/run_discovery.cjs
python -B -X utf8 evals/wordpress-settings/test_contracts.py
python -B -X utf8 evals/wordpress-settings/test_r13_evidence.py
```

The browser runner reads the synthetic login credential privately from the owned
container; it does not print it or retain session cookies in Git. It exercises
server requests, two admin sessions, denied reads/writes, actual response loss after a
commit, keyboard/modal behavior, minimum/current hosts and Persian normal/narrow
captures plus an owned-surface 200% CSS zoom stress check. That stress check is not
native browser zoom or assistive-technology certification.
Generated captures/reports stay outside source; selected accepted evidence is
retained under the dedicated evaluation suite. Structural/model checks do not
replace real-admin observation. See [design criteria](DESIGN.md) and
[actual execution](../../wordpress-settings/EXECUTION.md).

Run the browser suites sequentially with distinct output folders. Each resets
only its owned synthetic option.
`run_discovery.cjs --settings-only` deliberately omits the workspace observation;
it cannot stand in for full acceptance. The full runner binds fixture, guide,
runner and capture hashes, actual host/assets and local date/UTC instant. Native
control label association and label-click behavior are checked alongside search
focus. See [R16 runtime acceptance](../../../docs/R16_EXECUTION.md#r165) and
the [historical R12 record](../../../docs/R12_EXECUTION.md).

Stop or remove only this Compose project's containers/volumes when finished;
verify ownership before removing synthetic data. The old compatibility host is
loopback-only for testing, not a deployment recommendation. Screenshots and
synthetic assets do not grant product-owner approval or universal accessibility
certification. Included Vazirmatn font files retain their [SIL OFL license](plugin/fonts/OFL.txt).
