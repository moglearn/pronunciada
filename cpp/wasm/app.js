// The local page: pick a language, read a sentence, record, see the word and
// sound probabilities. Everything runs in this page. The expected sounds of
// every sample sentence were computed beforehand (sentences.json). A sentence the
// visitor types is turned into its expected sounds in the page too, by the
// library's own text code running in a worker (text-worker.js).

// Where the page gets what it does not carry itself. MODEL_URL: the 31 MB speech model (too large
// for a page asset on some hosts; it may sit on another site, fetched with CORS and no
// credentials). TEXT_WORKER: the worker that turns a typed sentence into its expected sounds on the
// device; it needs the text/ folder (scripts/make_text_bundle.py). TARGETS_URL: a text server that
// does the same (scripts/text_targets_server.py), used only when text/ is absent. With neither,
// there is no typing box.
const MODEL_URL = 'models/pronunciada.onnx?v=1';
const DATA = '2.1.1'; // the package version the language files were made with: a browser never mixes builds
const languageUrl = (lang) => `models/pronunciada-${lang}.bin?v=${DATA}`;
const TEXT_WORKER = 'text-worker.js';
const TEXT_MANIFEST = 'text/manifest.json';
const TARGETS_URL = '';
const MAX_TYPED = 200;
const MAX_RECORD_MS = 30000; // a recording is stopped and scored after this long

const el = (id) => document.getElementById(id);
const CACHE = 'pronunciada-cpp-v1';
const state = {
  data: null, // sentences.json
  lang: null,
  sentence: 0,
  live: null, // the example whose recording is being scored here
  requesting: false, // waiting for the microphone permission dialog
  consented: false, // the visitor agreed to download the model (or it is already kept)
  typed: null, // {text, target} of the visitor's own sentence, for the chosen language
  scorer: null,
  scorerLang: null,
  samples: null, // Float32Array at 16 kHz of the last recording
  recorder: null,
  busy: false, // a language is loading or a recording is being read or scored
  loadMs: null,
  ort: null, // onnxruntime-web, when the threaded build is used
  session: null, // its session of the speech model (shared by all languages)
  triedThreads: false,
  threads: 1,
};

// The threaded build needs SharedArrayBuffer, which browsers give only to a
// cross-origin isolated page. Otherwise, or if anything in it fails, the
// single-thread build is used and nothing is said about it.
async function loadThreadedRuntime(model) {
  if (!self.crossOriginIsolated) return false;
  try {
    const ort = await import('./ort/ort.wasm.min.mjs');
    const threads = Math.max(1, Math.min(4, navigator.hardwareConcurrency || 1));
    ort.env.wasm.numThreads = threads;
    ort.env.wasm.wasmPaths = new URL('ort/', location.href).href;
    state.session = await ort.InferenceSession.create(model, {
      executionProviders: ['wasm'],
      graphOptimizationLevel: 'all',
    });
    state.ort = ort;
    state.threads = threads;
    return true;
  } catch (e) {
    state.ort = null;
    state.session = null;
    return false;
  }
}

// The example and sentence picker need no WebAssembly. Load Emscripten
// once, alongside the model, only when someone actually wants to score.
var Module;
let runtime;
function loadRuntime() {
  if (!runtime) {
    runtime = new Promise((resolve, reject) => {
      Module = {locateFile: (path) => path, onRuntimeInitialized: resolve, onAbort: reject};
      const script = document.createElement('script');
      script.src = 'pronunciada-wasm-main.js';
      script.onerror = reject;
      document.head.append(script);
    }).catch((error) => {
      runtime = null;
      throw error;
    });
  }
  return runtime;
}

function status(text, frac) {
  if (el('status').textContent !== text) el('status').textContent = text;
  el('bar').hidden = frac === undefined;
  el('bar').firstElementChild.style.width = frac === undefined ? '0' : Math.round(frac * 100) + '%';
}

// What a download says. It is quiet while the visitor is reading aloud, and it never replaces an answer to them.
function mayReport() {
  return !state.recorder && !state.requesting && /^($|Recording downloads|Getting)/.test(el('status').textContent);
}

function progress(text, frac) {
  if (mayReport()) status(text, frac);
}

function mb(bytes) {
  return (bytes / 1e6).toFixed(bytes < 1e7 ? 1 : 0) + ' MB';
}

// A file from the browser's cache, downloaded (with progress) the first time.
async function fetchCached(url, label, total) {
  let cache = null;
  try {
    cache = await caches.open(CACHE);
    const hit = await cache.match(url);
    if (hit) return new Uint8Array(await hit.arrayBuffer());
  } catch (e) {
    cache = null; // no Cache Storage (private mode, file://): plain download
  }
  const resp = await fetch(url, {mode: 'cors', credentials: 'omit'});
  if (!resp.ok) throw new Error('cannot download ' + url);
  const size = total || Number(resp.headers.get('content-length')) || 0;
  const reader = resp.body.getReader();
  const parts = [];
  let got = 0;
  for (;;) {
    const {done, value} = await reader.read();
    if (done) break;
    parts.push(value);
    got += value.length;
    progress('Getting the scorer…', size ? got / size : undefined);
  }
  const out = new Uint8Array(got);
  let at = 0;
  for (const p of parts) {
    out.set(p, at);
    at += p.length;
  }
  // only the whole file is kept: a sign-in page of a public network also answers 200
  const type = resp.headers.get('content-type') || '';
  const whole = total
    ? got === total
    : Number(resp.headers.get('content-length')) > 1e7 && !/^text\//i.test(type);
  if (cache && whole) {
    try {
      await cache.put(url, new Response(out.slice()));
    } catch (e) {
      // quota: the file is used without keeping it
    }
  }
  return out;
}

