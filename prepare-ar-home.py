"""Make the public entry point camera-only; leave fhy-motion.html unchanged."""
from pathlib import Path
import sys

root = Path(sys.argv[1])
page = root / "index.html"
viewer = root / "fhy-motion-viewer.js"
session = root / "web-ar-session.js"

def one(text, old, new):
    if text.count(old) != 1:
        raise RuntimeError(f"Expected one insertion marker: {old}")
    return text.replace(old, new, 1)

css = """
html.fhy-kiosk,html.fhy-kiosk body {margin:0; padding:0; width:100%; height:100%; overflow:hidden; background:#08090b;}
html.fhy-kiosk header,html.fhy-kiosk footer {display:none !important;}
html.fhy-kiosk #view {position:fixed!important; inset:0!important; width:100vw!important; height:100vh!important; height:100dvh!important; min-height:0!important; overflow:hidden;}
html.fhy-kiosk:not(.fhy-live) #view {visibility:hidden;}
#kiosk-allow[hidden] {display:none!important;}
#kiosk-allow {position:fixed; inset:0; z-index:20; display:grid; place-content:center; justify-items:center; gap:12px; padding:28px; text-align:center; background:radial-gradient(ellipse at 50% 35%,#39232d,#17151e 68%); color:#f6eee3; font:16px system-ui,sans-serif;}
#kiosk-allow .fhy-guide-title {margin:0; font:700 clamp(23px,5vw,34px) system-ui,sans-serif; letter-spacing:.08em;}
#kiosk-allow .fhy-guide-image {display:block; max-width:min(44vw,180px); width:auto; max-height:34vh; max-height:34dvh; border-radius:8px; box-shadow:0 8px 24px #0007; object-fit:contain;}
#kiosk-allow p {margin:0; max-width:32ch; color:#f2e8df;}
#kiosk-allow #kiosk-tip {font-size:13px; color:#cfc4ce;}
#kiosk-allow button {font:600 16px system-ui,sans-serif; min-height:48px; padding:12px 18px; border:0; border-radius:10px; color:#101619; background:#d8eece;}
"""
script = """
(() => {
  const html = document.documentElement;
  const state = document.getElementById('arStatus');
  const load = document.getElementById('status');
  const start = document.getElementById('startAR');
  const layer = document.getElementById('kiosk-allow');
  const message = document.getElementById('kiosk-note');
  const retry = document.getElementById('kiosk-start');
  let ready = false, inFlight = false, started = false, resume = false, reload = false;
  const hide = () => { layer.hidden = true; };
  const open = (text, label, refresh) => {
    html.classList.remove('fhy-live','fhy-camera-ready'); message.textContent = text;
    retry.textContent = label; retry.hidden = false; reload = refresh; layer.hidden = false;
  };
  function run() {
    if (!ready || inFlight || document.hidden) return;
    inFlight = true; started = true; resume = false;
    html.classList.remove('fhy-camera-ready','fhy-live');
    message.textContent = 'Starting camera…'; retry.hidden = true; layer.hidden = false;
    start.click();
  }
  function onState() {
    const text = state.textContent.trim();
    if (/^(Searching|CAMERA)/.test(text)) {
      inFlight = false; html.classList.add('fhy-live');
      if (html.classList.contains('fhy-camera-ready')) hide();
      return;
    }
    if (/^AR paused/.test(text)) {
      inFlight = false; resume = true; html.classList.remove('fhy-live','fhy-camera-ready');
      if (!document.hidden) run(); return;
    }
    if (/permission denied/i.test(text)) {
      inFlight = false;
      open('Allow camera access for this site in Safari, then try again.', 'Enable AR camera', false); return;
    }
    if (/^Tracker error|initialization timed out|Target image could not load|Worker failed/i.test(text)) {
      inFlight = false; open('Could not load AR.', 'Reload', true); return;
    }
    if (/Camera is unavailable|requires HTTPS|not supported|not found|could not start|not readable|not allowed/i.test(text)) {
      inFlight = false; open('Open this page in Safari and allow camera access.', 'Try camera again', false); return;
    }
    if (inFlight && text && !/^(Preparing|Target ready|TraceAR unavailable)/.test(text)) {
      inFlight = false; open('Could not open the camera.', 'Try camera again', false);
    }
  }
  new MutationObserver(onState).observe(state, {childList:true, characterData:true, subtree:true});
  new MutationObserver(() => {
    if (/^Could not load FHY/.test(load.textContent)) open('Could not load AR.', 'Reload', true);
  }).observe(load, {childList:true, characterData:true, subtree:true});
  window.addEventListener('fhy-camera-frame', () => {
    html.classList.add('fhy-camera-ready');
    if (html.classList.contains('fhy-live')) hide();
  });
  window.addEventListener('fhy-session-ready', () => { ready = true; if (!started) run(); });
  document.addEventListener('visibilitychange', () => { if (!document.hidden && (!started || resume)) run(); });
  window.addEventListener('pageshow', e => { if (e.persisted) location.reload(); });
  retry.addEventListener('click', () => { if (reload) location.reload(); else run(); });
})();
"""

