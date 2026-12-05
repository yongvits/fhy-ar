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
        '<img class="fhy-guide-image" alt="F.H.Y. GANG preview card" src="data:image/webp;base64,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">'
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

# Release verified from the approved CircuStar upload. The base archive and the
# original single-card pages continue to build as before.
import hashlib
import runpy
import zipfile
bundle=Path(__file__).with_name("CircuStar-Series-3.zip")
if hashlib.sha256(bundle.read_bytes()).hexdigest()!="df50db61e39bfc5445fefd2412670dcc02e86cc8db6f40b5e9db5fc600f48722":
    raise RuntimeError("CircuStar Series package checksum mismatch")
with zipfile.ZipFile(bundle) as release:
    for entry in release.infolist():
        (root / entry.filename).resolve().relative_to(root.resolve())
    release.extractall(root)
extension=root/"apply-series.py"
runpy.run_path(str(extension),run_name="__main__")
extension.unlink()

# Keep the two newer certificates inside the cabinet, without touching FHY.
(root / 'certificate-peek.js').write_text("import {Vector3} from './vendor/three.js';\n\n// Preserve the FHY plaque's angle and size, but nest it in the actual\n// Onimaru/KRATIB cutout. Matching local Spark coordinates alone placed it\n// under the printed card once the target was fitted to its inner bounds.\nexport function recessCertificate(root,interior,plaque){\n if(!plaque?.parent)throw Error('Missing certificate');\n const source=plaque.parent;\n const seat=source.clone(false);seat.name='Recessed certificate';\n interior.add(seat);seat.add(plaque);\n seat.updateWorldMatrix(true,false);\n plaque.position.copy(seat.worldToLocal(root.localToWorld(new Vector3(-.068,-.179,-.145))));\n plaque.visible=false;\n const eye=new Vector3();\n return (camera,depthScale=1)=>{\n  if(!camera){plaque.visible=false;return false;}\n  camera.getWorldPosition(eye);root.worldToLocal(eye);\n  const z=eye.z*depthScale;\n  const angle=Math.atan2(eye.y,Math.hypot(eye.x,z))*180/Math.PI;\n  plaque.visible=z>0&&angle>=(plaque.visible?13:18);\n  return plaque.visible;\n };\n}\n")
# Runs after the approved three-card bundle. No asset changes.
def apply_certificate_peek(root):
    def edit(path, pairs):
        file = root / path
        content = file.read_text()
        for before, after in pairs:
            if content.count(before) != 1:
                raise RuntimeError("Unexpected certificate patch site in " + path)
            content = content.replace(before, after, 1)
        file.write_text(content)
    import_line = "import {recessCertificate} from './certificate-peek.js?v=1';\n"
    for path, clue in (
        ("series-scene.js", " root.updateMatrixWorld(true);createFrameMask(root,inner,masks);"),
        ("series-kratib.js", " root.updateMatrixWorld(true);createFrameMask(root,inner,masks);"),
    ):
        where = (
            clue if path == "series-scene.js" else
            " const top=makeCircusSigns(signs,atlas,spec);"
        )
        if path == "series-scene.js":
            edit(path, [
                ("import * as T", import_line+"import * as T"),
                (where, " const updateCertificate=recessCertificate(root,inner,root.getObjectByName('certificate'));\n"+where),
                ("return {root,update(dt){", "return {root,update(dt,camera,depthScale){updateCertificate(camera,depthScale);"),
            ])
        else:
            edit(path, [
                ("import * as T", import_line+"import * as T"),
                (clue, ""),
                (where, " const updateCertificate=recessCertificate(root,inner,root.getObjectByName('certificate'));\n root.updateMatrixWorld(true);createFrameMask(root,inner,masks);\n"+where),
                ("return {root,update(dt){", "return {root,update(dt,camera,depthScale){updateCertificate(camera,depthScale);"),
            ])
    edit("series-viewer.js", [
        ("./series-scene.js?v=2", "./series-scene.js?v=3"),
        ("./series-kratib.js?v=1", "./series-kratib.js?v=2"),
        ("activeScene.update(dt)", "activeScene.update(dt,camera,(ar?.active&&ar.mode==='camera') ? .45 : 1)"),
    ])
    edit("index.html", [("series-viewer.js?v=2", "series-viewer.js?v=3")])

apply_certificate_peek(root)

# Place certificates beside the feet, then composite Onimaru behind the
# front artwork but in front of every interior backdrop layer.
def apply_feet_layout(root):
    def change(file, before, after):
        p = root / file
        s = p.read_text()
        if s.count(before) != 1:
            raise RuntimeError("Unexpected foot-clearance patch in " + file)
        p.write_text(s.replace(before, after, 1))

    change("certificate-peek.js",
        " plaque.position.copy(seat.worldToLocal(root.localToWorld(new Vector3(-.068,-.179,-.145))));",
        " plaque.position.copy(seat.worldToLocal(root.localToWorld(new Vector3(-.098,-.197,-.100))));\n plaque.scale.multiplyScalar(.66);")
    change("series-scene.js", "m.material=new T.MeshBasicMaterial({map:old.map,color:old.color||0xffffff,side:T.DoubleSide,depthWrite:true,name:'Bake.003'});",
        "m.material=new T.MeshBasicMaterial({map:old.map,color:old.color||0xffffff,side:T.DoubleSide,transparent:true,opacity:1,forceSinglePass:true,depthTest:true,depthWrite:true,name:'Bake.003'});\n   m.renderOrder=90;m.userData.fhyForeground=true;")
    change("series-scene.js", "./certificate-peek.js?v=1", "./certificate-peek.js?v=2")
    change("series-kratib.js", "./certificate-peek.js?v=1", "./certificate-peek.js?v=2")
    change("series-viewer.js", "./series-scene.js?v=3", "./series-scene.js?v=4")
    change("series-viewer.js", "./series-kratib.js?v=2", "./series-kratib.js?v=3")
    change("index.html", "series-viewer.js?v=3", "series-viewer.js?v=4")

apply_feet_layout(root)

# Lift the FHY certificate without changing the other cards or owner names.
(root / 'fhy-certificate-position.js').write_text("import {Vector3,EqualStencilFunc,KeepStencilOp} from './vendor/three.js';\n\n// Keep the original inscription, attitude and AR scene assets. Seat the\n// plaque higher up beside the feet, behind the front artwork and inside\n// the opening used by the FHY figure.\nexport function liftFhyCertificate(root,model){\n const board=root.getObjectByName('certificate');\n if(!board?.parent)throw Error('FHY certificate mesh missing');\n board.position.copy(board.parent.worldToLocal(root.localToWorld(new Vector3(-.086,-.163,-.103))));\n board.scale.multiplyScalar(.82);\n let clip;\n model.traverse(o=>{if(!clip&&o.userData.frameClip)clip=o.userData.frameClip;});\n if(!clip)throw Error('FHY cabinet aperture missing');\n board.userData.frameClip=clip;\n const mats=Array.isArray(board.material)?board.material:[board.material];\n for(const mat of mats)Object.assign(mat,{\n  stencilWrite:clip.enabled,stencilRef:1,stencilFunc:EqualStencilFunc,\n  stencilFail:KeepStencilOp,stencilZFail:KeepStencilOp,stencilZPass:KeepStencilOp\n });\n board.visible=false;\n const eye=new Vector3();\n return (camera,depthScale=1)=>{\n  camera.getWorldPosition(eye);root.worldToLocal(eye);\n  const z=eye.z*depthScale, angle=Math.atan2(eye.y,Math.hypot(eye.x,z))*180/Math.PI;\n  board.visible=z>0&&angle>=(board.visible?10:15);\n  for(const mat of mats)mat.stencilWrite=clip.enabled;\n  return board.visible;\n };\n}\n")
def apply_fhy_certificate_lift(root):
    for name in ("series-viewer.js","fhy-motion-viewer.js"):
        file = root / name
        src = file.read_text()
        def once(a,b):
            nonlocal src
            if src.count(a) != 1:
                raise RuntimeError("Unexpected FHY certificate source in " + name)
            src = src.replace(a,b,1)
        once("import * as T", "import {liftFhyCertificate} from './fhy-certificate-position.js?v=1';\nimport * as T")
        once("applyFhyReferenceMaterial(model,reference);","applyFhyReferenceMaterial(model,reference);\nconst updateFhyCertificate=liftFhyCertificate(root,model);")
        once("renderer.render(world,camera);","updateFhyCertificate(camera,(ar?.active&&ar.mode==='camera') ? .45 : 1);renderer.render(world,camera);")
        file.write_text(src)
    for page,a,b in (
        ("index.html","series-viewer.js?v=4","series-viewer.js?v=5"),
        ("fhy-solo.html","fhy-motion-viewer.js?v=0.22-ar4","fhy-motion-viewer.js?v=0.22-ar5"),
        ("fhy-motion.html","fhy-motion-viewer.js?v=0.22","fhy-motion-viewer.js?v=0.22-cert"),
    ):
        file=root/page
        html=file.read_text()
        if html.count(a)!=1:
            raise RuntimeError("Unexpected FHY page entry point: " + page)
        file.write_text(html.replace(a,b,1))