// a kept file that could not be used is dropped, so the next load downloads it again
async function forget(url) {
  try {
    await (await caches.open(CACHE)).delete(url);
  } catch (e) {
    // no Cache Storage: nothing was kept
  }
}

// files kept from an earlier build of this page are of no use any more and take up to 150 MB
async function prune(langs) {
  try {
    const cache = await caches.open(CACHE);
    const now = new Set([MODEL_URL, ...langs.map(languageUrl)].map((u) => new URL(u, location.href).href));
    for (const kept of await cache.keys()) if (!now.has(kept.url)) await cache.delete(kept);
  } catch (e) {
    // no Cache Storage: nothing was kept
  }
}

async function start() {
  state.data = await (await fetch('sentences.json')).json();
  await prune(state.data.languages.map((L) => L.lang));
  const langs = el('langs');
  for (const L of state.data.languages) {
    const option = new Option(L.name, L.lang);
    option.lang = L.lang;
    langs.add(option);
  }
  langs.onchange = () => chooseLanguage(langs.value);
  makePicks();
  const guess = (navigator.language || 'en').slice(0, 2);
  const first = state.data.languages.find((L) => L.lang === guess) ? guess : 'en';
  // the first visit downloads the model only after a click (phones on mobile data)
  let cached = false;
  try {
    cached = !!(await (await caches.open(CACHE)).match(MODEL_URL));
  } catch (e) {
    cached = false;
  }
  await chooseLanguage(first);
  if (cached) {
    // The site can prepare a hidden preview. Restore a cached model only
    // when the demo is visible, and never race a manual setup click.
    const observer = new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting) return;
      observer.disconnect();
      if (!state.scorer) fetchAhead();
    });
    observer.observe(document.documentElement);
  }
}

function language() {
  return state.data.languages.find((L) => L.lang === state.lang);
}

// ahead: also fetch the language's scorer, if the visitor has one already
async function chooseLanguage(lang, sentence = 0, ahead = true) {
  if (state.busy || state.recorder) return;
  state.lang = lang;
  el('langs').value = lang;
  state.typed = null;
  state.sentence = sentence;
  el('typedtext').value = '';
  el('typedtext').lang = lang;
  typedNote();
  el('facts').hidden = true;
  el('benchStatus').textContent = '';
  changeSentence(sentence);
  if (state.consented) {
    setBusy(false);
    if (ahead) fetchAhead();
    else readyMessage();
  }
  else {
    const size = mb(state.data.model_bytes + language().bundle_bytes);
    status(`Recording downloads ${size} once. Nothing is uploaded.`);
    setBusy(false);
  }
}

function readyMessage() {
  status(
    navigator.mediaDevices?.getUserMedia && window.MediaRecorder
      ? 'Nothing is uploaded.'
      : 'This browser cannot record. Open an audio file under More.'
  );
}

// The scorer of the chosen language, fetched while the visitor goes on. Whoever needs it waits for it in score().
function fetchAhead() {
  const lang = state.lang;
  loadScorer(lang).then(
    () => {
      state.consented = true;
      if (lang === state.lang && !state.busy && mayReport()) readyMessage();
    },
    () => {}
  );
}

async function prepare() {
  setBusy(true);
  status('Getting the scorer…');
  try {
    await loadScorer(state.lang);
    state.consented = true;
    readyMessage();
    return true;
  } catch (e) {
    status('The scorer could not be loaded. Check your connection.');
    el('again').hidden = !state.samples;
    return false;
  } finally {
    setBusy(false);
  }
}
// Score the example's recording here, with the same scorer that takes the visitor's own.
el('live').onclick = async () => {
  const chosen = current().example;
  if (!chosen || state.busy || state.recorder) return;
  pause();
  if (!(state.scorer && state.scorerLang === state.lang) && !(await prepare())) return;
  try {
    const saved = await example(chosen);
    if (current().example !== chosen) return;
    state.samples = saved.samples;
    state.live = chosen;
    await score();
  } catch (e) {
    status('The example could not be loaded. Please try again.');
  }
};

// One load at a time: the second waits for the first, since both use the same memory.
let loading = Promise.resolve();
function loadScorer(lang) {
  const next = loading.then(() => loadNow(lang));
  loading = next.catch(() => {});
  return next;
}

