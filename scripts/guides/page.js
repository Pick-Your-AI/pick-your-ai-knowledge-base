// Theme switch and section list for the generated guide pages.
{const r=document.documentElement,b=document.getElementById('theme'),m=matchMedia('(prefers-color-scheme: dark)');
const dark=()=>r.dataset.theme?r.dataset.theme==='dark':m.matches;
const label=()=>{b.textContent=dark()?'Switch to light mode':'Switch to dark mode'};
try{const s=localStorage.getItem('pya-theme');if(s)r.dataset.theme=s}catch(e){}
b.onclick=()=>{r.dataset.theme=dark()?'light':'dark';try{localStorage.setItem('pya-theme',r.dataset.theme)}catch(e){}label()};
m.addEventListener('change',label);new MutationObserver(label).observe(r,{attributes:true,attributeFilter:['data-theme']});label()}
{const u=document.querySelector('nav ul');for(const s of document.querySelectorAll('main section')){const l=document.createElement('li'),a=document.createElement('a');a.href='#'+s.id;a.textContent=s.querySelector('h2').textContent;l.append(a);u.append(l)}}