apply_fhy_certificate_lift(root)

# Start permission negotiation before loading the scenes.
(root / 'fast-camera-home.js').write_text("(() => {\n const html=document.documentElement, el=id=>document.getElementById(id);\n if(!html.classList.contains('fhy-kiosk'))return;\n const note=el('kiosk-note'),retry=el('kiosk-start'),layer=el('kiosk-allow'),start=el('startAR');\n const cards=['fhy','onimaro','kratib'].map(id=>el('series-'+id)).filter(Boolean);\n const opened=performance.now();\n let gallery, frame=0, stream, pending, requestedAt=0, generation=0, timer, reload=false, ready=false, running=false, live=false, failed=false;\n function rotate(){\n  if(cards.length>1&&!gallery)gallery=setInterval(()=>{frame=(frame+1)%cards.length;cards.forEach((c,i)=>c.hidden=i!==frame);},380);\n }\n function ui(text,button,hard=false){note.textContent=text;retry.hidden=!button;retry.textContent=button||'Enable camera';layer.hidden=false;reload=hard;rotate();}\n const stop=s=>s?.getTracks().forEach(t=>t.stop());\n const usable=s=>s?.getVideoTracks().some(t=>t.readyState==='live');\n const config=()=>({video:{facingMode:{ideal:'environment'},width:{ideal:1280},height:{ideal:720},frameRate:new URLSearchParams(location.search).get('fps')==='60'?{ideal:60,max:60}:{ideal:30,max:30}},audio:false});\n window.circusCameraWarmup={take(){if(!usable(stream))return null;const s=stream;stream=null;return s;}};\n function failCamera(e){\n  clearTimeout(timer);running=false;failed=true;\n  const denied=e?.name==='NotAllowedError'||e?.name==='SecurityError';\n  ui(denied?'Allow camera access in Safari, then tap Enable camera.':'Camera unavailable. Open this link in Safari or try again.',denied?'Enable camera':'Try camera again');\n }\n function failAR(){\n  clearTimeout(timer);stop(stream);stream=null;generation++;pending=null;running=false;\n  ui('AR could not load. Tap to reload.','Reload',true);\n }\n function run(){\n  if(!ready||running||live||reload||document.hidden||!usable(stream))return;\n  const remaining=850-(performance.now()-opened);\n  if(remaining>10){clearTimeout(timer);timer=setTimeout(run,remaining);return;}\n  running=true;html.classList.remove('fhy-camera-ready','fhy-live');\n  ui('Starting camera…',null);\n  timer=setTimeout(()=>{if(!live)ui('No camera image yet. Tap to restart AR.','Reload',true);},14000);\n  start.click();\n }\n function ask(manual=false){\n  if(reload||running||live||document.hidden)return;\n  if(usable(stream)){run();return;}\n  if(pending&&(!manual||performance.now()-requestedAt<1600))return;\n  if(!window.isSecureContext||!navigator.mediaDevices?.getUserMedia){failCamera();return;}\n  const token=++generation;requestedAt=performance.now();failed=false;\n  ui('Allow camera access if Safari asks.','Enable camera');\n  try{pending=navigator.mediaDevices.getUserMedia(config());}catch(e){pending=null;failCamera(e);return;}\n  pending.then(s=>{\n   if(token!==generation){stop(s);return;}\n   pending=null;\n   if(!usable(s)){stop(s);failCamera();return;}\n   stream=s;ui('Camera allowed. Loading AR…',null);run();\n  },e=>{if(token===generation){pending=null;failCamera(e);}});\n }\n new MutationObserver(()=>{\n  const message=el('arStatus').textContent.trim();\n  if(/^(Searching|CAMERA)/.test(message)){html.classList.add('fhy-live');if(!live)ui('Waiting for the camera image…',null);}\n  else if(/^AR paused/.test(message)){\n   live=false;running=false;failed=true;clearTimeout(timer);html.classList.remove('fhy-live','fhy-camera-ready');\n   ui('Camera paused.','Enable camera');\n  }else if(/Tracker error|initialization timed out|Target image could not load|Worker failed/i.test(message))failAR();\n  else if(/permission denied|not allowed|not readable|camera is unavailable|requires HTTPS|could not start|not found|camera timed out/i.test(message))\n   failCamera(/permission denied|not allowed/i.test(message)?{name:'NotAllowedError'}:null);\n  else if(running&&!live&&message&&!/^(Preparing|Target ready|TraceAR unavailable|Starting camera)/.test(message))failAR();\n }).observe(el('arStatus'),{childList:true,characterData:true,subtree:true});\n new MutationObserver(()=>{if(/^Could not load FHY/.test(el('status').textContent))failAR();}).observe(el('status'),{childList:true,characterData:true,subtree:true});\n const watchdog=setTimeout(()=>{if(!ready)failAR();},25000);\n window.addEventListener('fhy-session-ready',()=>{ready=true;clearTimeout(watchdog);run();});\n window.addEventListener('fhy-camera-frame',()=>{\n  clearTimeout(timer);live=true;html.classList.add('fhy-camera-ready','fhy-live');layer.hidden=true;\n  clearInterval(gallery);gallery=0;\n });\n window.addEventListener('pagehide',()=>{generation++;stop(stream);stream=null;clearTimeout(timer);});\n window.addEventListener('pageshow',e=>{if(e.persisted)location.reload();});\n document.addEventListener('visibilitychange',()=>{if(!document.hidden&&!live){if(usable(stream))run();else if(!failed)ask();}});\n retry.addEventListener('click',()=>{if(reload)location.reload();else ask(true);});\n ask();\n})();\n")
def apply_fast_camera(root):
    def edit(path,a,b):
        f=root/path
        s=f.read_text()
        if s.count(a)!=1:
            raise RuntimeError("Unexpected camera entry point in " + path)
        f.write_text(s.replace(a,b,1))
    for path in ("series-session.js","web-ar-session.js"):
        edit(path,"const stream=await navigator.mediaDevices.getUserMedia(",
             "const stream=window.circusCameraWarmup?.take() || await navigator.mediaDevices.getUserMedia(")
    edit("series-viewer.js","./series-session.js?v=2","./series-session.js?v=3")
    edit("fhy-motion-viewer.js","./web-ar-session.js?v=0.19-ar2","./web-ar-session.js?v=0.19-fastcam")
    for path,home,viewer,next_viewer in (
        ("index.html","series-home.js?v=2","series-viewer.js?v=5","series-viewer.js?v=6"),
        ("fhy-solo.html","ar-home.js?v=3","fhy-motion-viewer.js?v=0.22-ar5","fhy-motion-viewer.js?v=0.22-ar6"),
    ):
        edit(path,home,"fast-camera-home.js?v=1")
        edit(path,viewer,next_viewer)
        edit(path,'id="kiosk-start" type="button" hidden','id="kiosk-start" type="button"')
    edit("fhy-motion.html","fhy-motion-viewer.js?v=0.22-cert","fhy-motion-viewer.js?v=0.22-fastcam")
apply_fast_camera(root)

# Prevent an out-of-scope certificate callback from aborting the render loop.
# Present the first real background frame without waiting for the tracker.
def fix_camera_frame_delivery(root):
    def edit(path, pairs):
        f = root / path
        s = f.read_text()
        for before, after in pairs:
            if s.count(before) != 1:
                raise RuntimeError("Unexpected frame-start hook in " + path)
            s = s.replace(before, after, 1)
        f.write_text(s)
    for path,old,new in (
        ("series-viewer.js","./series-session.js?v=3","./series-session.js?v=4"),
        ("fhy-motion-viewer.js","./web-ar-session.js?v=0.19-fastcam","./web-ar-session.js?v=0.19-firstframe"),
    ):
        edit(path, [
            ("const $=id=>", "let updateFhyCertificate;\nconst $=id=>"),
            ("const updateFhyCertificate=liftFhyCertificate(root,model);",
             "try{updateFhyCertificate=liftFhyCertificate(root,model);}catch(error){console.warn('FHY certificate unavailable',error);}"),
            ("updateFhyCertificate(camera,", "updateFhyCertificate?.(camera,"),
            (old,new),
        ])
    for path in ("series-session.js","web-ar-session.js"):
        edit(path, [
            ("this.cc.drawImage(this.snapshot,0,0,c.width,c.height);",
             "this.cc.drawImage(this.snapshot,0,0,c.width,c.height);\n if(!this.fhyHasCameraFrame){this.presentFrame();if(document.documentElement.classList.contains('fhy-kiosk'))window.dispatchEvent(new Event('fhy-camera-frame'));}"),
        ])
    for page,old,new in (
        ("index.html","series-viewer.js?v=6","series-viewer.js?v=7"),
        ("fhy-solo.html","fhy-motion-viewer.js?v=0.22-ar6","fhy-motion-viewer.js?v=0.22-ar7"),
        ("fhy-motion.html","fhy-motion-viewer.js?v=0.22-fastcam","fhy-motion-viewer.js?v=0.22-firstframe"),
    ):
        edit(page,[(old,new)])
