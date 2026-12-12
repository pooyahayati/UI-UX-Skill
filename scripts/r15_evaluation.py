"""Validate reviewed icon runs against the sources that actually produced them."""
from pathlib import Path
from evidence_json import load_json
from release_version_binding import content_digest
from behavior_evaluation import digest
from r14_evaluation import RUNTIME_IDS, errors as r14_errors

ROOT = Path(__file__).resolve().parents[1]
RECORD = 'evals/r15/evidence/runtime.json'
CURRENT = 'evals/r16/icons/runtime.json'
CURRENT_ACCEPTED = '429a05ad5d53dd9c1a8f774c8a364115840fb6860a7c28f7a7f5282072b74391'
ARCHIVED = {'scripts/test_icon_morph_browser.mjs', 'evals/fixtures/icon-morph/adapter.mjs',
            'evals/fixtures/icon-morph/fixture.mjs', 'scripts/runtime_appearance.py'}
ACCEPTED = 'def8b604d23d7c3c944bec0dcb5317985bef4aa97fc25fdeab573f56fb71d81e'
SOURCES = {'scripts/test_icon_morph_browser.mjs', 'scripts/runtime_appearance.py', 'scripts/runtime_icons.py',
           *('evals/fixtures/icon-morph/' + name for name in ('index.html', 'adapter.mjs', 'fixture.mjs', 'provider.json'))}


def check_run(result, root, current):
    try:
        record = CURRENT if current else RECORD
        if result is None:
            result = load_json(root / record)
        if result.get('schema_version') != 1 or result.get('stage') != ('R16.4' if current else 'R15.3'):
            return ['Invalid runtime scope']
        rows = result['observations']
        expected = RUNTIME_IDS | {'BFCACHE', 'COLD-RECOVERY'}
        if current:
            expected.add('DEGRADED-200')
        if len(rows) != len(expected) or {row['id'] for row in rows} != expected:
            return ['Missing/duplicate/unknown runtime observation']
        if any(row['status'] != 'passed' or not row['details'] for row in rows):
            return ['Non-passing runtime observation']
        observations = {row['id']: row['details'] for row in rows}
        if current:
            recovery = observations['DEGRADED-200']
            if (recovery['rejected'] != ['history', 'storage', 'defaults', 'private', 'partial', 'motion', 'geometry']
                    or any(recovery.get(k) is not True for k in ('coldStatic', 'privateIsolated', 'retained', 'recovered'))):
                return ['Incomplete degraded-response recovery evidence']
        cycles = observations['BFCACHE']['cycles']
        if (len(cycles) != 4 or {(c['provider'], c['initialOpen']) for c in cycles} !=
                {(p, state) for p in ('static', 'morphicons') for state in (False, True)} or
                any(type(c['initialOpen']) is not bool or any(c.get(k) is not True for k in
                    ('persisted','pointerKeyboard','singleActivation','focus','reducedAfterReturn','geometry')) for c in cycles)):
            return ['Incomplete/contradictory BFCache recovery evidence']
        cold = observations['COLD-RECOVERY']['cases']
        if (len(cold) != 2 or {c['failure'] for c in cold} != {'http','network'} or
                any(c.get('providerRequests') != 0 or c.get('selectedFamily') != 'solid' or c.get('selectedVariant') != 'badge' or
                    any(c.get(k) is not True for k in ('pendingUsable','failedUsable','directionalRTL','persisted',
                        'recoveryPreservesOpen','recoveryPreservesFocus','recoveryReduced','lastValidRetained')) for c in cold)):
            return ['Incomplete/contradictory cold-start recovery evidence']
        pin = load_json(root/'evals/fixtures/icon-morph/provider.json')
        if result['engine'] != {k: pin[k] for k in ('name','version','integrity')} or not result.get('browser'):
            return ['Runtime provider/environment identity changed']
        payload = observations['PAYLOAD']
        if (payload['static_provider_bytes'] != 0 or payload['budget_gzip_bytes'] != pin['budget']['additional_route_gzip_bytes'] or
                not 0 < payload['additional_gzip_bytes'] <= payload['budget_gzip_bytes']):
            return ['Runtime payload budget violated']
        if set(result['source']) != SOURCES:
            return ['Runtime source inventory changed']
        for name, sha in result['source'].items():
            path = root / 'evals/r16/r15-runtime-source' / name if not current and name in ARCHIVED else root / name
            if path.is_symlink() or digest(path.read_bytes().replace(b'\r\n',b'\n')) != sha:
                return ['Runtime producer/input changed: ' + name]
        if set(result['artifacts']) != {'mobile.png'}:
            return ['Runtime artifact inventory changed']
        for name, sha in result['artifacts'].items():
            path = (root / record).parent / name
            if path.is_symlink() or digest(path.read_bytes()) != sha:
                return ['Runtime artifact changed: ' + name]
        if content_digest(result) != (CURRENT_ACCEPTED if current else ACCEPTED):
            return ['Reviewed runtime record identity changed']
        return []
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        return ['Invalid runtime evidence: ' + str(error)]


def errors(result=None, *, root=ROOT):
    return (check_run(result, root, False) or check_run(None, root, True)
            or r14_errors('evals/r14/evidence/icon-runtime.json', root=root,
                          runtime_source_root=root/'evals/r15/r14-runtime-source'))


if __name__ == '__main__':
    import sys
    problems = errors()
    print('\n'.join(problems) if problems else 'R16 icon evidence and R15/R14 history verified. Synthetic runtime only.')
    sys.exit(bool(problems))