async function loadNow(lang) {
  if (state.scorerLang === lang) return;
  const L = state.data.languages.find((x) => x.lang === lang);
  const bundleUrl = languageUrl(lang);
  const [model] = await Promise.all([
    fetchCached(MODEL_URL, 'the model', state.data.model_bytes),
    loadRuntime(),
  ]);
  const bundle = await fetchCached(bundleUrl, L.name, L.bundle_bytes);
  progress('Getting the scorer…');
  await new Promise((r) => setTimeout(r, 0));
  if (state.scorer) {
    state.scorer.free();
    state.scorer = null;
    state.scorerLang = null;
  }
  const t = performance.now();
  if (!state.triedThreads) {
    state.triedThreads = true;
    await loadThreadedRuntime(model);
  }
  if (state.session) {
    try {
      state.scorer = createThreadedPronunciationScorer(Module, state.ort, state.session, bundle);
    } catch (e) {
      state.scorer = null;
    }
  }
  if (!state.scorer) {
    state.threads = 1;
    try {
      state.scorer = createPronunciationScorer(Module, model, bundle);
    } catch (e) {
      // the speech model is known to be good when the threaded runtime loaded it
      if (!state.session) {
        await forget(MODEL_URL);
        state.triedThreads = false;
      }
      await forget(bundleUrl);
      throw e;
    }
  }
  state.loadMs = performance.now() - t;
  state.scorerLang = lang;
}

// the sentence being read: a ready-made one, or the visitor's own (state.sentence === -1)
function current() {
  return state.sentence === -1 && state.typed ? state.typed : language().sentences[state.sentence];
}

function editSentence(open) {
  el('typed').hidden = !open;
  el('write').setAttribute('aria-expanded', String(open));
  el('result').classList.toggle('typing', open);
  typedMessage('');
  if (open) el('typedtext').focus();
  setBusy(state.busy);
}

function changeSentence(k) {
  state.sentence = k;
  const L = language();
  el('sentence').textContent = current().text;
  el('sentence').lang = el('words').lang = L.lang;
  el('result').classList.toggle('long', current().text.length > (/ja|zh|ko/.test(L.lang) ? 24 : 58));
  editSentence(false);
  state.samples = null;
  state.live = null;
  el('again').hidden = true;
  el('record').lastElementChild.textContent = 'Record yourself';
  personal = null;
  el('switch').hidden = true;
  showExample();
  if (state.scorerLang === state.lang) readyMessage();
}

function move(delta) {
  const n = language().sentences.length;
  const choices = Array.from({length: n}, (_, i) => i);
  if (state.typed) choices.push(-1);
  changeSentence(choices[(choices.indexOf(state.sentence) + delta + choices.length) % choices.length]);
}

el('prev').onclick = () => move(-1);
el('next').onclick = () => move(1);
el('write').onclick = () => editSentence(el('typed').hidden);

function typedMessage(text, bad) {
  const m = el('typedmsg');
  m.textContent = text;
  m.classList.toggle('bad', !!bad);
}

// ---- the visitor's own sentence: its sounds are worked out in the page

const reader = {manifest: null, worker: null, calls: new Map(), next: 1, ready: new Set(), onStatus: null};

// what a first sentence in this language still has to download, in bytes (0 once it is loaded)
function readerDownload(lang) {
  const m = reader.manifest;
  if (!m || !m.languages[lang] || reader.ready.has(lang)) return 0;
  return (reader.ready.size ? 0 : m.shared.bytes) + m.languages[lang].bytes;
}

function typedNote() {
  const need = readerDownload(state.lang);
  el('typednote').textContent = !reader.manifest
    ? 'Only this text goes to a server, to look up its sounds.'
    : need
      ? `Downloads ${mb(need)} once.`
      : '';
}

// The sentence's expected sounds from the worker. Throws an Error whose `kind` is 'rejected' (the
// text cannot be used; `message` says why) or 'engine' (the text reader could not run here).
function localTarget(sentence, lang, onStatus) {
  const fail = (kind, message) => Object.assign(new Error(message), {kind});
  if (!reader.worker) {
    const w = new Worker(TEXT_WORKER, {type: 'module'});
    w.onmessage = (e) => {
      const m = e.data;
      if (m.starting) return reader.onStatus && reader.onStatus('Loading the text reader…');
      if (m.progress) {
        return reader.onStatus && reader.onStatus(`Downloading the text reader: ${mb(m.progress.done)} of ${mb(m.progress.total)}`);
      }
      const call = reader.calls.get(m.id);
      if (!call) return undefined;
      reader.calls.delete(m.id);
      if (m.error) return call.reject(fail('engine', m.error));
      if (m.status === 200) {
        reader.ready.add(call.lang);
        return call.resolve(m.body);
      }
      const rejected = m.status >= 400 && m.status < 500;
      return call.reject(fail(rejected ? 'rejected' : 'engine', (m.body && m.body.error) || 'the text could not be read'));
    };
    w.onerror = () => {
      for (const call of reader.calls.values()) call.reject(fail('engine', 'the text reader stopped'));
      reader.calls.clear();
      reader.worker = null;
      w.terminate();
    };
    reader.worker = w;
  }
  reader.onStatus = onStatus;
  return new Promise((resolve, reject) => {
    const id = reader.next++;
    reader.calls.set(id, {resolve, reject, lang});
    reader.worker.postMessage({id, text: sentence, lang});
  });
}

el('write').hidden = !TARGETS_URL;
fetch(TEXT_MANIFEST)
  .then((r) => (r.ok ? r.json() : null))
  .then((m) => {
    if (!m || !m.languages || typeof Worker === 'undefined') return;
    reader.manifest = m;
    el('write').hidden = false;
    typedNote();
  })
  .catch(() => {});