fix_camera_frame_delivery(root)

# Restore visible eye closure using the authored weight curve on the actual eye geometry.
(root / 'kratib-eyelids.js').write_text("import * as T from './vendor/three.js';\n\nconst EYES=[{x:-.367,y:.851,half:.112},{x:-.642,y:.835,half:.111}];\nconst PUPIL_ISLAND_SEEDS=[0,1,2,3,4,15,19,20,21,22,32,33];\nfunction pupilIndices(mesh){\n const n=mesh.geometry.attributes.position.count;\n const adjacency=Array.from({length:n},()=>[]);\n const indices=mesh.geometry.index;\n for(let i=0;i<indices.count;i+=3){\n  const a=indices.getX(i),b=indices.getX(i+1),c=indices.getX(i+2);\n  adjacency[a].push(b,c);adjacency[b].push(a,c);adjacency[c].push(a,b);\n }\n const todo=PUPIL_ISLAND_SEEDS.slice(),seen=new Set();\n while(todo.length){const i=todo.pop();if(seen.has(i))continue;seen.add(i);todo.push(...adjacency[i]);}\n return seen;\n}\nfunction buildTarget(mesh,indices,isPupil=false){\n const p=mesh.geometry.attributes.position,delta=new Float32Array(p.count*3);\n for(const i of indices){\n  const x=p.getX(i),y=p.getY(i),e=x<-.51?EYES[1]:EYES[0],u=T.MathUtils.clamp((x-e.x)/e.half,-1,1);\n  // Keep both corners and the original head skin, and fold the white and\n  // iris down to a slight concave crease in the head's bind space.\n  const seam=e.y-.018+.028*u*u;\n  if(isPupil){\n   delta[3*i+1]=(seam-y)*.955;\n   // Narrow the iris as it disappears behind the skin-coloured eyelid.\n   const center=x<-.51?-.613:-.374;\n   delta[3*i]=(center-x)*.63;\n  }else{\n   // The white surface also fills the eye socket. Keep its silhouette as\n   // the eyelid settles over it rather than collapsing it and leaving a hole.\n   delta[3*i+1]=-.0033*(1-u*u);\n  }\n }\n const attr=new T.Float32BufferAttribute(delta,3);attr.name='eye.close';\n mesh.geometry.morphTargetsRelative=true;\n mesh.geometry.morphAttributes.position=[attr];mesh.updateMorphTargets();\n}\nexport function buildKratibEyelids(g,face){\n const curve=face.tracks[0],base=g.scene.getObjectByName('13_roasted_pork_Edit_mesh');\n const close=base?.morphTargetDictionary?.['eye.close'];\n if(close==null)throw Error('KRATIB eye.close keys not found');\n let lids,pupils;\n g.scene.traverse(o=>{\n  if(!o.isSkinnedMesh)return;\n  const a=g.parser.associations.get(o);\n  if(a?.meshes!==4)return;\n  if(a.primitives===0&&o.geometry.attributes.position.count===2108)pupils=o;\n  if(a.primitives===1&&o.geometry.attributes.position.count===120)lids=o;\n });\n if(!lids||!pupils)throw Error('KRATIB eye surfaces missing');\n const pupilVertices=pupilIndices(pupils);\n if(pupilVertices.size!==152)throw Error('Unexpected KRATIB pupil isolation: '+pupilVertices.size);\n buildTarget(lids,Array.from({length:120},(_,i)=>i));buildTarget(pupils,pupilVertices,true);\n const stride=curve.getValueSize();\n const values=Float32Array.from(curve.times,(_,frame)=>curve.values[frame*stride+close]);\n const tracks=[lids,pupils].map(o=>new T.NumberKeyframeTrack(o.name+'.morphTargetInfluences[0]',curve.times,values));\n const skin=new T.Color('#bb7953');let open,canvas,ctx,map,last=-1;\n const pos=lids.geometry.attributes.position;\n if(typeof document!=='undefined'){\n  canvas=document.createElement('canvas');canvas.width=128;canvas.height=128;ctx=canvas.getContext('2d');\n  if(ctx){\n   const uv=new Float32Array(pos.count*2);\n   for(let i=0;i<pos.count;i++){\n    const x=pos.getX(i),e=x<-.51?EYES[1]:EYES[0];\n    uv[i*2]=.5+(x-e.x)/.238;\n    uv[i*2+1]=.5+(pos.getY(i)-e.y)/.222;\n   }\n   lids.geometry.setAttribute('uv',new T.Float32BufferAttribute(uv,2));\n   map=new T.CanvasTexture(canvas);map.colorSpace=T.SRGBColorSpace;\n   map.minFilter=T.LinearFilter;map.magFilter=T.LinearFilter;map.generateMipmaps=false;\n  }\n }\n return {tracks,lids,pupils,update(){\n  open??=lids.material.color.clone();\n  const weight=lids.morphTargetInfluences[0]||0;\n  const grade=T.MathUtils.smoothstep(weight,.38,.99);\n  if(!map){lids.material.color.copy(open).lerp(skin,grade);return;}\n  if(lids.material.map!==map){lids.material.map=map;lids.material.color.set(0xffffff);lids.material.needsUpdate=true;}\n  const level=Math.round(grade*32);\n  if(level===last)return;\n  last=level;\n  ctx.fillStyle='#'+open.clone().lerp(skin,level/32).getHexString();\n  ctx.fillRect(0,0,128,128);\n  if(level>9){\n   ctx.globalAlpha=(level-9)/23;\n   ctx.strokeStyle='#4f2921';ctx.lineWidth=6;ctx.lineCap='round';\n   ctx.beginPath();ctx.moveTo(13,42);ctx.quadraticCurveTo(63,68,114,44);ctx.stroke();\n   ctx.globalAlpha=1;\n  }\n  map.needsUpdate=true;\n }};\n}\n")
def install_kratib_eyelids(root):
    def change(path, pairs):
        f=root/path
        s=f.read_text()
        for a,b in pairs:
            if s.count(a)!=1:
                raise RuntimeError("Unexpected KRATIB blink patch in "+path)
            s=s.replace(a,b,1)
        f.write_text(s)
    change("kratib-look.js",[
        ("import * as T", "import {buildKratibEyelids} from './kratib-eyelids.js?v=1';\nimport * as T"),
        (" const clip=new T.AnimationClip", " const eyelids=buildKratibEyelids(g,face);\n const clip=new T.AnimationClip"),
        ("[...body.tracks,...face.tracks]", "[...body.tracks,...face.tracks,...eyelids.tracks]"),
        ("return {carrier,mixer,clip};", "return {carrier,mixer,clip,eyelids};"),
    ])
    change("series-kratib.js",[
        ("from './kratib-look.js';", "from './kratib-look.js?v=blink9';"),
        ("{carrier,mixer}=assembleRig", "{carrier,mixer,eyelids}=assembleRig"),
        ("let elapsed=0;", "let elapsed=0;\n mixer.update(0);eyelids.update();"),
        ("mixer.update(dt);top.paint", "mixer.update(dt);eyelids.update();top.paint"),
    ])
    change("series-viewer.js",[("./series-kratib.js?v=3","./series-kratib.js?v=4")])
    change("index.html",[("series-viewer.js?v=7","series-viewer.js?v=8")])
install_kratib_eyelids(root)

