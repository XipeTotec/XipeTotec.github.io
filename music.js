/* Looping theme music for the smoking games. Off until the player taps #mus; one on/off choice is kept for all of them.
   <script src="/music.js" data-track="file name in /music" data-loop="loop length in 44.1 kHz samples"></script> */
(function(){
  "use strict";
  var me=document.currentScript,btn=document.getElementById("mus"),AC=window.AudioContext||window.webkitAudioContext;
  if(!btn)return;
  if(!AC){btn.hidden=true;return}
  var KEY="xp-music",PAD=.5,LEN=me.dataset.loop/44100,URL="/music/"+me.dataset.track+".mp3",VOL=.45;
  var on=false,ac=null,gain=null,src=null,buf=null,loading=false;
  try{on=localStorage.getItem(KEY)==="on"}catch(e){}
  var st=document.createElement("style");
  st.textContent="#mus{display:inline-grid;place-items:center;flex:none;min-width:36px;min-height:36px;padding:0;color:#a8a18c;cursor:pointer}#mus svg{width:18px;height:18px;display:block}#mus[aria-pressed=true]{color:#e8b13a}#mus[aria-pressed=true] .x{display:none}#mus.wait{opacity:.5}#mus:focus-visible{outline:2px solid #e8b13a;outline-offset:2px}";
  document.head.appendChild(st);
  btn.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 18V6l10-2v12"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="16.5" cy="16" r="2.5"/><path class="x" d="M3 3l18 18"/></svg>';
  function draw(){btn.setAttribute("aria-pressed",on);btn.classList.toggle("wait",on&&loading);btn.title=on?"Music on":"Music off"}
  function decode(a){return new Promise(function(ok,no){var p=ac.decodeAudioData(a,ok,no);if(p&&p.catch)p.catch(no)})}
  function begin(){
    if(!on||!buf||src)return;
    src=ac.createBufferSource();src.buffer=buf;src.loop=true;src.loopStart=PAD;src.loopEnd=PAD+LEN;src.connect(gain);
    gain.gain.setValueAtTime(0,ac.currentTime);gain.gain.linearRampToValueAtTime(VOL,ac.currentTime+.08);
    src.start(0,PAD);
  }
  // Needs a tap or key press first: browsers block sound until then.
  function play(){
    if(!ac){ac=new AC();gain=ac.createGain();gain.connect(ac.destination)}
    if(!document.hidden)ac.resume();
    if(buf){begin();return}
    if(loading)return;
    loading=true;draw();
    fetch(URL).then(function(r){if(!r.ok)throw 0;return r.arrayBuffer()}).then(decode).then(function(b){buf=b;loading=false;draw();begin()})
      .catch(function(){loading=false;on=false;draw();btn.title="Music could not load. Tap to try again"});
  }
  function stop(){if(src){try{src.stop()}catch(e){}src.disconnect();src=null}if(ac)ac.suspend()}
  btn.addEventListener("click",function(){
    on=!on;try{localStorage.setItem(KEY,on?"on":"off")}catch(e){}
    draw();if(on)play();else stop();
  });
  function first(e){
    if(e.target&&e.target.closest&&e.target.closest("#mus"))return;
    if(on)play();
    if(!on||(ac&&ac.state==="running")){removeEventListener("click",first,true);removeEventListener("keydown",first,true)}
  }
  addEventListener("click",first,true);addEventListener("keydown",first,true);
  document.addEventListener("visibilitychange",function(){if(!ac)return;if(document.hidden)ac.suspend();else if(on)ac.resume()});
  draw();
})();
