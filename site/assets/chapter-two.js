/* Chapter Two · Founding 50 (v4) · page motion. External file (no inline script needed). */
(function(){
"use strict";
var root=document.documentElement;
var reduce=!!(window.matchMedia&&matchMedia("(prefers-reduced-motion: reduce)").matches);
var fine=!!(window.matchMedia&&matchMedia("(hover:hover) and (pointer:fine)").matches);
try{
root.classList.add("c2-js","c2-anim");

/* 50 founding dots: stagger index for the ripple */
var dots=document.querySelectorAll("#dots i");
for(var i=0;i<dots.length;i++){dots[i].style.setProperty("--i",i);}

/* count-ups */
function fmt(n){return String(n).replace(/\B(?=(\d{3})+(?!\d))/g,",");}
function count(el,delay){
  var to=+el.getAttribute("data-c2-to"),from=+(el.getAttribute("data-c2-from")||0),suf=el.getAttribute("data-c2-suffix")||"";
  if(reduce||isNaN(to)){el.textContent=fmt(to)+suf;return;}
  el.textContent=fmt(from)+suf;
  setTimeout(function(){
    var t0=null,dur=1700;
    function step(t){if(!t0)t0=t;var p=Math.min(1,(t-t0)/dur);var e=p>=1?1:1-Math.pow(2,-10*p);el.textContent=fmt(Math.round(from+(to-from)*e))+suf;if(p<1)requestAnimationFrame(step);}
    requestAnimationFrame(step);
  },delay||0);
}

/* hero spot counter runs with the dot ripple */
var heroCount=document.querySelector(".c2-spots [data-c2-to]");
if(heroCount)count(heroCount,1150);

/* scroll reveals */
var els=[].slice.call(document.querySelectorAll(".c2-rv"));
function reveal(el){
  if(el.classList.contains("is-in"))return;
  el.classList.add("is-in","in");
  var cs=el.querySelectorAll("[data-c2-to]");
  for(var k=0;k<cs.length;k++)count(cs[k],350+k*140);
}
if(reduce||!("IntersectionObserver" in window)){els.forEach(reveal);}
else{
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){reveal(e.target);io.unobserve(e.target);}});},{threshold:0.12,rootMargin:"0px 0px -6% 0px"});
  els.forEach(function(el){io.observe(el);});
  /* safety nets: nothing stays hidden */
  var sweep=function(){els.forEach(function(el){if(el.classList.contains("is-in"))return;var r=el.getBoundingClientRect();if(r.top<innerHeight*0.98)reveal(el);});};
  setTimeout(sweep,1400);
  window.addEventListener("scroll",function(){if(sweep.t)return;sweep.t=setTimeout(function(){sweep.t=0;sweep();},250);},{passive:true});
  window.addEventListener("load",function(){setTimeout(sweep,300);});
}

/* cursor spotlight on cards and domain cells */
if(fine&&!reduce){
  [].slice.call(document.querySelectorAll(".c2-card,.c2-domain")).forEach(function(el){
    el.addEventListener("pointermove",function(e){var r=el.getBoundingClientRect();el.style.setProperty("--mx",(e.clientX-r.left)+"px");el.style.setProperty("--my",(e.clientY-r.top)+"px");},{passive:true});
  });
  /* gentle parallax: hero art drifts a little slower than the copy (homepage feel) */
  var art=document.querySelector(".c2-hero-art"),ticking=false;
  if(art){window.addEventListener("scroll",function(){if(ticking)return;ticking=true;requestAnimationFrame(function(){ticking=false;var y=window.scrollY||0;if(y<innerHeight*1.4){art.style.transform="translate3d(0,"+(y*0.08).toFixed(1)+"px,0)";}});},{passive:true});}
}

/* SMIL sparks off for reduced motion */
if(reduce){[].slice.call(document.querySelectorAll(".c2-ill .spark")).forEach(function(s){s.parentNode.removeChild(s);});}