# KRATIB's two tongue-only tip joints get staggered follow-through.
(root/"kratib-tongue.js").write_text("import * as T from './vendor/three.js';\n\n// These two distal joints are weighted almost entirely to the tongue in the\n// original KRATIB rig. Keep the mouth attachment and all other joints intact.\nconst controls = [\n ['Pig_Head02_(5).quaternion', .033, .038, .90, 14],\n ['Pig_Head02_(6).quaternion', .071, .052, .86, 30],\n];\nexport function softenKratibTongue(clip) {\n const duration=clip.duration;\n if(Math.abs(duration-2)>.01) return clip.tracks;\n const tracks=new Map(clip.tracks.map(t=>[t.name,t]));\n if(controls.some(([key])=>tracks.get(key)?.ValueTypeName!=='quaternion' || tracks.get(key).getValueSize()!==4)){\n  return clip.tracks;\n }\n const count=Math.round(duration*90);\n for(const [key,delay,radius,gain,lift] of controls){\n  const src=tracks.get(key), input=src.createInterpolant(new Float32Array(4));\n  const q=new T.Quaternion(), avg=new T.Quaternion(), neutral=new T.Quaternion().fromArray(src.values).normalize();\n  const curlAxis=new T.Vector3(1,0,.191).normalize(), flick=new T.Quaternion();\n  const times=new Float32Array(count+1), values=new Float32Array((count+1)*4);\n  const first=src.times[0],last=src.times.at(-1),seamQ=new T.Quaternion();\n  function sample(t){\n   t=((t%duration)+duration)%duration;\n   if(t>=first&&t<=last) return q.fromArray(input.evaluate(t)).normalize();\n   // Source keys start one frame in. Bridge the last/first source keys so\n   // delayed sampling is continuous across the existing two-second loop.\n   const wrap=t<first?t+duration:t;\n   return q.fromArray(src.values,src.values.length-4).normalize()\n    .slerp(seamQ.fromArray(src.values).normalize(),(wrap-last)/(first+duration-last));\n  }\n  for(let i=0;i<count;i++){\n   const t=i*duration/count, d=t-delay;\n   times[i]=t;\n   avg.copy(sample(d-radius));\n   avg.slerp(sample(d-radius*.5),2/3);\n   avg.slerp(sample(d),3/6);\n   avg.slerp(sample(d+radius*.5),2/8);\n   avg.slerp(sample(d+radius),1/9);\n   // Roll up only while the tongue is out. The tip crests after the mid joint.\n   const peak=1.49+delay;\n   const envelope=T.MathUtils.smootherstep(t,1.14+delay,peak)*\n    (1-T.MathUtils.smootherstep(t,peak+.045,1.86+delay));\n   flick.setFromAxisAngle(curlAxis,T.MathUtils.degToRad(lift*envelope));\n   avg.slerp(neutral,1-gain).multiply(flick).normalize().toArray(values,4*i);\n  }\n  times[count]=duration;\n  values.set(values.subarray(0,4),count*4);\n  tracks.set(key,new T.QuaternionKeyframeTrack(key,times,values));\n }\n return clip.tracks.map(t=>tracks.get(t.name));\n}\n",encoding="utf-8")
def install_kratib_tongue(root):
    for path,pairs in [
        ("kratib-look.js",[
            ("import {buildKratibEyelids}","import {softenKratibTongue} from './kratib-tongue.js?v=2';\nimport {buildKratibEyelids}"),
            ("[...body.tracks,...face.tracks,...eyelids.tracks]", "[...softenKratibTongue(body),...face.tracks,...eyelids.tracks]"),
        ]),
        ("series-kratib.js",[("./kratib-look.js?v=blink9","./kratib-look.js?v=curl11")]),
        ("series-viewer.js",[("./series-kratib.js?v=4","./series-kratib.js?v=6")]),
        ("index.html",[("series-viewer.js?v=8","series-viewer.js?v=10")]),
    ]:
        file=root/path
        content=file.read_text()
        for before,after in pairs:
            content=one(content,before,after)
        file.write_text(content)
install_kratib_tongue(root)

# TEMPURO #011: derived web assets only, generated from the original project.
tempuro_bundle=Path(__file__).with_name("CircuStar-Tempuro.zip")
if hashlib.sha256(tempuro_bundle.read_bytes()).hexdigest()!="b46006915e728f1062a2c6f38a7d262587a738428a67df6c9b91cd26f99be4cc":
    raise RuntimeError("Unexpected TEMPURO asset bundle")
with zipfile.ZipFile(tempuro_bundle) as extension:
    if not all(p.startswith("tempuro/") or p in ("posters/tempuro.webp","series-tempuro.js") for p in extension.namelist()):
        raise RuntimeError("Unexpected TEMPURO asset path")
    extension.extractall(root)

def install_tempuro(root):
    editor=[
        ("index.html",[
            ("FHY + Onimaro + KRATIB</title>", "FHY + ONIMARU + KRATIB + TEMPURO</title>"),
            ("Three cards to scan", "Four cards to scan"),
            ("<figcaption>KRATIB</figcaption></figure></div>", '<figcaption>KRATIB</figcaption></figure><figure id="series-tempuro" hidden><img class="fhy-guide-image" src="posters/tempuro.webp" alt="TEMPURO card"><figcaption>TEMPURO</figcaption></figure></div>'),
            ("fast-camera-home.js?v=1", "fast-camera-home.js?v=2"),
            ("series-viewer.js?v=10", "series-viewer.js?v=11"),
        ]),
        ("fast-camera-home.js", [("['fhy','onimaro','kratib']", "['fhy','onimaro','kratib','tempuro']")]),
        ("series-viewer.js", [
            ("series-session.js?v=4", "series-session.js?v=5"),
            ("then(m=>m.loadKratibScene())]};", "then(m=>m.loadKratibScene())],\n tempuro:['TEMPURO',()=>import('./series-tempuro.js?v=1').then(m=>m.loadTempuroScene())]};"),
            ("roi:[.18,.24,.64,.59]}]", "roi:[.18,.24,.64,.59]},{id:'tempuro',url:'./tempuro/print-target.webp',physicalWidth:.3,roi:[.18,.22,.64,.57]}]"),
        ]),
        ("series-session.js", [("series-controller.js?v=2","series-controller.js?v=3")]),
        ("series-controller.js", [
            ("series-worker.js?v=1","series-worker.js?v=2"),
            ("Target ready · FHY + Onimaro + KRATIB","Target ready · CircusStar"),
        ]),
        ("series-worker.js", [("series-tracker.js?v=1","series-tracker.js?v=2")]),
        ("series-tracker.js", [
            ("  const best=options.sort", """  if(this.selected){
   // Preserve the short hold, but clear stale optical-flow state once the
   // held card is truly gone so the next card starts with fresh detection.
   this.engine.reset();this.selected=null;this.candidate=null;this.streak=0;
  }
  const best=options.sort"""),
        ]),
    ]
    for path,pairs in editor:
        file=root/path
        content=file.read_text()
        for before,after in pairs:
            content=one(content,before,after)
        file.write_text(content)
install_tempuro(root)

# TEMPURO cabinet layers, separate crying blink, and looping tear droplets.
tempuro_stage_file=root/"series-tempuro.js"
if hashlib.sha256(tempuro_stage_file.read_bytes()).hexdigest()!="ab9337e86d0ba9dff6f7f7b533e51bfdc4e01a9c2e81ddd164c544ad07aa779d":
    raise RuntimeError("Unexpected TEMPURO scene source")
