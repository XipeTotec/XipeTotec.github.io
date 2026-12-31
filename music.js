/* Soundtrack for the smoking games. Off until the player taps #mus; one on/off choice is kept for all of them.
   Plays the listed files from /music in order, then starts again. Streams them, so long tracks don't fill a phone's memory.
   <script src="/music.js?v=2" data-tracks="file-one file-two"></script> */
(function(){
  "use strict";
  var me=document.currentScript,btn=document.getElementById("mus");
  if(!btn||!me.dataset.tracks)return;
  var KEY="xp-music",T=me.dataset.tracks.split(" "),at=0,on=false,wait=false,fails=0,au=new Audio();
  au.preload="none";au.volume=.5;
  try{on=localStorage.getItem(KEY)==="on"}catch(e){}
  var st=document.createElement("style");
  st.textContent="#mus{display:inline-grid;place-items:center;flex:none;min-width:36px;min-height:36px;padding:0;color:#a8a18c;cursor:pointer}#mus svg{width:18px;height:18px;display:block}#mus[aria-pressed=true]{color:#e8b13a}#mus[aria-pressed=true] .x{display:none}#mus.wait{opacity:.5}#mus:focus-visible{outline:2px solid #e8b13a;outline-offset:2px}";
  document.head.appendChild(st);
  btn.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 18V6l10-2v12"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="16.5" cy="16" r="2.5"/><path class="x" d="M3 3l18 18"/></svg>';
  function draw(){btn.setAttribute("aria-pressed",on);btn.classList.toggle("wait",on&&wait);btn.title=on?"Music on":"Music off"}
  function off(why){on=false;wait=false;au.pause();draw();btn.title=why}
  // Needs a tap or key press first: browsers block sound until then.
  function play(){
    if(!on||document.hidden)return;
    if(!au.src)au.src="/music/"+T[at]+".mp3";
    if(au.readyState<3)wait=true;
    draw();
    var p=au.play();if(p)p.catch(function(){});
  }
  function next(){at=(at+1)%T.length;au.src="/music/"+T[at]+".mp3";play()}
  au.addEventListener("playing",function(){wait=false;fails=0;draw()});
  au.addEventListener("waiting",function(){wait=true;draw()});
  au.addEventListener("ended",next);
  au.addEventListener("error",function(){
    if(!on)return;
    if(++fails<T.length)next();else{fails=0;au.removeAttribute("src");off("Music could not load. Tap to try again")}
  });
  // A page can change its tracks as it goes: window.xpMusic(["file-one","file-two"]). Fades out, then starts the new one.
  var fade=0;
  window.xpMusic=function(l){
    if(l[0]===T[at]&&l.length===T.length)return;
    T=l;at=0;clearInterval(fade);
    if(!on||au.paused){au.removeAttribute("src");au.volume=.5;if(on)play();return}
    fade=setInterval(function(){
      if(au.volume>.05)au.volume=Math.max(0,au.volume-.05);
      else{clearInterval(fade);au.volume=.5;if(on){au.src="/music/"+T[0]+".mp3";play()}else au.removeAttribute("src")}
    },70);
  };
  btn.addEventListener("click",function(){
    on=!on;try{localStorage.setItem(KEY,on?"on":"off")}catch(e){}
    if(on)play();else{wait=false;au.pause();draw()}
  });
  function first(e){
    if(e.target&&e.target.closest&&e.target.closest("#mus"))return;
    if(on&&au.paused)play();
    if(!on||!au.paused){removeEventListener("click",first,true);removeEventListener("keydown",first,true)}
  }
  addEventListener("click",first,true);addEventListener("keydown",first,true);
  document.addEventListener("visibilitychange",function(){if(document.hidden)au.pause();else if(on&&au.src)play()});
  draw();
})();
