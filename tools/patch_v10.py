"""v10: iOS dayanıklılığı - açılış ekranı yalnızca kod hazırsa 'Dokun ve başla' der, JS kapalı önizlemede uyarı gösterir,
hataları ekrana yazar, dokunmayı click + touchend + pointerup ile dinler."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, 'src', 'index.template.html')
s = open(P, encoding='utf-8').read()
def rep(a, b):
    global s
    assert a in s, 'bulunamadı: ' + a[:80]
    s = s.replace(a, b, 1)
GAME_URL = 'https://claude.ai/artifact/V2XjnvUjH6GMYw6unS8cpK'
rep('<div class="spl-tap">Dokun ve başla</div><div class="spl-sub">Sesi açmayı unutma</div></div></div>',
    '<div class="spl-tap" id="splTap">Yükleniyor…</div><div class="spl-sub" id="splSub">Sesi açmayı unutma</div>'
    '<noscript><style>#splTap,#splSub,#splLogo{display:none}</style><div class="spl-ns">Bu önizleme ekranı oyun çalıştırmıyor.<br>'
    'Oyunu Safari ya da Chrome ile aç:<br><b>' + GAME_URL + '</b></div></noscript></div></div>\n'
    '<div id="errBox"></div>\n'
    '<script>/* erken hata yakalayıcı: ana kod çökerse ekranda göster */\n'
    'window.__errs=[];function __showErr(m){try{window.__errs.push(m);var b=document.getElementById("errBox");b.style.display="block";'
    'b.textContent="Bir hata oluştu, lütfen bu ekranın görüntüsünü gönder:\\n"+window.__errs.slice(-3).join("\\n");'
    'var t=document.getElementById("splTap");if(t&&!window.__ready)t.textContent="Oyun açılamadı";}catch(_){}}\n'
    'window.addEventListener("error",function(e){__showErr((e.message||"hata")+" @"+(e.lineno||"?")+":"+(e.colno||"?"));});\n'
    'window.addEventListener("unhandledrejection",function(e){__showErr("promise: "+(e.reason&&e.reason.message||e.reason));});\n'
    'setTimeout(function(){if(!window.__ready){var t=document.getElementById("splTap");if(t&&t.textContent.indexOf("Yükleniyor")===0)t.textContent="Yükleniyor… (yavaş açılıyor)";}},8000);\n'
    '</script>')
rep('#splash.hide{opacity:0;pointer-events:none}',
    '#splash.hide{opacity:0;pointer-events:none}\n'
    '.spl-ns{margin-top:14px;font-size:15px;line-height:1.45;color:#fff;background:rgba(0,0,0,.35);padding:10px 14px;border-radius:12px;word-break:break-all}\n'
    '#errBox{display:none;position:fixed;left:8px;right:8px;bottom:8px;z-index:99;white-space:pre-wrap;font:12px/1.35 monospace;color:#fff;background:rgba(150,20,30,.92);padding:8px 10px;border-radius:10px;max-height:40vh;overflow:auto}')
rep("$('splash').addEventListener('click',hideSplash);",
    "['click','touchend','pointerup'].forEach(ev=>$('splash').addEventListener(ev,e=>{if(ev==='touchend')e.preventDefault();hideSplash();},{passive:false}));")
rep("requestAnimationFrame(t=>{last=t;requestAnimationFrame(frame);});\n</script>",
    "requestAnimationFrame(t=>{last=t;requestAnimationFrame(frame);});\nwindow.__ready=1;$('splTap').textContent='Dokun ve başla';\n</script>")
# hideSplash: ses açma hatası açılışı asla engellemesin
rep("const hideSplash=()=>{const sp=$('splash');if(sp.classList.contains('hide'))return;sp.classList.add('hide');unlockAudio();",
    "const hideSplash=()=>{const sp=$('splash');if(sp.classList.contains('hide'))return;sp.classList.add('hide');try{unlockAudio();}catch(_){}")
open(P, 'w', encoding='utf-8').write(s); print('v10 yaması tamam')
