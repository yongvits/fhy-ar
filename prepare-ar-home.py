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
#kiosk-allow {position:fixed; inset:0; z-index:20; display:grid; place-content:center; justify-items:center; gap:12px; padding:28px; text-align:center; background:#08090b; color:#f1f3f5; font:16px system-ui,sans-serif;}
#kiosk-allow p {margin:0; max-width:28ch; color:#d5dbe0;}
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
    html.classList.remove('fhy-live'); message.textContent = text;
    retry.textContent = label; reload = refresh; layer.hidden = false;
  };
  function run() {
    if (!ready || inFlight || document.hidden) return;
    inFlight = true; started = true; resume = false; hide(); start.click();
  }
  function onState() {
    const text = state.textContent.trim();
    if (/^(Searching|CAMERA)/.test(text)) {
      inFlight = false; html.classList.add('fhy-live'); hide(); return;
    }
    if (/^AR paused/.test(text)) {
      inFlight = false; resume = true; html.classList.remove('fhy-live');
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
  window.addEventListener('fhy-session-ready', () => { ready = true; if (!started) run(); });
  document.addEventListener('visibilitychange', () => { if (!document.hidden && (!started || resume)) run(); });
  window.addEventListener('pageshow', e => { if (e.persisted) location.reload(); });
  retry.addEventListener('click', () => { if (reload) location.reload(); else run(); });
})();
"""

s = page.read_text()
s = one(s, "<html>", '<html lang="en" class="fhy-kiosk">')
s = one(s, "</title>", '</title><link rel="stylesheet" href="ar-home.css?v=1"><link rel="stylesheet" href="ar-capture.css?v=4">')
s = one(s, '<div id="view"></div>', '<div id="view" data-fit="cover" aria-label="FHY AR"></div>')
s = one(s, '<script type="module" src="fhy-motion-viewer.js?v=0.22"></script>',
        '<div id="kiosk-allow" role="region" aria-label="Enable AR camera" hidden><p id="kiosk-note"></p><button id="kiosk-start" type="button">Enable AR camera</button></div>'
        '<script src="ar-home.js?v=2"></script><script src="ar-capture.js?v=4"></script><script type="module" src="fhy-motion-viewer.js?v=0.22-ar3"></script>')
v = viewer.read_text()
v = one(v, "./web-ar-session.js?v=0.19", "./web-ar-session.js?v=0.19-ar2")
v = one(v, "$('startAR').onclick=()=>ar.start('camera');", "$('startAR').onclick=()=>ar.start('camera');"
        "if(document.documentElement.classList.contains('fhy-kiosk'))window.dispatchEvent(new Event('fhy-session-ready'));")
w = session.read_text()
w = one(w, "s=Math.min(this.host.clientWidth/fw,this.host.clientHeight/fh)",
        "s=(this.host.dataset.fit==='cover'?Math.max:Math.min)(this.host.clientWidth/fw,this.host.clientHeight/fh)")
v = one(v, "renderer.render(world,camera);trackingOverlay.draw(ar)",
        "renderer.render(world,camera);if(window.fhyCapture)window.fhyCapture.frame(ar,renderer,now);window.fhyFps?.measure(ar,now);trackingOverlay.draw(ar)")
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