tempuro_stage_file.write_text("import {installTempuroExpression} from './tempuro-expression.js?v=1';\nimport * as T from './vendor/three.js';\nimport {GLTFLoader} from './vendor/GLTFLoader.js';\nimport {createFrameMask} from './frame-mask.js';\nimport {recessCertificate} from './certificate-peek.js?v=2';\nimport {paintCertificateTexture} from './circus-certificate.js';\nimport {createUnlitSweep} from './onimaro-look.js?v=certificate13';\nconst place=(o,t)=>{o.position.set(t.x,t.y,t.z);o.rotation.set(t.rx,t.ry,t.rz);o.scale.set(t.sx,t.sy,t.sz);return o;};\nexport function buildTempuroStage(spec,g,maps){\n const root=new T.Group(),inner=new T.Group();root.add(inner);\n const signs=place(new T.Group(),spec.signParent);root.add(signs);\n const body=place(new T.Group(),spec.bodyWorld);body.position.z-=.054;inner.add(body);\n const interiorOrder={BG:8,'05':20,'6':21,'7':22,'04':30,'03':40};\n const frontOrder={'01':96,'02':94,Circur:100,Down:100,Welcome:104,Top_name:104,Down_name:104};\n function plane(n,parent,override){\n  const map=override??maps.get(n.texture)??null,order=frontOrder[n.name];\n  const o=place(new T.Mesh(new T.PlaneGeometry(n.width,n.height),new T.MeshBasicMaterial({\n   map,color:n.color||0xffffff,side:T.DoubleSide,transparent:!!map,alphaTest:map ? .005 : 0,\n   depthWrite:false,depthTest:false,forceSinglePass:true\n  })),n.transform);\n  if(n.name==='01'||n.name==='02'){\n   // These are the decorative face and side pilasters, not background.\n   // Keep framing similar head-on while moving them to the mouth of the box.\n   const z=n.name==='01'?-.007:-.015, k=(.55-z)/(.55-o.position.z);\n   o.position.x*=k;o.position.y*=k;o.position.z=z;o.scale.x*=k;o.scale.y*=k;\n  }\n  o.name=n.name;o.renderOrder=order??interiorOrder[n.name]??0;\n  if(order!=null)o.userData.fhyForeground=true;\n  parent.add(o);return o;\n }\n const stage={};\n for(const n of spec.interior)stage[n.name]=plane(n,(['6','7'].includes(n.name)?stage['05']:inner));\n for(const n of spec.signs)plane(n,signs);\n const certificate=plane(spec.certificate,signs,paintCertificateTexture(maps.get(spec.certificate.texture)));\n certificate.material.depthTest=true; certificate.renderOrder=89;\n const rig=g.scene.getObjectByName('Card_11_Tempura'), title=g.scene.getObjectByName('Text_Circus');\n if(!rig||!title)throw Error('TEMPURO source rig or title missing');\n body.add(rig);signs.add(title);\n rig.traverse(o=>{if(!o.isMesh)return;o.frustumCulled=false;o.renderOrder=80;o.material.transparent=true;o.material.forceSinglePass=true;});\n title.traverse(o=>{if(!o.isMesh)return;o.renderOrder=105;o.userData.fhyForeground=true;o.material.depthTest=false;o.material.depthWrite=false;o.material.transparent=true;o.material.forceSinglePass=true;});\n // Spark switches the blink overlay by scaling its mesh to zero. In\n // glTF, skinning cancels mesh scale, so use the same keyed scale as visibility.\n const eyes=rig.getObjectByName('11_Tempura_Bakeeye');\n if(!eyes)throw Error('TEMPURO blink mesh missing');\n const syncBlink=()=>{eyes.visible=eyes.scale.x>=.5;};\n const expression=installTempuroExpression(root,rig,eyes,spec.body.duration);\n const animator=new T.AnimationMixer(root);\n for(const source of [spec.body,spec.letters]){\n  const clip=g.animations.find(x=>x.name===source.name);\n  if(clip?.tracks.length!==source.tracks||Math.abs(clip.duration-source.duration)>.003)throw Error('TEMPURO source animation incomplete');\n  animator.clipAction(clip).setLoop(T.LoopRepeat,Infinity).setEffectiveTimeScale(source.speed).play();\n }\n const masks=spec.masks.map(n=>{\n  const t={...n.transform};\n  if(Math.abs(t.x)>.01)t.x=Math.sign(t.x)*(t.sx*n.width/2+.15);\n  else t.y=Math.sign(t.y)*(t.sy*n.height/2+.15*spec.art.height/spec.art.width);\n  const m=place(new T.Mesh(new T.PlaneGeometry(n.width,n.height),new T.MeshBasicMaterial({colorWrite:false,depthWrite:false})),t);\n  root.add(m);return m;\n });\n const tickCertificate=recessCertificate(root,inner,certificate);\n root.updateMatrixWorld(true);createFrameMask(root,inner,masks);\n const sweep=createUnlitSweep(root.getObjectByName('Circur'),{period:2.5,duration:8.033333333333333,keys:JSON.stringify([[0,-.25,0,0,8.033333333333333,.321,0,0],[0,.173,0,0,8.033333333333333,.173,0,0],[0,.052,0,0,8.033333333333333,.052,0,0]])});\n if(!sweep)throw Error('TEMPURO sign sweep missing');\n sweep.apply(0);animator.update(0);syncBlink();expression.update(0);\n let elapsed=0;\n return {root,update(dt,camera,depthScale){elapsed+=Math.min(.2,Math.max(0,dt));animator.update(dt);syncBlink();expression.update(animator.time);tickCertificate(camera,depthScale);sweep?.apply(elapsed);}};\n}\nexport async function loadTempuroScene(){\n const r=await fetch('./tempuro/scene.json?v=1');if(!r.ok)throw Error('TEMPURO stage missing');\n const spec=await r.json(),loader=new T.TextureLoader();\n const urls=new Set([...spec.interior,...spec.signs,spec.certificate].map(n=>n.texture).filter(Boolean));\n const [g,maps]=await Promise.all([new GLTFLoader().loadAsync(spec.url),Promise.all([...urls].map(async url=>{const map=await loader.loadAsync(url);map.colorSpace=T.SRGBColorSpace;return [url,map];})).then(a=>new Map(a))]);\n return buildTempuroStage(spec,g,maps);\n}\n",encoding="utf-8")
(root/"tempuro-expression.js").write_text("import * as T from './vendor/three.js';\n\nconst WRAP=(t,n)=>((t%n)+n)%n;\nexport function tempuroBlinkAt(time,duration){\n const t=WRAP(time,duration);\n const pulse=center=>T.MathUtils.smootherstep(t,center-.095,center-.027)\n   *(1-T.MathUtils.smootherstep(t,center+.024,center+.105));\n // Early and middle beats, away from the smiling character's original\n // closure windows (~1.0–1.33 s and ~2.70–3.03 s).\n return Math.max(pulse(.60),pulse(2.15),pulse(3.54));\n}\nfunction tearIslands(geo){\n const p=geo.getAttribute('position'),index=geo.index.array;\n const links=Array.from({length:p.count},(_,i)=>i);\n function leader(i){while(links[i]!==i){links[i]=links[links[i]];i=links[i];}return i;}\n const welds=new Map();\n for(let i=0;i<p.count;i++){\n  const k=[p.getX(i),p.getY(i),p.getZ(i)].map(x=>Math.round(x*1e5)).join(',');\n  if(welds.has(k))links[leader(i)]=leader(welds.get(k));else welds.set(k,i);\n }\n for(let i=0;i<index.length;i+=3){const h=leader(index[i]);links[leader(index[i+1])]=h;links[leader(index[i+2])]=h;}\n const islands=new Map();\n for(const i of index){const h=leader(i);if(!islands.has(h))islands.set(h,[]);islands.get(h).push(i);}\n return [...islands.values()];\n}\nclass TempleTear extends T.SkinnedMesh{\n constructor(geo,mat,card){\n  super(geo,mat);this.card=card;this.drift=new T.Vector3();this.shift=new T.Vector3();this.translationShift=new T.Matrix4();\n }\n updateMatrixWorld(force){\n  super.updateMatrixWorld(force);\n  // Bring the original skinned droplet down in card coordinates, so\n  // a sideways phone or an angled view never changes the falling direction.\n  const e=this.card.matrixWorld.elements,x=this.drift.x,y=this.drift.y,z=this.drift.z;\n  this.shift.set(e[0]*x+e[4]*y+e[8]*z,e[1]*x+e[5]*y+e[9]*z,e[2]*x+e[6]*y+e[10]*z);\n  this.bindMatrixInverse.multiply(this.translationShift.makeTranslation(this.shift.x,this.shift.y,this.shift.z));\n }\n}\nexport function installTempuroExpression(card,rig,rightCover,duration){\n const template=rightCover.geometry, joints=template.getAttribute('skinIndex'), weights=template.getAttribute('skinWeight');\n const bones=rightCover.skeleton.bones;\n const paired=bones.map(o=>bones.findIndex(h=>h.name===o.name+'_1'));\n const geo=template.clone(), idx=geo.getAttribute('skinIndex');\n for(let i=0;i<joints.count;i++){\n  const old=[joints.getX(i),joints.getY(i),joints.getZ(i),joints.getW(i)];\n  const w=[weights.getX(i),weights.getY(i),weights.getZ(i),weights.getW(i)];\n  if(old.some((n,k)=>w[k]>.00001&&paired[n]<0))throw Error('TEMPURO blink rig pairing failed');\n  idx.setXYZW(i,...old.map((n,k)=>w[k]>.00001?paired[n]:0));\n }\n const leftCover=new T.SkinnedMesh(geo,rightCover.material.clone());\n leftCover.name='TEMPURO crying character eyelids';\n leftCover.bind(rightCover.skeleton,rightCover.bindMatrix);\n leftCover.frustumCulled=false;leftCover.renderOrder=81;leftCover.visible=false;\n // Resolve near-coplanar mouth/face surfaces without letting the lid\n // escape stencil or cover any foreground decoration.\n leftCover.material.polygonOffset=true;leftCover.material.polygonOffsetFactor=-1;leftCover.material.polygonOffsetUnits=-6;\n rig.add(leftCover);\n const source=rig.getObjectByName('11_Tempura_Bake02_3');\n if(!source?.isSkinnedMesh)throw Error('TEMPURO tear geometry not found');\n const islands=tearIslands(source.geometry);\n if(islands.length!==2||islands.some(a=>a.length<300))throw Error('TEMPURO tear geometry changed');\n const drops=islands.map((ids,i)=>{\n  const mesh=source.geometry.clone();mesh.setIndex(ids);\n  const drop=new TempleTear(mesh,source.material.clone(),card);\n  drop.name='TEMPURO falling tear '+(i+1);drop.bind(source.skeleton,source.bindMatrix);\n  drop.frustumCulled=false;drop.renderOrder=84;drop.visible=false;\n  drop.material.transparent=true;drop.material.depthWrite=false;drop.material.forceSinglePass=true;\n  source.parent.add(drop);return drop;\n });\n source.visible=false;\n return {leftCover,drops,update(time){\n  leftCover.visible=tempuroBlinkAt(time,duration)>.62 && !rightCover.visible;\n  const period=duration/3;\n  drops.forEach((drop,i)=>{\n   const f=WRAP(time+period*(i?.28:.03),period)/period;\n   const travel=.30*f+.70*f*f;\n   const alpha=T.MathUtils.smootherstep(f,0,.10)*(1-T.MathUtils.smootherstep(f,.71,.96));\n   // A shallow push forward lets each tear slide over the cheek and clear\n   // its lower edge, while keeping it entirely behind the frame.\n   drop.drift.set((i?1:-1)*.006*travel,-.070*travel,.004+.013*travel);\n   drop.visible=alpha>.012;drop.material.opacity=alpha;\n  });\n }};\n}\n",encoding="utf-8")
for tempuro_path,before,after in [
    ("index.html","series-viewer.js?v=11","series-viewer.js?v=12"),
    ("series-viewer.js","series-tempuro.js?v=1","series-tempuro.js?v=2"),
]:
    f=root/tempuro_path
    f.write_text(one(f.read_text(),before,after),encoding="utf-8")

