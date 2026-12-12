import {mountDisclosure,validDisclosure} from './adapter.mjs';
const q=s=>document.querySelector(s), params=new URLSearchParams(location.search);
const view=mountDisclosure({button:q('#disclosure'),panel:q('#panel'),svg:q('svg'),
  media:matchMedia('(prefers-reduced-motion: reduce)'),
  loadEngine:params.has('static')?null:()=>import('./vendor/dom.js')});
let last,controller,loadGeneration=0,privatePreview=false;
async function applyRecord(record, source) {
  const {config,tokens}=record,asset=tokens?.icons?.disclosure;
  if(record.source!==source || !config || !validDisclosure(asset) ||
    (source==='published' && (!Number.isSafeInteger(record.revision) || record.revision<0)) ||
    asset.family!==config.iconFamily || asset.variant!==config.disclosureIcon ||
    !['reduced','standard'].includes(config.motion) ||
    tokens['--duration']!==(config.motion==='reduced'?'0ms':'140ms')) throw Error('Unavailable appearance');
  // apply() validates before its synchronous state change. Provider loading
  // can finish later and never decides which record is the public baseline.
  const pending=view.apply(tokens);
  for(const [key,value] of Object.entries(tokens))
    if(key.startsWith('--') && typeof value==='string')document.documentElement.style.setProperty(key,value);
  privatePreview=source==='private-preview';
  if(!privatePreview)last=record;
  q('#provenance').textContent=`${record.source}; ${record.config.iconFamily}/${record.config.disclosureIcon}; ${record.config.motion}`;
  await pending;
}
async function show(record) {
  if(!last)throw Error('Load a published baseline before showing a private preview');
  const ticket=++loadGeneration;controller?.abort();
  await applyRecord(record,'private-preview');
  if(ticket===loadGeneration)q('#load-status').textContent='Private preview.';
}
async function reload() {
  controller?.abort();controller=new AbortController();const ticket=++loadGeneration;
  try {
    const response=await fetch('/api/v1/tenants/a/published',{signal:controller.signal});if(!response.ok)throw Error();
    const record=await response.json();if(ticket!==loadGeneration)return;
    await applyRecord(record,'published');
    if(ticket===loadGeneration)q('#load-status').textContent='Appearance loaded.';
  } catch {
    if(ticket!==loadGeneration)return;
    if(last && privatePreview)await applyRecord(last,'published');
    if(ticket===loadGeneration)q('#load-status').textContent=last?
      'Appearance unavailable; retaining the last valid appearance.':
      'Appearance unavailable; using the static default.';
  }
}
// Test-only API; private preview uses the existing authenticated preview endpoint.
window.fixture={view,reload,show,get last(){return last;}};
function pagehide(event) {
  ++loadGeneration;controller?.abort();
  if(event.persisted)view.suspend();
  else {view.destroy();removeEventListener('pagehide',pagehide);removeEventListener('pageshow',pageshow);}
}
function pageshow(event) {if(event.persisted){view.resume();if(!last)reload();}}
addEventListener('pagehide',pagehide);addEventListener('pageshow',pageshow);
await reload();window.ready=true;