s = page.read_text()
s = one(s, "<html>", '<html lang="en" class="fhy-kiosk">')
s = one(s, "</title>", '</title><style>' + css + '</style><link rel="stylesheet" href="ar-capture.css?v=5">')
s = one(s, '<div id="view"></div>', '<div id="view" data-fit="cover" aria-label="FHY AR"></div>')
s = one(s, '<script type="module" src="fhy-motion-viewer.js?v=0.22"></script>',
        '<section id="kiosk-allow" role="region" aria-label="Getting ready for AR">'
        '<h1 class="fhy-guide-title">FHY AR</h1>'
        '<img class="fhy-guide-image" alt="FHY Circus image target card" src="data:image/webp;base64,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">'
        '<p id="kiosk-note" role="status">Loading AR…</p>'
        '<p id="kiosk-tip">Point your camera at this card once it opens.</p>'
        '<button id="kiosk-start" type="button" hidden>Enable AR camera</button></section>'
        '<script src="ar-home.js?v=3"></script><script src="ar-capture.js?v=5"></script><script type="module" src="fhy-motion-viewer.js?v=0.22-ar4"></script>')
v = viewer.read_text()
v = one(v, "./web-ar-session.js?v=0.19", "./web-ar-session.js?v=0.19-ar2")
v = one(v, "$('startAR').onclick=()=>ar.start('camera');", "$('startAR').onclick=()=>ar.start('camera');"
        "if(document.documentElement.classList.contains('fhy-kiosk'))window.dispatchEvent(new Event('fhy-session-ready'));")
w = session.read_text()
w = one(w, "s=Math.min(this.host.clientWidth/fw,this.host.clientHeight/fh)",
        "s=(this.host.dataset.fit==='cover'?Math.max:Math.min)(this.host.clientWidth/fw,this.host.clientHeight/fh)")
v = one(v, "renderer.render(world,camera);trackingOverlay.draw(ar)",
        "renderer.render(world,camera);if(ar.active&&ar.mode==='camera'&&(ar.frameLock?ar.fhyHasCameraFrame:ar.video?.readyState>=2)&&document.documentElement.classList.contains('fhy-kiosk')&&!document.documentElement.classList.contains('fhy-camera-ready'))window.dispatchEvent(new Event('fhy-camera-frame'));if(window.fhyCapture)window.fhyCapture.frame(ar,renderer,now);window.fhyFps?.measure(ar,now);trackingOverlay.draw(ar)")
w = one(w, 'this.bc.drawImage(c,0,0)', 'this.bc.drawImage(c,0,0);this.fhyHasCameraFrame=true')
w = one(w, 'this.mode=mode;this.active=true;', 'this.mode=mode;this.fhyHasCameraFrame=false;this.active=true;')
# Fast test is available only on the public kiosk with ?fps=60.
w = one(w, "frameRate:{ideal:30,max:30}", "frameRate:window.fhyFps?{ideal:60,max:60}:{ideal:30,max:30}")
w = one(w, "now-(this.lastCapture??-Infinity)<33", "now-(this.lastCapture??-Infinity)<(window.fhyFps?15:33)")
w = one(w, "if(accepted){this.lastFrameTime=r.time;", "if(accepted){window.fhyFps?.pose();this.lastFrameTime=r.time;")
page.write_text(s)
viewer.write_text(v)
session.write_text(w)
(root / "ar-home.css").write_text(css)
(root / "ar-home.js").write_text(script)

for capture in ("ar-capture.js", "ar-capture.css"):
    (root / capture).write_bytes(Path(__file__).with_name(capture).read_bytes())
