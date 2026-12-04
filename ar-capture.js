(() => {
  const home = document.documentElement;
  if (!home.classList.contains('fhy-kiosk')) return;
  const host = document.getElementById('view');
  const layer = document.createElement('section');
  layer.className='fhy-capture'; layer.hidden=true; layer.setAttribute('aria-label','ถ่ายภาพ AR');
  layer.innerHTML='<p class="fhy-rec-time" hidden></p><div class="fhy-capture-dock" hidden><button class="fhy-shutter" type="button" aria-label="แตะถ่ายรูป กดค้างอัดวิดีโอ"><span></span></button><p class="fhy-capture-hint">แตะถ่ายรูป · กดค้างอัดวิดีโอ</p></div><div class="fhy-capture-result" hidden><span class="fhy-result-label" role="status"></span><button class="fhy-save" type="button">บันทึก / แชร์</button><button class="fhy-dismiss" type="button">ปิด</button></div>';
  document.body.append(layer);
  const $ = (s) => layer.querySelector(s);
  const dock=$('.fhy-capture-dock'),shutter=$('.fhy-shutter'),hint=$('.fhy-capture-hint'),timer=$('.fhy-rec-time');
  const result=$('.fhy-capture-result'),label=$('.fhy-result-label'),save=$('.fhy-save');
  const output=document.createElement('canvas'),ctx=output.getContext('2d',{alpha:false});
  const photoHint='แตะถ่ายรูป · กดค้างอัดวิดีโอ';
  let hideTimer,holdTimer,press=null,pending='',work=false,file=null,rec=null,stream=null,parts=[],startTime=0,lastFrame=-Infinity,finalizing=false,aspect=0,toastTimer=0;

  const live=()=>home.classList.contains('fhy-live')&&!document.hidden;
  const videoSupported=()=>typeof output.captureStream==='function'&&typeof MediaRecorder==='function';
  function reveal(){
    if(!live()||!result.hidden||rec||finalizing)return;
    layer.hidden=false;dock.hidden=false;
    clearTimeout(hideTimer);hideTimer=setTimeout(()=>{if(!press&&!rec&&!pending&&!work)dock.hidden=true;},3800);
  }
  function toast(text){
    hint.textContent=text;hint.hidden=false;layer.hidden=false;dock.hidden=false;
    clearTimeout(toastTimer);toastTimer=setTimeout(()=>{hint.textContent=photoHint;if(!press&&!rec&&!pending&&!work)dock.hidden=true;},2750);
  }
  function show(blob){
    const mime=blob.type.split(';')[0]||'video/mp4';
    const ext=mime==='image/png'?'png':mime.includes('webm')?'webm':'mp4';
    const name='FHY-AR-'+new Date().toISOString().replace(/[:.]/g,'-')+'.'+ext;
    try{file=new File([blob],name,{type:mime});}catch{file={blob,name};}
    layer.hidden=false;dock.hidden=true;label.textContent=ext==='png'?'ภาพ AR':'วิดีโอ AR';
    result.hidden=false;
  }
  save.addEventListener('click',async()=>{
    if(!file)return;
    let canShare=false;
    try{canShare=file instanceof File&&navigator.canShare?.({files:[file]})&&typeof navigator.share==='function';}catch{}
    if(canShare){
      try{await navigator.share({files:[file]});return;}catch(e){if(e.name==='AbortError')return;}
    }
    const url=URL.createObjectURL(file.blob||file);
    const a=document.createElement('a');a.href=url;a.download=file.name;
    document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),30000);
  });
  $('.fhy-dismiss').addEventListener('click',()=>{file=null;result.hidden=true;dock.hidden=true;});
  function updateRecording(on){
    layer.classList.toggle('is-recording',on);timer.hidden=!on;
    hint.hidden=on;
    if(on){timer.textContent='0:00';dock.hidden=false;layer.hidden=false;}
  }
  function stopRecording(){
    if(!rec)return;
    const active=rec;rec=null;finalizing=true;
    updateRecording(false);
    if(active.state!=='inactive'){try{active.stop();}catch{stream?.getTracks().forEach(t=>t.stop());stream=null;finalizing=false;toast('หยุดอัดวิดีโอไม่สำเร็จ');}}
  }
  function startRecording(now){
    if(!videoSupported()){toast('เบราว์เซอร์นี้ถ่ายรูปได้ แต่อัดวิดีโอไม่ได้');return;}
    const ua=navigator.userAgent||'',safari=/iPhone|iPad|iPod/.test(ua)||(/Safari/.test(ua)&&!/Chrome|Chromium|Edg|OPR/.test(ua));
    const choices=safari?['video/mp4','video/webm;codecs=vp8','video/webm','']:['video/webm;codecs=vp8','video/webm','video/mp4',''];
    try{
      stream=output.captureStream(30);
      let chosen;
      for(const type of choices){
        if(type&&MediaRecorder.isTypeSupported&&!MediaRecorder.isTypeSupported(type))continue;
        try{chosen=new MediaRecorder(stream,{...(type?{mimeType:type}:{}),videoBitsPerSecond:5000000});chosen.start();break;}
        catch{chosen=null;}
      }
      if(!chosen)throw Error('Recorder not supported');
      rec=chosen;parts=[];startTime=now;lastFrame=now;aspect=host.clientWidth/host.clientHeight;
      chosen.ondataavailable=e=>{if(e.data?.size)parts.push(e.data);};
      chosen.onerror=()=>{if(rec)stopRecording();};
      chosen.onstop=()=>{
        stream?.getTracks().forEach(t=>t.stop());stream=null;finalizing=false;
        const mime=chosen.mimeType||parts.find(b=>b.type)?.type||'video/mp4';
        const blob=new Blob(parts,{type:mime});parts=[];
        if(blob.size>0)show(blob);else toast('อัดวิดีโอไม่สำเร็จ ลองกดค้างอีกครั้ง');
      };
      updateRecording(true);
    }catch{
      stream?.getTracks().forEach(t=>t.stop());stream=null;rec=null;toast('อัดวิดีโอไม่ได้ในเบราว์เซอร์นี้');
    }
  }
  function takePhoto(){
    work=true;
    output.toBlob(blob=>{work=false;if(blob)show(blob);else toast('ถ่ายรูปไม่สำเร็จ');},'image/png');
  }
  function composite(ar,renderer){
    const box=host.getBoundingClientRect(),top=renderer.domElement;
    if(!box.width||!box.height||!top.width||!top.height)return false;
    const bg=ar.frameLock?ar.background:ar.video;
    // Wait until the paired camera buffer has a frame from this AR session.
    if(ar.frameLock?!ar.fhyHasCameraFrame:!bg?.videoWidth)return false;
    if(!bg||!(bg.width||bg.videoWidth)||!(bg.height||bg.videoHeight))return false;
    if(!rec){
      const factor=Math.min(2,1280/Math.max(box.width,box.height));
      const even=x=>Math.max(2,2*Math.round(x/2));
      const width=even(box.width*factor),height=even(box.height*factor);
      if(output.width!==width||output.height!==height){output.width=width;output.height=height;}
    }
    const sx=output.width/box.width,sy=output.height/box.height;
    function draw(source){
      const r=source.getBoundingClientRect();
      if(r.width>0&&r.height>0)ctx.drawImage(source,(r.left-box.left)*sx,(r.top-box.top)*sy,r.width*sx,r.height*sy);
    }
    ctx.fillStyle='#000';ctx.fillRect(0,0,output.width,output.height);
    if(!renderer.software)draw(bg); // The CPU canvas already contains the camera layer.
    draw(top);
    return true;
  }
  host.addEventListener('click',()=>{if(live())reveal();});
  shutter.addEventListener('contextmenu',e=>e.preventDefault());
  shutter.addEventListener('pointerdown',e=>{
    if(!live()||press||pending||work||finalizing||e.button!==0)return;
    e.preventDefault(); e.stopPropagation();
    clearTimeout(hideTimer);clearTimeout(toastTimer);press={id:e.pointerId,held:false};
    try{shutter.setPointerCapture(e.pointerId);}catch{}
    holdTimer=setTimeout(()=>{
      if(!press||!live())return;
      press.held=true;
      if(videoSupported())pending='video';else toast('เบราว์เซอร์นี้ถ่ายรูปได้ แต่อัดวิดีโอไม่ได้');
    },360);
  });
  function released(e,cancelled=false){
    if(!press||press.id!==e.pointerId)return;
    e.preventDefault();e.stopPropagation();
    const was=press;press=null;clearTimeout(holdTimer);
    if(rec){stopRecording();return;}
    if(finalizing)return;
    if(cancelled){pending='';reveal();return;}
    if(!was.held||pending==='video')pending='photo';
  }
  shutter.addEventListener('pointerup',e=>released(e));
  shutter.addEventListener('pointercancel',e=>released(e,true));
  shutter.addEventListener('lostpointercapture',e=>released(e,true));
  shutter.addEventListener('click',e=>{
    e.stopPropagation();
    if(e.detail===0&&live()&&!pending&&!work&&!finalizing&&!rec)pending='photo';
  });
  document.addEventListener('visibilitychange',()=>{
    if(!document.hidden)return;clearTimeout(holdTimer);press=null;pending='';stopRecording();dock.hidden=true;
  });
  window.addEventListener('pagehide',()=>{stopRecording();});
  window.fhyCapture={
    frame(ar,renderer,now){
      if(!ar?.active||ar.mode!=='camera'||!live()){
        if(rec)stopRecording();
        if(!live())dock.hidden=true;
        return;
      }
      if(!pending&&!rec)return;
      if(rec&&(now-startTime>=30000||Math.abs(host.clientWidth/host.clientHeight-aspect)>.22)){stopRecording();return;}
      if(rec&&now-lastFrame<32)return;
      try {
        if(!composite(ar,renderer))return;
        if(pending==='photo'){pending='';takePhoto();}
        if(pending==='video'){pending='';if(press?.held)startRecording(now);}
        if(rec){
          lastFrame=now;stream?.getVideoTracks()[0]?.requestFrame?.();
          const seconds=Math.floor((now-startTime)/1000);timer.textContent='0:'+String(seconds).padStart(2,'0');
        }
      }catch{pending='';if(rec)stopRecording();else toast('จับภาพ AR ไม่สำเร็จ');}
    }
  };
})();
