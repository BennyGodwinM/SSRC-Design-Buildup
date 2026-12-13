(function(){
const r=document.documentElement,k='ssrc-theme';let t=localStorage.getItem(k)||'dark';r.dataset.theme=t;
document.addEventListener('DOMContentLoaded',()=>{
 const b=document.getElementById('tg');if(b){b.textContent=t==='dark'?'LIGHT':'DARK';b.onclick=()=>{t=t==='dark'?'light':'dark';r.dataset.theme=t;localStorage.setItem(k,t);b.textContent=t==='dark'?'LIGHT':'DARK';window.dispatchEvent(new Event('themechange'))}}
 const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}}),{threshold:.12});
 document.querySelectorAll('.rv,figure svg').forEach(e=>io.observe(e));
 const links=[...document.querySelectorAll('aside.toc a[href^="#"]')];
 if(links.length){const so=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){links.forEach(l=>l.classList.toggle('on',l.getAttribute('href')==='#'+e.target.id))}}),{rootMargin:'-20% 0px -70% 0px'});
 document.querySelectorAll('section[id]').forEach(s=>so.observe(s))}
});
})();
window.cssv=n=>getComputedStyle(document.documentElement).getPropertyValue(n).trim();