# TEMPURO: the two gray pilaster/ornament layers indicated in the photo
# belong inside the cabinet, behind the duo, not on the gold frontage.
for path,pairs in [
    ("index.html",[("series-viewer.js?v=12","series-viewer.js?v=13")]),
    ("series-viewer.js",[("series-tempuro.js?v=2","series-tempuro.js?v=3")]),
    ("series-tempuro.js",[
        ("const interiorOrder={BG:8,'05':20,'6':21,'7':22,'04':30,'03':40};",
         "const interiorOrder={BG:8,'05':20,'6':21,'7':22,'04':30,'03':40,'02':50,'01':60};"),
        ("const frontOrder={'01':96,'02':94,Circur:100","const frontOrder={Circur:100"),
        ("""   // These are the decorative face and side pilasters, not background.
   // Keep framing similar head-on while moving them to the mouth of the box.
   const z=n.name==='01'?-.007:-.015, k=(.55-z)/(.55-o.position.z);""",
         """   // Gray decorative layers are scenery: behind the duo, ahead of the curtain.
   // Match the front-on placement of the print, with real inset parallax.
   const z=n.name==='01'?-.255:-.285, k=(.55-z)/(.55-o.position.z);"""),
    ]),
]:
    f=root/path
    content=f.read_text(encoding="utf-8")
    for before,after in pairs:
        content=one(content,before,after)
    f.write_text(content,encoding="utf-8")

# PUNGPUNG #004: add only the derived, tested WebAR assets.
pungpung_bundle=Path(__file__).with_name("CircuStar-Pungpung.zip")
if hashlib.sha256(pungpung_bundle.read_bytes()).hexdigest()!="4d0b85cbb25d020d9461bfcb03e438a2ab5a93bf148e1844bf49284a7e5ee42e":
    raise RuntimeError("Unexpected PUNGPUNG asset bundle")
with zipfile.ZipFile(pungpung_bundle) as extension:
    if not all(p.startswith("pungpung/") or p in ("posters/pungpung.webp","series-pungpung.js") for p in extension.namelist()):
        raise RuntimeError("Unexpected PUNGPUNG asset path")
    extension.extractall(root)
for pung_path,edits in [
    ("index.html",[
        ("FHY + ONIMARU + KRATIB + TEMPURO</title>","FHY + ONIMARU + KRATIB + TEMPURO + PUNGPUNG</title>"),
        ("Four cards to scan","Five cards to scan"),
        ("<figcaption>TEMPURO</figcaption></figure></div>",'<figcaption>TEMPURO</figcaption></figure><figure id="series-pungpung" hidden><img class="fhy-guide-image" src="posters/pungpung.webp" alt="PUNGPUNG card"><figcaption>PUNGPUNG</figcaption></figure></div>'),
        ("fast-camera-home.js?v=2","fast-camera-home.js?v=3"),
        ("series-viewer.js?v=13","series-viewer.js?v=14"),
    ]),
    ("fast-camera-home.js", [("['fhy','onimaro','kratib','tempuro']","['fhy','onimaro','kratib','tempuro','pungpung']")]),
    ("series-viewer.js",[
        ("then(m=>m.loadTempuroScene())]};","then(m=>m.loadTempuroScene())],\n pungpung:['PUNGPUNG',()=>import('./series-pungpung.js?v=1').then(m=>m.loadPungpungScene())]};"),
        ("roi:[.18,.22,.64,.57]}]","roi:[.18,.22,.64,.57]},{id:'pungpung',url:'./pungpung/print-target.webp',physicalWidth:.3,roi:[.15,.22,.70,.60]}]"),
    ]),
]:
    f=root/pung_path
    content=f.read_text(encoding="utf-8")
    for before,after in edits:
        content=one(content,before,after)
    f.write_text(content,encoding="utf-8")

# Independent 3D preview: no camera or print is needed.
(root/"pungpung-preview.html").write_text("<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1,viewport-fit=cover\"><meta name=\"color-scheme\" content=\"dark\">\n<title>PUNGPUNG #004 · 3D Preview</title>\n<style>\n*{box-sizing:border-box}\nbody{margin:0;background:#111720;color:#f8edd6;font:15px system-ui,sans-serif}\nmain{height:100dvh;min-height:320px;display:grid;grid-template-rows:auto minmax(0,1fr) auto;max-width:1160px;margin:auto;padding:0 max(14px,env(safe-area-inset-right)) env(safe-area-inset-bottom) max(14px,env(safe-area-inset-left));}\nheader{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:12px 0}\nh1{font:700 clamp(16px,4.4vw,24px) Georgia,serif;letter-spacing:.04em;margin:0}\na,button{color:#ffe4ae;border:1px solid #8a724a;border-radius:999px;padding:9px 13px;background:#151c26;text-decoration:none;font:600 13px system-ui}\nbutton:disabled{opacity:.55}\n#stage{position:relative;overflow:hidden;border:1px solid #786547;border-radius:11px;background:radial-gradient(ellipse,#30363b,#11161d 72%);min-height:0}\ncanvas{display:block;width:100%;height:100%;touch-action:none}\n#status{position:absolute;z-index:1;pointer-events:none;inset:0;display:grid;place-items:center;text-align:center;padding:1rem;color:#ffe4ae}\n#status[hidden]{display:none}\n#fallback{width:100%;height:100%;object-fit:contain}\nfooter{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:10px 0;color:#c8bdab;font-size:12px}\n.controls{display:flex;gap:6px;white-space:nowrap}\n</style>\n</head>\n<body>\n<main>\n<header><h1>PUNGPUNG #004 · 3D Preview</h1><a href=\"./?v=pungpung1\">Open AR</a></header>\n<div id=\"stage\" aria-label=\"Interactive 3D preview\"><div id=\"status\" role=\"status\">Loading PUNGPUNG…</div><img id=\"fallback\" alt=\"PUNGPUNG printed card\" src=\"posters/pungpung.webp\" hidden></div>\n<footer><span>Drag to orbit · Pinch or scroll to zoom</span><div class=\"controls\"><button type=\"button\" id=\"pause\" disabled>Pause</button><button type=\"button\" id=\"reset\" disabled>Reset</button></div></footer>\n</main>\n<script type=\"module\" src=\"./pungpung-preview.js?v=1\"></script>\n</body>\n</html>\n",encoding="utf-8")
(root/"pungpung-preview.js").write_text("import * as T from './vendor/three.js';\nimport {OrbitControls} from './vendor/OrbitControls.js';\nimport {loadPungpungScene} from './series-pungpung.js?v=1';\n\nconst stage=document.getElementById('stage'), status=document.getElementById('status');\nconst pause=document.getElementById('pause'),reset=document.getElementById('reset');\ntry{\n const renderer=new T.WebGLRenderer({antialias:true,stencil:true,alpha:true});\n renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,2));\n renderer.outputColorSpace=T.SRGBColorSpace;\n renderer.setClearColor(0x000000,0);\n const scene=new T.Scene();\n const camera=new T.PerspectiveCamera(36,1,.01,8);\n camera.position.set(0,.012,.76);\n const controls=new OrbitControls(camera,renderer.domElement);\n controls.enablePan=false;controls.enableDamping=true;controls.dampingFactor=.09;\n controls.minDistance=.37;controls.maxDistance=1.4;\n controls.minPolarAngle=.80;controls.maxPolarAngle=1.93;\n controls.minAzimuthAngle=-1.00;controls.maxAzimuthAngle=1.00;\n controls.target.set(0,.012,-.05);controls.update();controls.saveState();\n const costume=await loadPungpungScene();\n scene.add(costume.root);stage.appendChild(renderer.domElement);\n const fit=()=>{\n  const w=stage.clientWidth,h=stage.clientHeight, a=Math.max(.1,w/h);\n  renderer.setSize(w,h,false);\n  camera.aspect=a;\n  camera.fov=T.MathUtils.radToDeg(2*Math.atan(Math.tan(T.MathUtils.degToRad(18))*Math.max(1,.68/a)));\n  camera.updateProjectionMatrix();\n };\n new ResizeObserver(fit).observe(stage);fit();\n let playing=true,last=performance.now();\n pause.disabled=reset.disabled=false;\n pause.addEventListener('click',()=>{playing=!playing;pause.textContent=playing?'Pause':'Play';});\n reset.addEventListener('click',()=>controls.reset());\n let ready=false;\n renderer.setAnimationLoop(now=>{\n  const dt=Math.min(.05,Math.max(0,(now-last)/1000));last=now;\n  controls.update();costume.update(playing?dt:0,camera,1);renderer.render(scene,camera);\n  if(!ready){\n   ready=true;status.hidden=true;stage.dataset.previewReady='true';\n  }\n });\n}catch(error){\n console.error(error);\n document.getElementById('fallback').hidden=false;\n status.textContent='3D preview could not start on this browser.';\n}\n",encoding="utf-8")