el('typedtext').maxLength = MAX_TYPED;
el('typed').onsubmit = async (e) => {
  e.preventDefault();
  const text = el('typedtext').value.trim();
  if (state.busy || state.recorder) return;
  if (!text) return typedMessage('Enter a sentence first.', true);
  if ([...text].length > MAX_TYPED) {
    typedMessage(`Please keep it under ${MAX_TYPED} characters.`, true);
    return;
  }
  const lang = state.lang;
  setBusy(true);
  typedMessage('Working out the sounds of your sentence…');
  try {
    const target = reader.manifest
      ? await localTarget(text, lang, (m) => typedMessage(m))
      : await requestTarget(TARGETS_URL, text, lang, {
          onSlow: () => typedMessage('Still waiting for the server; the first answer can take a few seconds…'),
        });
    state.typed = {text, target};
    changeSentence(-1);
    el('sentence').focus();
  } catch (err) {
    typedMessage(
      err.kind === 'rejected'
        ? `This sentence cannot be used: ${err.message}.`
        : err.kind === 'engine'
          ? 'The text reader could not run on this device. The sample sentences still work.'
        : err.kind === 'timeout'
          ? 'The server did not answer in time. Please try again; the sample sentences still work.'
          : 'The sentence server could not be reached. The sample sentences still work.',
      true
    );
  } finally {
    setBusy(false);
    typedNote();
  }
};

// One guard for everything that uses the scorer: while a language loads or a recording is read
// or scored (busy), nothing else starts; while the microphone records, only Stop is offered.
function setBusy(busy) {
  state.busy = busy;
  const held = busy || !!state.recorder;
  const editing = !el('typed').hidden;
  for (const id of ['langs', 'prev', 'next', 'write', 'typedtext', 'typedgo']) el(id).disabled = held;
  el('live').hidden = !current()?.example;
  el('live').disabled = held || editing;
  el('record').disabled =
    busy || editing || !navigator.mediaDevices?.getUserMedia || !window.MediaRecorder;
  el('filelabel').disabled = held || editing;
  el('measure').disabled = held;
  el('again').disabled = held || editing;
  el('switch').disabled = held;
  el('play').disabled = el('seek').disabled = !!state.recorder || state.requesting;
  showPicks();
}

// ---- real recordings for whoever would rather listen ----
const PICKS = [
  ['en-learner-1', 'Missing L'],
  ['zh-learner-1', 'Wrong tone'],
  ['en-learner-2', 'Wrong vowel'],
  ['es-native', 'Native Spanish'],
  ['ja-native', 'Native Japanese'],
];

function makePicks() {
  for (const [id, name] of PICKS) {
    const b = document.createElement('button');
    b.className = 'pick';
    b.dataset.id = id;
    b.innerHTML = '<svg viewBox="0 0 24 24"><path/></svg><span></span>';
    b.lastElementChild.textContent = name;
    b.onclick = () => listen(id);
    el('picks').lastElementChild.append(b);
  }
}

// Which recording is on the page, and whether it is playing. Out of the way while the visitor records.
function showPicks() {
  const recording = !!state.recorder || state.requesting;
  el('picks').style.visibility = recording ? 'hidden' : '';
  for (const b of el('picks').lastElementChild.children) {
    const here = view?.example?.id === b.dataset.id;
    b.disabled = state.busy || recording;
    b.setAttribute('aria-pressed', String(here));
    b.querySelector('path').setAttribute('d', here && source ? 'M6 4h4v16H6Zm8 0h4v16h-4Z' : 'M7 4v16l13-8Z');
  }
}

async function listen(id) {
  if (state.busy || state.recorder || state.requesting) return;
  if (source && view?.example?.id === id) return pause();
  pause();
  // here, since some browsers start sound only straight after a press
  context ||= new (window.AudioContext || window.webkitAudioContext)();
  context.resume();
  if (!el('typed').hidden) editSentence(false);
  const L = state.data.languages.find((x) => x.sentences.some((s) => s.example?.id === id));
  const k = L.sentences.findIndex((s) => s.example?.id === id);
  if (L.lang !== state.lang) await chooseLanguage(L.lang, k, false);
  else if (k !== state.sentence) changeSentence(k);
  await showExample();
  if (view?.example?.id !== id) {
    // another one was picked meanwhile, or this one did not load
    if (current().example?.id === id) status('The example could not be loaded. Please try again.');
    return;
  }
  if (!view.wordOnly && view.position >= view.duration) view.position = 0;
  play(false);
}

el('filelabel').onclick = () => el('file').click();

// Any audio the browser can decode -> mono 16 kHz Float32Array
async function decode(arrayBuffer) {
  const ctx = new OfflineAudioContext(1, 1, 16000);
  const audio = await ctx.decodeAudioData(arrayBuffer);
  // the mean of the channels, or the loudest one where they cancel out (a microphone wired upside down)
  const chans = Array.from({ length: audio.numberOfChannels }, (_, c) => audio.getChannelData(c));
  if (chans.length === 1) return chans[0].slice();
  const mean = new Float32Array(chans[0].length);
  for (const c of chans) for (let i = 0; i < c.length; i += 1) mean[i] += c[i] / chans.length;
  const power = (x) => {
    let s = 0;
    for (const v of x) s += v * v;
    return s;
  };
  const own = chans.map(power);
  const top = Math.max(...own);
  return power(mean) < (0.1 * top) / Math.max(1, chans.length / 2) ** 2 ? chans[own.indexOf(top)].slice() : mean;
}

