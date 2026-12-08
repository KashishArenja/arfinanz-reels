// AR Finanz story-ad renderer: runs in a browser tab, draws scenes on a canvas and records them.
window.ARAD = async function(spec, imgs){
  const W=1080,H=1920,FPS=30, cv=document.createElement('canvas'); cv.width=W; cv.height=H;
  cv.style.cssText='position:fixed;left:0;top:0;width:270px;height:480px;z-index:999999;background:#000';
  document.body.appendChild(cv); const g=cv.getContext('2d');
  const NAVY='#003366', GOLD='#F5B301';
  const cover=(im,z,dx,dy,a)=>{const s=Math.max(W/im.width,H/im.height)*z,w=im.width*s,h=im.height*s;g.globalAlpha=a;g.drawImage(im,(W-w)/2+dx,(H-h)/2+dy,w,h);g.globalAlpha=1;};
  const rr=(x,y,w,h,r)=>{g.beginPath();g.moveTo(x+r,y);g.arcTo(x+w,y,x+w,y+h,r);g.arcTo(x+w,y+h,x,y+h,r);g.arcTo(x,y+h,x,y,r);g.arcTo(x,y,x+w,y,r);g.closePath();};
  function caption(t){ if(!t) return; g.font='800 74px Montserrat, "Arial Black", Arial, sans-serif'; g.textAlign='center'; g.textBaseline='middle';
    const words=t.split(' '), lines=[]; let l=''; for(const w of words){ const tt=l?l+' '+w:w; if(g.measureText(tt).width>900&&l){lines.push(l);l=w;} else l=tt; } lines.push(l);
    const y0=H*0.6-(lines.length-1)*46; lines.forEach((ln,i)=>{ g.lineWidth=14; g.strokeStyle='rgba(0,0,0,.55)'; g.lineJoin='round'; g.strokeText(ln,W/2,y0+i*92); g.fillStyle='#fff'; g.shadowColor='rgba(0,0,0,.6)'; g.shadowBlur=18; g.fillText(ln,W/2,y0+i*92); g.shadowBlur=0; }); }
  function phone(im,t,a){ g.globalAlpha=a; const pw=720,ph=1480,px=(W-pw)/2,py=200;
    g.fillStyle='#0b1a2e'; rr(px-22,py-22,pw+44,ph+44,90); g.fill(); g.save(); rr(px,py,pw,ph,70); g.clip(); g.fillStyle='#fff'; g.fillRect(px,py,pw,ph);
    const s=pw/im.width; g.drawImage(im,px,py-Math.min(t*40,60),pw,im.height*s); g.restore(); g.globalAlpha=1; }
  function endcard(e,t){ g.fillStyle=NAVY; g.fillRect(0,0,W,H); const a=Math.min(1,t/0.4); g.globalAlpha=a;
    if(imgs.logo){const lw=360,lh=imgs.logo.height*lw/imgs.logo.width; g.drawImage(imgs.logo,(W-lw)/2,430,lw,lh);}
    g.textAlign='center'; g.textBaseline='middle'; g.fillStyle='#fff'; g.font='800 96px Montserrat, "Arial Black", Arial, sans-serif'; e.title.forEach((l,i)=>g.fillText(l,W/2,860+i*110));
    g.fillStyle=GOLD; rr(W/2-330,1120+ (e.title.length-1)*110,660,140,70); g.fill(); g.fillStyle=NAVY; g.font='800 64px Montserrat, Arial, sans-serif'; g.fillText(e.url,W/2,1190+(e.title.length-1)*110);
    g.fillStyle='rgba(255,255,255,.85)'; g.font='600 46px Montserrat, Arial, sans-serif'; e.sub.forEach((l,i)=>g.fillText(l,W/2,1420+(e.title.length-1)*110+i*64)); g.globalAlpha=1; }
  const T=spec.scenes.reduce((s,x)=>s+x.d,0); let starts=[],acc=0; for(const s of spec.scenes){starts.push(acc);acc+=s.d;}
  function draw(t){ g.fillStyle='#000'; g.fillRect(0,0,W,H);
    let i=starts.findLastIndex(s=>s<=t); if(i<0)i=0; const sc=spec.scenes[i], lt=t-starts[i];
    const paint=(sc,lt,a)=>{ if(sc.img){const im=imgs[sc.img]; const p=lt/sc.d; cover(im,1.04+0.08*p,(sc.pan||0)*p*40,0,a);} 
      else if(sc.screens){ g.globalAlpha=a; g.fillStyle=NAVY; g.fillRect(0,0,W,H); g.globalAlpha=1; const k=Math.min(sc.screens.length-1,Math.floor(lt/(sc.d/sc.screens.length))); const lt2=lt-k*sc.d/sc.screens.length; phone(imgs[sc.screens[k]],lt2,a);} 
      else if(sc.end){ endcard(sc.end,lt); } };
    paint(sc,lt,1);
    if(i>0 && lt<0.35 && !sc.end){ /* crossfade from previous */ const pv=spec.scenes[i-1]; g.save(); paint(pv,pv.d+lt,1-lt/0.35); g.restore(); }
    if(sc.caps){ const per=sc.d/sc.caps.length; caption(sc.caps[Math.min(sc.caps.length-1,Math.floor(lt/per))]); }
  }
  window.ARAD_DRAW=draw;
  if(spec.preview!=null){ draw(spec.preview); return cv; }
  const mt=['video/mp4;codecs=avc1.640028','video/mp4','video/webm;codecs=vp9','video/webm'].find(m=>MediaRecorder.isTypeSupported(m));
  const st=cv.captureStream(FPS), rec=new MediaRecorder(st,{mimeType:mt,videoBitsPerSecond:8e6}), chunks=[];
  rec.ondataavailable=e=>e.data.size&&chunks.push(e.data);
  const done=new Promise(r=>rec.onstop=r); rec.start(250); const t0=performance.now();
  await new Promise(res=>{ const tick=()=>{ const t=(performance.now()-t0)/1000; if(t>=T){draw(T-0.001);res();return;} draw(t); requestAnimationFrame(tick); }; tick(); });
  await new Promise(r=>setTimeout(r,300)); rec.stop(); await done; cv.remove();
  return new Blob(chunks,{type:mt.split(';')[0]});
};