# Keep the interactive preview available on browsers without WebGL.
(root/"pungpung-preview.js").write_text("import * as T from './vendor/three.js';\nimport {OrbitControls} from './vendor/OrbitControls.js';\nimport {loadPungpungScene} from './series-pungpung.js?v=1';\n\nconst stage=document.getElementById('stage'), status=document.getElementById('status');\nconst pause=document.getElementById('pause'),reset=document.getElementById('reset');\ntry{\n let renderer;\n try{\n  renderer=new T.WebGLRenderer({antialias:true,stencil:true,alpha:true});\n  renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,2));\n  renderer.outputColorSpace=T.SRGBColorSpace;\n  renderer.setClearColor(0x000000,0);\n }catch{\n  const {FhyMaterialSoftware}=await import('./fhy-material-software.js?v=0.21');\n  renderer=new FhyMaterialSoftware();\n }\n const scene=new T.Scene();\n const camera=new T.PerspectiveCamera(36,1,.01,8);\n camera.position.set(0,.012,.76);\n const controls=new OrbitControls(camera,renderer.domElement);\n controls.enablePan=false;controls.enableDamping=true;controls.dampingFactor=.09;\n controls.minDistance=.37;controls.maxDistance=1.4;\n controls.minPolarAngle=.80;controls.maxPolarAngle=1.93;\n controls.minAzimuthAngle=-1.00;controls.maxAzimuthAngle=1.00;\n controls.target.set(0,.012,-.05);controls.update();controls.saveState();\n const costume=await loadPungpungScene();\n scene.add(costume.root);stage.appendChild(renderer.domElement);\n if(renderer.software)costume.root.traverse(o=>{if(o.isMesh&&o.renderOrder===105)o.userData.fhyForeground=true;});\n const fit=()=>{\n  const w=stage.clientWidth,h=stage.clientHeight, a=Math.max(.1,w/h);\n  if(renderer.software){const limit=Math.min(1,560/w,670/h);renderer.setSize(Math.max(1,Math.round(w*limit)),Math.max(1,Math.round(h*limit)));}else renderer.setSize(w,h,false);\n  camera.aspect=a;\n  camera.fov=T.MathUtils.radToDeg(2*Math.atan(Math.tan(T.MathUtils.degToRad(18))*Math.max(1,.68/a)));\n  camera.updateProjectionMatrix();\n };\n new ResizeObserver(fit).observe(stage);fit();\n let playing=true,last=performance.now();\n pause.disabled=reset.disabled=false;\n pause.addEventListener('click',()=>{playing=!playing;pause.textContent=playing?'Pause':'Play';});\n reset.addEventListener('click',()=>controls.reset());\n let ready=false;\n function draw(now){\n  if(renderer.software)requestAnimationFrame(draw);\n  if(ready&&renderer.software&&now-last<85)return;\n  const dt=Math.min(.24,Math.max(0,(now-last)/1000));last=now;\n  controls.update();costume.update(playing?dt:0,camera,1);renderer.render(scene,camera);\n  if(!ready){\n   ready=true;status.hidden=true;stage.dataset.previewReady='true';\n  }\n }\n if(renderer.software)requestAnimationFrame(draw);else renderer.setAnimationLoop(draw);\n}catch(error){\n console.error(error);\n document.getElementById('fallback').hidden=false;\n status.textContent='3D preview could not start on this browser.';\n}\n",encoding="utf-8")
pung_preview=root/"pungpung-preview.html"
pung_preview.write_text(one(pung_preview.read_text(encoding="utf-8"),"pungpung-preview.js?v=1","pungpung-preview.js?v=2"),encoding="utf-8")

# Spin only PUNGPUNG's seven colored buckle faces. The baked belt, casing
# and original transform of the buckle stay attached to the authored rig.
for wheel_path,edits in [
    ("index.html",[("series-viewer.js?v=14","series-viewer.js?v=15")]),
    ("series-viewer.js",[("series-pungpung.js?v=1","series-pungpung.js?v=2")]),
    ("pungpung-preview.html",[("pungpung-preview.js?v=2","pungpung-preview.js?v=3"),("./?v=pungpung1","./?v=pungspin1")]),
    ("pungpung-preview.js",[("series-pungpung.js?v=1","series-pungpung.js?v=2")]),
    ("series-pungpung.js",[
        (" const bodyMixer=sourceMixer(character,spec.body,rig);", """ const wheel=rig.getObjectByName(T.PropertyBinding.sanitizeNodeName('04_Mr.Pungpung_Bake_UV:Layer2'));
 if(!wheel||wheel.children.length!==7||wheel.children.some(piece=>!piece.isMesh))throw Error('PUNGPUNG buckle wheel missing');
 const buckleSpin=new T.Group();
 buckleSpin.name='PUNGPUNG buckle color wheel';
 // The authored segments are an XZ disc with its hub at local (0,0,0).
 // Keep parent tracking and body animation intact; rotate about local Y.
 for(const piece of [...wheel.children])buckleSpin.add(piece);
 wheel.add(buckleSpin);
 let bucklePhase=0;
 const bodyMixer=sourceMixer(character,spec.body,rig);"""),
        ("elapsed+=Math.min(.2,Math.max(0,dt));bodyMixer.update(dt);",
         "const step=Math.min(.2,Math.max(0,dt));elapsed+=step;bucklePhase=(bucklePhase+step/3.2)%1;buckleSpin.rotation.y=bucklePhase*2*Math.PI;bodyMixer.update(dt);"),
    ]),
]:
    f=root/wheel_path
    content=f.read_text(encoding="utf-8")
    for before,after in edits:
        content=one(content,before,after)
    f.write_text(content,encoding="utf-8")

# SMILE #002, sixth CircuStar WebAR card and standalone 3D preview.
smile_bundle=Path(__file__).with_name("CircuStar-Smile.zip")
if hashlib.sha256(smile_bundle.read_bytes()).hexdigest()!="88085bd5a5fe764df1069a06de2322961eeb04ff5b64e621335ca98db6bb7de2":
    raise RuntimeError("Unexpected SMILE asset bundle")
with zipfile.ZipFile(smile_bundle) as extension:
    if not all(p.startswith("smile/") or p in ("posters/smile.webp","series-smile.js","smile-preview.html","smile-preview.js") for p in extension.namelist()):
        raise RuntimeError("Unexpected SMILE asset path")
    extension.extractall(root)
for file,edits in [
    ("index.html",[
        (" + PUNGPUNG</title>"," + PUNGPUNG + SMILE</title>"),
        ("Five cards to scan","Six cards to scan"),
        ('<figcaption>PUNGPUNG</figcaption></figure></div>', '<figcaption>PUNGPUNG</figcaption></figure><figure id="series-smile" hidden><img class="fhy-guide-image" src="posters/smile.webp" alt="SMILE card"><figcaption>SMILE</figcaption></figure></div>'),
        ("fast-camera-home.js?v=3","fast-camera-home.js?v=4"),
        ("series-viewer.js?v=15","series-viewer.js?v=16"),
    ]),
    ("fast-camera-home.js",[("['fhy','onimaro','kratib','tempuro','pungpung']","['fhy','onimaro','kratib','tempuro','pungpung','smile']")]),
    ("series-viewer.js",[
        ("then(m=>m.loadPungpungScene())]};","then(m=>m.loadPungpungScene())],\n smile:['SMILE',()=>import('./series-smile.js?v=1').then(m=>m.loadSmileScene())]};"),
        ("url:'./pungpung/print-target.webp',physicalWidth:.3,roi:[.15,.22,.70,.60]}]","url:'./pungpung/print-target.webp',physicalWidth:.3,roi:[.15,.22,.70,.60]},{id:'smile',url:'./smile/print-target.webp',physicalWidth:.3,roi:[.06,.20,.88,.68]}]"),
    ]),
]:
    f=root/file
    content=f.read_text(encoding="utf-8")
    for before,after in edits:
        content=one(content,before,after)
    f.write_text(content,encoding="utf-8")