// A recording or a file -> state.samples, then the score. A failure leaves the page as it was.
async function readAndScore(getBuffer) {
  setBusy(true);
  try {
    status('Scoring…');
    const samples = await decode(await getBuffer());
    if (!samples.length) throw new Error('empty recording');

    state.samples = samples;
    state.live = null;
    personal = null;
    el('switch').hidden = true;
    if (view && !view.example) showExample();
  } catch (e) {
    showExample();
    status('This recording could not be read. Please try again.');
    return;
  } finally {
    setBusy(false);
  }
  score();
}

// Navigation can happen while the browser's microphone prompt is open.
let mediaSession = 0;
function suspendMedia() {
  mediaSession++;
  pause();
  if (state.recorder?.state === 'recording') state.recorder.stop();
}
window.addEventListener('pagehide', suspendMedia);
window.addEventListener('message', (event) => {
  if (event.source === parent && event.origin === 'https://pronunciada.dev' && event.data === 'pause-demo') {
    suspendMedia();
  }
});

// A ring around the button that follows the voice, so that the visitor sees the microphone hears them.
function showLevel(stream) {
  let on = true;
  try {
    context ||= new (window.AudioContext || window.webkitAudioContext)();
    context.resume();
    const input = context.createMediaStreamSource(stream);
    const meter = context.createAnalyser();
    meter.fftSize = 512;
    input.connect(meter);
    const wave = new Float32Array(meter.fftSize);
    let level = 0;
    const tick = () => {
      if (!on) return;
      meter.getFloatTimeDomainData(wave);
      const loud = Math.sqrt(wave.reduce((s, v) => s + v * v, 0) / wave.length);
      level = Math.max(level * 0.88, Math.min(1, loud * 7));
      el('record').style.setProperty('--level', level.toFixed(3));
      requestAnimationFrame(tick);
    };
    tick();
    return () => {
      on = false;
      input.disconnect();
      el('record').style.removeProperty('--level');
    };
  } catch {
    return () => (on = false);
  }
}

async function recordClick() {
  const session = mediaSession;
  if (state.recorder) {
    if (state.recorder.state !== 'inactive') state.recorder.stop();
    return;
  }
  if (state.busy) return;
  showSentence();
  el('again').hidden = el('switch').hidden = true;
  // the scorer is fetched while the visitor reads
  fetchAhead();
  state.requesting = true;
  showPicks();
  let stream;
  setBusy(true);
  try {
    status('Allow the microphone to start.');
    stream = await navigator.mediaDevices.getUserMedia({
      audio: {echoCancellation: false, noiseSuppression: false, autoGainControl: true},
    });
  } catch (e) {
    state.requesting = false;
    setBusy(false);
    showExample();
    status('No microphone. Allow it in the browser, or open an audio file under More.');
    return;
  }
  state.requesting = false;
  if (session !== mediaSession) {
    stream.getTracks().forEach((t) => t.stop());
    setBusy(false);
    readyMessage();
    return;
  }
  const chunks = [];
  let rec,
    timer,
    limit = null;
  const stopLevel = showLevel(stream);
  function finishRecording() {
    stopLevel();
    clearTimeout(limit);
    clearInterval(timer);
    stream.getTracks().forEach((t) => t.stop());
    state.recorder = null;
    el('record').lastElementChild.textContent = 'Record again';
    el('record').classList.remove('rec');
  }
  try {
    rec = new MediaRecorder(stream);
    rec.onerror = () => {
      rec.onstop = null;
      finishRecording();
      setBusy(false);
      status('Recording stopped unexpectedly. Please try again.');
    };
    rec.ondataavailable = (e) => chunks.push(e.data);
    rec.onstop = () => {
      finishRecording();
      if (session !== mediaSession) {
        setBusy(false);
        readyMessage();
        return;
      }
      readAndScore(() => new Blob(chunks).arrayBuffer());
    };
    rec.start();
  } catch (e) {
    stream.getTracks().forEach((t) => t.stop());
    setBusy(false);
    status('This browser cannot record. Please use a file instead.');
    return;
  }
  state.recorder = rec;
  setBusy(false);
  limit = setTimeout(() => {
    if (state.recorder === rec && rec.state !== 'inactive') rec.stop();
  }, MAX_RECORD_MS);
  el('record').lastElementChild.textContent = 'Stop';
  el('record').classList.add('rec');
  const started = performance.now();
  const tick = () => {
    const seconds = Math.min(MAX_RECORD_MS, performance.now() - started) / 1000;
    status(seconds < 25 ? 'Press Stop when you have read it.' : `Stops in ${Math.ceil(30 - seconds)} seconds.`);
  };
  tick();
  timer = setInterval(tick, 250);
}
el('record').onclick = recordClick;

el('file').onchange = (e) => {
  const f = e.target.files[0];
  if (!f) return;
  if (state.busy || state.recorder || !el('typed').hidden) {
    e.target.value = ''; // ignored; the same file can be chosen again afterwards
    return;
  }
  e.target.value = '';
  readAndScore(() => f.arrayBuffer());
};