/* generic tab switcher (workspace screens) */
function tabset(tabs,panes,onSel){
  function sel(k,focus){
    tabs.forEach(function(t,i){var on=i===k;t.classList.toggle("is-on",on);t.setAttribute("aria-selected",on?"true":"false");t.tabIndex=on?0:-1;if(on&&focus)t.focus();});
    panes.forEach(function(p,i){p.classList.toggle("is-on",i===k);p.setAttribute("aria-hidden",i===k?"false":"true");});
    if(onSel)onSel(k);
  }
  tabs.forEach(function(t,i){
    t.addEventListener("click",function(){sel(i,false);if(t._user)t._user();});
    t.addEventListener("keydown",function(e){var k=null;if(e.key==="ArrowRight"||e.key==="ArrowDown")k=(i+1)%tabs.length;else if(e.key==="ArrowLeft"||e.key==="ArrowUp")k=(i-1+tabs.length)%tabs.length;else if(e.key==="Home")k=0;else if(e.key==="End")k=tabs.length-1;if(k!==null){e.preventDefault();sel(k,true);if(t._user)t._user();}});
  });
  panes.forEach(function(p,i){p.setAttribute("aria-hidden",i===0?"false":"true");});
  return sel;
}
function autoCycle(box,tabs,sel,dur){
  if(reduce||!("IntersectionObserver" in window))return;
  var cur=0,timer=0,visible=false,stopped=false;
  box.style.setProperty("--oc-dur",dur+"ms");
  function next(){if(stopped||!visible)return;cur=(cur+1)%tabs.length;sel(cur,false);restart();}
  function restart(){clearTimeout(timer);if(stopped||!visible)return;box.classList.remove("auto");void box.offsetWidth;box.classList.add("auto");timer=setTimeout(next,dur);}
  function stop(){stopped=true;clearTimeout(timer);box.classList.remove("auto");}
  tabs.forEach(function(t,i){t._user=function(){cur=i;stop();};});
  var io2=new IntersectionObserver(function(es){es.forEach(function(e){visible=e.isIntersecting;if(visible)restart();else{clearTimeout(timer);box.classList.remove("auto");}});},{threshold:0.35});
  io2.observe(box);
}
[].slice.call(document.querySelectorAll("[data-tabs]")).forEach(function(box){
  var tabs=[].slice.call(box.querySelectorAll(".c2-tab")),panes=[].slice.call(box.querySelectorAll(".c2-pane"));
  if(!tabs.length)return;var sel=tabset(tabs,panes);autoCycle(box,tabs,sel,6500);
});
[].slice.call(document.querySelectorAll("[data-oc]")).forEach(function(box){
  var tabs=[].slice.call(box.querySelectorAll(".c2-oc-item")),panes=[].slice.call(box.querySelectorAll(".c2-oc-fig"));
  if(!tabs.length)return;var sel=tabset(tabs,panes);autoCycle(box,tabs,sel,7000);
});

/* copy email (as in v30) */
  var btn=document.querySelector(".c2-copy"),status=document.getElementById("c2-copy-status");
  if(btn){
    btn.hidden=false;
    var label=btn.querySelector("span");
    btn.addEventListener("click",function(){
      var v=btn.getAttribute("data-copy");
      var done=function(){btn.classList.add("done");label.textContent="Copied";if(status)status.textContent="Email address copied";setTimeout(function(){btn.classList.remove("done");label.textContent="Copy email";if(status)status.textContent="";},2200);};
      var fallback=function(){var ta=document.createElement("textarea");ta.value=v;ta.setAttribute("readonly","");ta.style.position="fixed";ta.style.opacity="0";document.body.appendChild(ta);ta.select();try{document.execCommand("copy");}catch(e){}document.body.removeChild(ta);done();};
      if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(v).then(done,fallback);}else{fallback();}
    });
  }
}catch(err){
  root.classList.remove("c2-js","c2-anim");
}
})();
