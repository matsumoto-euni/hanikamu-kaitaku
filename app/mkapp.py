# ゲーム本体(hex.html)からアプリ用 www/ を作る
import shutil,os
s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'src','game.html'),encoding='utf-8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,a[:80]
    s=s.replace(a,b)
rep('<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">',
    '<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">')
rep("@media (prefers-reduced-motion:reduce)","""body{padding-left:env(safe-area-inset-left);padding-right:env(safe-area-inset-right)}
.wrap{padding-top:calc(12px + env(safe-area-inset-top))!important}
@media (prefers-reduced-motion:reduce)""")
# 通信ライブラリは同梱（オフラインでも読み込める）
rep("const PJS=window.__peerjs||'https://cdn.jsdelivr.net/npm/peerjs@1.5.4/dist/peerjs.min.js';","const PJS='peerjs.min.js';")
# 招待リンクはウェブ版のURL（アプリを入れていない相手もブラウザで参加できる）
WEB="https://matsumoto-euni.github.io/hanikamu-kaitaku/"
assert s.count("location.origin+location.pathname+'?room='")==2
s=s.replace("location.origin+location.pathname+'?room='","'"+WEB+"?room='")
# 振動（建設・サイコロ・勝利など）
rep("document.addEventListener('dblclick',e=>e.preventDefault(),{passive:false});\n}","""document.addEventListener('dblclick',e=>e.preventDefault(),{passive:false});
(function(){const C=window.Capacitor,H=C&&C.Plugins&&C.Plugins.Haptics;if(!H||typeof SFX==='undefined')return;
const w=(k,f)=>{const o=SFX[k];if(o)SFX[k]=function(){try{f()}catch(e){}return o.apply(this,arguments)}};
const im=s=>()=>H.impact({style:s}),no=t=>()=>H.notification({type:t});
w('build',im('MEDIUM'));w('dice',im('LIGHT'));w('fanfare',no('SUCCESS'));w('rob',im('HEAVY'));w('win',no('SUCCESS'));w('lose',no('WARNING'));})();
}""")
os.makedirs('www',exist_ok=True)
open('www/index.html','w',encoding='utf-8').write(s)
shutil.copy('node_modules/peerjs/dist/peerjs.min.js','www/peerjs.min.js')
print('www ok',len(s))