el('again').onclick = () => score();

function pct(p) {
  return Math.round(p * 100) + '%';
}

async function score() {
  if (state.busy || state.recorder || !state.samples) return;
  el('again').hidden = true;
  if (!(state.scorer && state.scorerLang === state.lang) && !(await prepare())) return;
  setBusy(true);
  try {
    await scoreNow();
  } catch (e) {
    status('Scoring failed. Please try again.');
  } finally {
    setBusy(false);
  }
}

// The scorer's notes in plain words
function notes(warnings) {
  const guessed = warnings.filter((w) => w.startsWith('oov:')).map((w) => w.slice(4));
  const skipped = warnings.filter((w) => /^(skipped|no_pron):/.test(w)).map((w) => w.replace(/^\w+:/, ''));
  const rest = warnings.filter((w) => !/^(oov|skipped|no_pron):/.test(w));
  const out = [];
  if (guessed.length) out.push(`Not in the dictionary, so its sounds are a guess: ${guessed.join(', ')}.`);
  if (skipped.length) out.push(`Not scored: ${skipped.join(', ')}.`);
  return out.concat(rest.map((w) => w + '.')).join(' ');
}

async function scoreNow() {
  const L = language();
  const s = current();
  status('Scoring…');
  await new Promise((r0) => setTimeout(r0, 0));
  const t = performance.now();
  const r = await state.scorer.score(state.samples, 16000, s.target, 0.5);
  const ms = performance.now() - t;
  if (r.error || !r.words?.length) {
    showExample();
    status(r.error || 'No words were heard. Please try again.');
    return;
  }
  const sec = state.samples.length / 16000;
  const missed = r.words.filter((w) => w.omitted).length;
  if (missed > r.words.length / 2) status('That did not sound like this sentence.');
  else status(
    `${sec.toFixed(1)} seconds of speech, scored in ${Math.round(ms)} ms.` +
      (r.warnings.length ? ' ' + notes(r.warnings) : '')
  );
  if (state.live) {
    const chosen = state.live;
    el('again').hidden = true;
    renderResult(r, state.samples, L.lang, chosen);
  } else {
    personal = {result: r, samples: state.samples, lang: L.lang};
    renderResult(r, state.samples, L.lang, null);
  }
  toResult();
}

// on a phone the result sits below the sentence
function toResult() {
  if (!matchMedia('(max-width:825px)').matches) return;
  el('result-title').focus({preventScroll: true});
  el('result').scrollIntoView({block: 'start'});
}

function renderResult(r, samples, lang, example) {
  pause();
  view = {r, samples, example, position: 0, duration: samples.length / 16000};
  const compare = el('switch');
  compare.hidden = !personal || !current().example;
  compare.textContent = example ? 'Back to yours' : 'See the example';
  el('result-title').textContent = example ? example.who : 'You';
  el('experts').hidden = !example?.marked;
  if (example) el('experts').href = 'https://pronunciada.dev/samples/#' + example.id;
  showPicks();
  el('analysis').hidden = el('total').hidden = el('words').hidden = false;
  el('sentence').hidden = true;
  el('seek').max = view.duration;
  el('sentprob').textContent = pct(r.prob);
  const sc = el('scores');
  sc.textContent = '';
  if (r.scores) {
    for (const [k, name] of [
      ['accuracy', 'Accuracy'],
      ['fluency', 'Fluency'],
      ['prosodic', 'Prosody'],
      ['total', 'Total'],
    ]) {
      const d = document.createElement('div');
      const b = document.createElement('b');
      b.textContent = (r.scores[k] * 10).toFixed(1);
      d.append(b, name);
      sc.appendChild(d);
    }
  }
  const words = el('words');
  words.textContent = '';
  let weakest = 0;
  r.words.forEach((w, k) => {
    if (w.prob < r.words[weakest].prob) weakest = k;
    const b = document.createElement('button');
    b.className = w.prob < 0.5 ? 'word low' : 'word';
    const t1 = document.createElement('b');
    t1.textContent = w.text;
    t1.lang = lang;
    const t2 = document.createElement('span');
    t2.textContent = pct(w.prob) + (w.omitted ? ' · not said' : '');
    b.append(t1, t2);
    b.setAttribute('aria-label', w.text + ', ' + t2.textContent + ', inspect sounds');
    b.onclick = () => {
      showWord(k);
      if (!w.omitted && w.end > w.start) play(true);
    };
    words.appendChild(b);
  });
  el('sounds').replaceChildren();
  el('tones').hidden = true;
  // the word to look at, if there is one
  if (r.words[weakest]?.prob < 0.5) showWord(weakest);
  else draw();
}

let personal, view, context, source, frame;
const canvas = el('wave').querySelector('canvas');

const examples = new Map(); // id -> promise of {result, samples}
function example({id}) {
  if (!examples.has(id)) {
    examples.set(
      id,
      Promise.all([
        fetch(`examples/${id}.json`).then((r) => r.json()),
        fetch(`examples/${id}.mp3`).then((r) => r.arrayBuffer()).then(decode),
      ])
        .then(([result, samples]) => ({result, samples}))
        .catch((e) => {
          examples.delete(id);
          throw e;
        })
    );
  }
  return examples.get(id);
}