# SMILE expression and isolated baked exposure.
(root/"smile-expression.js").write_text("import * as T from './vendor/three.js';\n\nconst EXPOSURE=1.30;\nconst linear=(v)=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4;\nconst gamma=(v)=>v<=.0031308?v*12.92:1.055*v**(1/2.4)-.055;\nexport const smileExposureLUT=Uint8ClampedArray.from({length:256},(_,i)=>255*gamma(Math.min(1,EXPOSURE*linear(i/255))));\nfunction liftBakedColor(mesh) {\n const mat=mesh.material;\n if(!mat.map){mat.color.multiplyScalar(EXPOSURE);return;}\n // Bake the exposure into an in-memory copy so WebGL and the software\n // preview show the same result. The source image and all cabinet art stay unchanged.\n const original=mat.map, im=original.image;\n const canvas=document.createElement('canvas');canvas.width=im.width;canvas.height=im.height;\n const ctx=canvas.getContext('2d',{willReadFrequently:true});ctx.drawImage(im,0,0);\n const frame=ctx.getImageData(0,0,canvas.width,canvas.height), pixels=frame.data;\n for(let i=0;i<pixels.length;i+=4){pixels[i]=smileExposureLUT[pixels[i]];pixels[i+1]=smileExposureLUT[pixels[i+1]];pixels[i+2]=smileExposureLUT[pixels[i+2]];}\n ctx.putImageData(frame,0,0);\n const brighter=original.clone();brighter.source=new T.Source(canvas);brighter.needsUpdate=true;\n mat.map=brighter;mat.needsUpdate=true;\n}\nexport function smileBlinkAt(time){\n const t=((time%8.32)+8.32)%8.32,pulse=(at,open=.14)=>\n   T.MathUtils.smootherstep(t,at-.10,at-.022)*(1-T.MathUtils.smootherstep(t,at+.025,at+open));\n return Math.max(pulse(1.19),pulse(3.76),pulse(6.56),.90*pulse(6.91,.11));\n}\nconst interpolate=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t);\nfunction slice(poly,height,keepAbove){\n if(!poly.length)return poly;\n const out=[];\n for(let i=0;i<poly.length;i++){\n  const a=poly[i],b=poly[(i+1)%poly.length], d=a[11]-height,e=b[11]-height;\n  const inA=keepAbove?d>=0:d<=0,inB=keepAbove?e>=0:e<=0;\n  if(inA)out.push(a);\n  if(inA!==inB)out.push(interpolate(a,b,d/(d-e)));\n }\n return out;\n}\nfunction sourceTriangles(mesh){\n const geo=mesh.geometry,ps=geo.attributes.position,js=geo.attributes.skinIndex,ws=geo.attributes.skinWeight;\n const ix=geo.index.array, side=(x)=>Math.abs(x)-.46, vertices=[];\n for(let i=0;i<ps.count;i++){\n  const x=ps.getX(i),y=ps.getY(i),joints=[js.getX(i),js.getY(i),js.getZ(i),js.getW(i)];\n  const palette=[24,25,49], source=[ws.getX(i),ws.getY(i),ws.getZ(i),ws.getW(i)],weights=[0,0,0,0];\n  for(let k=0;k<4;k++){if(source[k]<.000001)continue;const slot=palette.indexOf(joints[k]);if(slot<0)throw Error('Unexpected SMILE eye joint palette');weights[slot]+=source[k];}\n  vertices.push([x,y,ps.getZ(i),...palette,0,...weights,y-(3.265+.50*side(x)**2)]);\n }\n return Array.from({length:ix.length/3},(_,i)=>[vertices[ix[3*i]],vertices[ix[3*i+1]],vertices[ix[3*i+2]]]);\n}\nfunction segment(source,name,color,options={}){\n const mesh=source.clone(false);\n mesh.geometry=new T.BufferGeometry();\n mesh.material=source.material.clone();\n if(color!==null)mesh.material.color.set(color).multiplyScalar(EXPOSURE);\n mesh.name=name;mesh.visible=false;mesh.renderOrder=options.order??80;\n source.parent.add(mesh);\n return mesh;\n}\nfunction setTriangles(mesh,triangles,lower,upper,depthOffset=0){\n const positions=[],indices=[],weights=[],joints=[];\n const push=v=>{indices.push(positions.length/3);positions.push(v[0],v[1],v[2]+depthOffset);joints.push(...v.slice(3,7));weights.push(...v.slice(7,11));};\n for(const tri of triangles){\n  const polygon=slice(slice(tri,lower,true),upper,false);\n  for(let t=1;t+1<polygon.length;t++){push(polygon[0]);push(polygon[t]);push(polygon[t+1]);}\n }\n const geo=new T.BufferGeometry();\n geo.setAttribute('position',new T.Float32BufferAttribute(positions,3));\n geo.setAttribute('skinIndex',new T.Uint16BufferAttribute(joints,4));\n geo.setAttribute('skinWeight',new T.Float32BufferAttribute(weights,4));\n geo.setIndex(indices);\n mesh.geometry.dispose();mesh.geometry=geo;mesh.visible=indices.length>0;\n}\nexport function installSmileExpression(rig) {\n const byName=new Map();rig.traverse(o=>{if(o.isSkinnedMesh)byName.set(o.material.name,o);});\n const skin=byName.get('Bake'),white=byName.get('eyeball'),pupil=byName.get('eye');\n if(!skin||!white||!pupil)throw Error('SMILE source eyes or baked color missing');\n for(const o of [skin,white,pupil])liftBakedColor(o);\n const w=sourceTriangles(white),p=sourceTriangles(pupil);\n const opening=segment(white,'SMILE open iris background',null);\n const iris=segment(pupil,'SMILE open pupils',null);\n const upper=segment(white,'SMILE upper eyelids',0xc17b4b);\n const lower=segment(white,'SMILE lower eyelids',0xce8754);\n const seam=segment(white,'SMILE closed-eye crease',0x643421,{order:81});\n const pieces=[opening,iris,upper,lower,seam];\n let previous=-1;\n return {update(time){\n  const amount=smileBlinkAt(time);\n  if(Math.abs(amount-previous)<.00015)return;\n  previous=amount;\n  if(amount===0){white.visible=pupil.visible=true;for(const part of pieces)part.visible=false;return;}\n  white.visible=pupil.visible=false;\n  const bottom=-.19*(1-amount)-.006*amount,top=.29*(1-amount)+.008*amount;\n  const shut=amount>=.987;\n  setTriangles(upper,w,top,1);\n  setTriangles(lower,w,-1,bottom);\n  if(shut){opening.visible=iris.visible=false;setTriangles(seam,w,bottom,top,.006);}\n  else {seam.visible=false;setTriangles(opening,w,bottom,top);setTriangles(iris,p,bottom,top);}\n }};\n}\n",encoding="utf-8")
for path,edits in [
 ("index.html",[("series-viewer.js?v=16","series-viewer.js?v=17")]),
 ("series-viewer.js",[("series-smile.js?v=1","series-smile.js?v=2")]),
 ("smile-preview.html",[("smile-preview.js?v=1","smile-preview.js?v=2"),("./?v=smile1","./?v=smileblink1")]),
 ("smile-preview.js",[("series-smile.js?v=1","series-smile.js?v=2")]),
 ("series-smile.js",[
  ("import * as T from './vendor/three.js';","import * as T from './vendor/three.js';\nimport {installSmileExpression} from './smile-expression.js?v=1';"),
  (" const bodyMixer=sourceMixer(character,spec.body,rig);"," const expression=installSmileExpression(rig);\n const bodyMixer=sourceMixer(character,spec.body,rig);"),
  ("sweep.apply(0);bodyMixer.update(0);titleMixer.update(0);","sweep.apply(0);bodyMixer.update(0);titleMixer.update(0);expression.update(0);"),
  ("bodyMixer.update(dt);titleMixer.update(dt);","bodyMixer.update(dt);titleMixer.update(dt);expression.update(elapsed);")
 ]),
]:
 f=root/path
 content=f.read_text(encoding="utf-8")
 for before,after in edits:
  content=one(content,before,after)
 f.write_text(content,encoding="utf-8")
