/* Bkam shared runtime: build check, colour mode, splash, favourites counter, price alert */
(function(){
var TAG=document.currentScript;var BUILD=(TAG&&TAG.getAttribute('data-build'))||'';
window.__BKAM_BUILD=BUILD;
try{if(sessionStorage.getItem('bkam.buildChk')!=='1'){fetch('/build.json',{cache:'no-store'}).then(function(r){return r.json();}).then(function(j){if(j&&j.build&&j.build!==BUILD){sessionStorage.setItem('bkam.buildChk','1');location.reload();}}).catch(function(){});}}catch(e){}
try{var m=localStorage.getItem('bkam.mode');if(m==='dark')document.documentElement.setAttribute('data-dr-mode','dark');else if(m==='light')document.documentElement.setAttribute('data-dr-mode','light');else if(window.matchMedia('(prefers-color-scheme: dark)').matches)document.documentElement.setAttribute('data-dr-mode','dark');}catch(e){}
try{var ref=document.referrer||'';if(ref.indexOf(location.origin)===0)document.documentElement.className+=' no-splash';}catch(e){}
})();
(function(){var D={'0':'٠','1':'١','2':'٢','3':'٣','4':'٤','5':'٥','6':'٦','7':'٧','8':'٨','9':'٩'};
function upd(){try{var a=JSON.parse(localStorage.getItem('bkam.favs')||'[]');var b=document.getElementById('favN');if(!b)return;if(!a.length){b.hidden=true;b.textContent='';return;}b.hidden=false;b.textContent=(a.length>9?'9+':String(a.length)).replace(/[0-9]/g,function(c){return D[c];});}catch(e){}}
upd();window.addEventListener('storage',upd);window.addEventListener('focus',upd);document.addEventListener('visibilitychange',upd);setTimeout(upd,400);
function priceAlert(){try{
  fetch('/changes.json').then(function(r){return r.json();}).then(function(j){
    var ids={};((j.up||[]).concat(j.down||[])).forEach(function(a){ids[String(a[0])]=1;});
    var f=JSON.parse(localStorage.getItem('bkam.favs')||'[]');
    var hit=f.filter(function(id){return ids[String(id)];});
    var seen=localStorage.getItem('bkam.favSeen')||'';
    var link=document.querySelector('.bnav a[data-k="fav"]');
    if(!link)return;
    if(hit.length&&seen!==j.date){link.classList.add('has-alert');}else{link.classList.remove('has-alert');}
  }).catch(function(){});
}catch(e){}}
priceAlert();setTimeout(priceAlert,700);window.addEventListener('focus',priceAlert);})();

/* Bkam — عدّاد زوار مجاني (Google Analytics 4) */
(function(){try{
var GA_ID='G-QJ7KYT7Q13';
if(!GA_ID)return;
var s=document.createElement('script');s.async=true;
s.src='https://www.googletagmanager.com/gtag/js?id='+GA_ID;
document.head.appendChild(s);
window.dataLayer=window.dataLayer||[];
window.gtag=function(){window.dataLayer.push(arguments);};
window.gtag('js',new Date());
window.gtag('config',GA_ID,{anonymize_ip:true});
}catch(e){}})();