el('switch').onclick = async () => {
  if (!personal) return;
  const index = view.index;
  if (view.example) renderResult(personal.result, personal.samples, personal.lang, null);
  else await showExample();
  if (view.r.words[index]) showWord(index);
};

// The plain sentence, for one nobody has read yet
function showSentence() {
  pause();
  view = null;
  el('experts').hidden = true;
  el('analysis').hidden = el('total').hidden = el('words').hidden = true;
  el('sentence').hidden = false;
  el('result-title').textContent = 'Read this aloud';
  showPicks();
}

async function showExample() {
  const chosen = current().example;
  if (!chosen) return showSentence();
  if (view?.example === chosen && view.saved) return;
  if (!view?.example || view.example !== chosen) showSentence();
  try {
    const saved = await example(chosen);
    if (current().example !== chosen || (personal && el('switch').hidden)) return;
    renderResult(saved.result, saved.samples, state.lang, chosen);
    view.saved = true;
  } catch {
    // the sentence stays, to be read
  }
}

function showWord(k) {
  if (view.wordOnly) {
    pause();
    view.position = 0;
    view.wordOnly = false;
  }
  view.index = k;
  const w = view.r.words[k];
  [...el('words').children].forEach((b, j) => b.setAttribute('aria-pressed', String(j === k)));
  const sounds = el('sounds');
  sounds.replaceChildren();
  for (const p of w.phones || []) {
    const cell = document.createElement('div');
    cell.className = p.prob < 0.5 ? 'sound low' : 'sound';
    const group = document.createElement('div');
    const ipa = document.createElement('b');
    ipa.textContent = p.ipa;
    const score = document.createElement('span');
    score.textContent = pct(p.prob);
    group.append(ipa, score);
    cell.append(group);
    sounds.append(cell);
  }
  const tones = (w.syllables || []).filter((q) => q.tone_expected && q.tone_prob != null);
  el('tones').hidden = !tones.length;
  el('tones').replaceChildren(
    ...tones.map((q) => {
      const cell = document.createElement('span');
      cell.className = q.tone_prob < 0.5 ? 'low' : '';
      const name = document.createElement('b');
      name.textContent = q.text;
      cell.append(name, ` tone ${q.tone_expected} `, pct(q.tone_prob));
      return cell;
    })
  );
  draw();
}

function draw() {
  if (!view) return;
  const {samples, duration, position} = view;
  const w = view.r.words[view.index] || {start: -1, end: -1};
  const width = canvas.clientWidth,
    height = canvas.clientHeight;
  if (!width) return;
  const cols = Math.floor(width / 4);
  if (view.peaks?.length !== cols) {
    const peaks = new Float32Array(cols);
    let max = 0;
    for (let i = 0; i < samples.length; i++) {
      const j = Math.floor((i * cols) / samples.length);
      peaks[j] = Math.max(peaks[j], Math.abs(samples[i]));
      max = Math.max(max, peaks[j]);
    }
    view.peaks = peaks.map((x) => Math.sqrt(x / (max || 1)));
  }
  const dpr = window.devicePixelRatio || 1;
  if (canvas.width !== Math.round(width * dpr)) canvas.width = Math.round(width * dpr);
  if (canvas.height !== Math.round(height * dpr)) canvas.height = Math.round(height * dpr);
  const ctx = canvas.getContext('2d');
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, width, height);
  ctx.lineCap = 'round';
  ctx.lineWidth = 2.3;
  view.peaks.forEach((a, i) => {
    const x = ((i + 0.5) * width) / cols,
      t = (x / width) * duration;
    const h = Math.max(0.35, a * (height / 2 - 2));
    ctx.strokeStyle = t < position ? '#101114' : t >= w.start && t <= w.end ? '#1d4ed8' : '#c9cbd1';
    ctx.beginPath();
    ctx.moveTo(x, height / 2 - h);
    ctx.lineTo(x, height / 2 + h);
    ctx.stroke();
  });
  [...el('words').children].forEach((b, j) => {
    const q = view.r.words[j];
    b.classList.toggle('on', !!source && position >= q.start && position < q.end);
  });
  el('seek').value = position;
  el('seek').setAttribute('aria-valuetext', position.toFixed(1) + ' of ' + duration.toFixed(1) + ' seconds');
}
new ResizeObserver(draw).observe(el('wave'));

function pause() {
  cancelAnimationFrame(frame);
  if (source) {
    source.onended = null;
    source.stop();
    source.disconnect();
    source = null;
  }
  showPicks();
  el('play').setAttribute('aria-label', 'Play recording');
  el('play').querySelector('path').setAttribute('d', 'M7 4v16l13-8Z');
}

async function play(wordOnly) {
  if (!view || state.recorder || state.requesting) return;
  pause();
  const session = mediaSession;
  const active = view;
  try {
    context ||= new (window.AudioContext || window.webkitAudioContext)();
    await context.resume();
    if (session !== mediaSession || view !== active || source || state.recorder || state.requesting) return;
    const w = view.r.words[view.index];
    const start = wordOnly
      ? Math.max(0, w.start - 0.06)
      : view.wordOnly || view.position >= view.duration
        ? 0
        : view.position;
    const end = wordOnly ? Math.min(view.duration, w.end + 0.095) : view.duration;
    view.wordOnly = wordOnly;
    if (!view.buffer) {
      view.buffer = context.createBuffer(1, view.samples.length, 16000);
      view.buffer.copyToChannel(view.samples, 0);
    }
    source = context.createBufferSource();
    source.buffer = view.buffer;
    source.connect(context.destination);
    const at = context.currentTime;
    source.onended = () => {
      pause();
      view.position = 0;
      draw();
    };
    source.start(0, start, end - start);
    showPicks();
    el('play').setAttribute('aria-label', 'Pause recording');
    el('play').querySelector('path').setAttribute('d', 'M5 4h5v16H5Zm9 0h5v16h-5Z');
    const tick = () => {
      view.position = Math.min(end, start + context.currentTime - at);
      draw();
      frame = requestAnimationFrame(tick);
    };
    tick();
  } catch {
    pause();
    status('The recording could not be played. Check your sound output.');
  }
}
el('play').onclick = () => (source ? pause() : play(false));
let resumeAfterSeek = false;
el('seek').onpointerdown = () => {
  resumeAfterSeek = !!source;
  pause();
};
el('seek').onpointercancel = () => {
  resumeAfterSeek = false;
};
el('seek').onchange = () => {
  if (resumeAfterSeek) play(false);
  resumeAfterSeek = false;
};
el('seek').oninput = () => {
  resumeAfterSeek ||= !!source;
  pause();
  view.position = Number(el('seek').value);
  view.wordOnly = false;
  draw();
};
start().catch(() => status('Could not load the sentences. Reload to try again.'));

// ---- "measure this device"

function readWave(bytes) {
  const v = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  let i = 12,
    bits = 16,
    format = 1;
  while (i + 8 <= bytes.length) {
    const id = String.fromCharCode(bytes[i], bytes[i + 1], bytes[i + 2], bytes[i + 3]);
    const len = v.getUint32(i + 4, true);
    if (id === 'fmt ') {
      format = v.getUint16(i + 8, true);
      bits = v.getUint16(i + 22, true);
    } else if (id === 'data') {
      const n = Math.floor(Math.min(len, bytes.length - i - 8) / (bits / 8));
      const out = new Float32Array(n);
      for (let k = 0; k < n; k++) {
        out[k] = format === 3 ? v.getFloat32(i + 8 + 4 * k, true) : v.getInt16(i + 8 + 2 * k, true) / 32768;
      }
      return out;
    }
    i += 8 + len + (len & 1);
  }
  throw new Error('not a WAVE file');
}

el('measure').onclick = async () => {
  if (state.busy || state.recorder) return;
  if (state.scorerLang !== state.lang && !(await prepare())) return;
  setBusy(true);
  try {
    const lang = state.lang;
    el('facts').hidden = true;
    if (!state.scorer || state.scorerLang !== lang) throw new Error('the model is not loaded');
    const wav = readWave(new Uint8Array(await (await fetch(`samples/${lang}.wav`)).arrayBuffer()));
    const target = await (await fetch(`samples/${lang}.target.json`)).text();
    el('benchStatus').textContent = 'Warming up…';
    await new Promise((r) => setTimeout(r, 30));
    await state.scorer.score(wav, 16000, target, 0.5); // warm-up
    const times = [];
    for (let k = 0; k < 5; k++) {
      const t = performance.now();
      const r = await state.scorer.score(wav, 16000, target, 0.5);
      times.push(performance.now() - t);
      if (r.error) throw new Error(r.error);
      el('benchStatus').textContent = `Measuring… ${k + 1} of 5`;
      await new Promise((r2) => setTimeout(r2, 0));
    }
    times.sort((a, b) => a - b);
    const med = times[2];
    const sec = wav.length / 16000;
    const facts = [
      [
        'Time to score it',
        `${Math.round(med)} ms (median of 5; fastest ${Math.round(times[0])}, slowest ${Math.round(times[4])})`,
      ],
      ['Recording', `${sec.toFixed(1)} s, ${language().name}`],
      ['Faster than real time', ((sec * 1000) / med).toFixed(1) + ' ×'],
      ['Loading the model', state.loadMs ? Math.round(state.loadMs) + ' ms' : 'n/a'],
      ['Speech model', state.threads > 1 ? `${state.threads} threads` : 'one thread'],
      [
        'Memory used by the page',
        mb(Module.HEAPU8.buffer.byteLength) + (state.session ? " plus the speech model's runtime" : ''),
      ],
      [
        'Device memory',
        navigator.deviceMemory
          ? `${navigator.deviceMemory} GB (as the browser reports it)`
          : 'not reported by this browser',
      ],
      [
        'Processor threads',
        navigator.hardwareConcurrency ? String(navigator.hardwareConcurrency) : 'not reported',
      ],
      ['Browser', navigator.userAgent],
    ];
    const dl = el('facts');
    dl.textContent = '';
    for (const [k, v] of facts) {
      const dt = document.createElement('dt');
      dt.textContent = k;
      const dd = document.createElement('dd');
      dd.textContent = v;
      dl.append(dt, dd);
    }
    dl.hidden = false;
    el('benchStatus').textContent = 'Complete';
  } catch (e) {
    el('benchStatus').textContent = 'Could not measure. Please try again.';
  } finally {
    setBusy(false);
  }
};
