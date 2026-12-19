# ウェブ版のゲーム本体（リポジトリ直下の index.html）からアプリ用 www/ を作る。
# ゲームの中身はウェブ版と同じ 1 本だけを直す。アプリ用の違いはここで差し替える。
import os, re, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'index.html')
WWW = os.path.join(HERE, 'www')
FONT_PKG = os.path.join(HERE, 'node_modules', '@fontsource', 'm-plus-rounded-1c')
WEB = "https://matsumoto-euni.github.io/hanikamu-kaitaku/"

s = open(SRC, encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80])
    s = s.replace(a, b)


def drop_line(prefix):
    """prefix で始まる行を 1 行だけ消す"""
    global s
    lines = s.split('\n')
    hit = [i for i, l in enumerate(lines) if l.startswith(prefix)]
    assert len(hit) == 1, (len(hit), prefix)
    del lines[hit[0]]
    s = '\n'.join(lines)


# ホーム画面に追加（PWA）用の設定はアプリでは使わない
for p in ['<link rel="manifest"', '<link rel="apple-touch-icon"', '<link rel="icon"',
          '<meta name="apple-mobile-web-app-capable"', '<meta name="mobile-web-app-capable"',
          '<meta name="apple-mobile-web-app-status-bar-style"', '<meta name="apple-mobile-web-app-title"',
          '<meta name="claude:search"']:
    drop_line(p)
drop_line("if('serviceWorker' in navigator)")

# 書体は同梱（オフラインでも同じ見た目・外部への通信をしない）
drop_line('<link rel="preconnect" href="https://fonts.googleapis.com">')
rep('<link href="https://fonts.googleapis.com/css2?family=M+PLUS+Rounded+1c:wght@500;800&display=swap" rel="stylesheet">',
    '<link href="fonts/fonts.css" rel="stylesheet">')

# 通信ライブラリは同梱（オフラインでも読み込める）
rep("const PJS=window.__peerjs||'https://cdn.jsdelivr.net/npm/peerjs@1.5.4/dist/peerjs.min.js';",
    "const PJS='peerjs.min.js';")

# 招待リンクはウェブ版のURL（アプリを入れていない相手もブラウザで参加できる）
rep("location.origin+location.pathname+'?room='", "'" + WEB + "?room='", n=2)

# 振動（建設・サイコロ・勝利など）
rep("document.addEventListener('dblclick',e=>e.preventDefault(),{passive:false});\n}",
    """document.addEventListener('dblclick',e=>e.preventDefault(),{passive:false});
(function(){const C=window.Capacitor,H=C&&C.Plugins&&C.Plugins.Haptics;if(!H||typeof SFX==='undefined')return;
const w=(k,f)=>{const o=SFX[k];if(o)SFX[k]=function(){try{f()}catch(e){}return o.apply(this,arguments)}};
const im=s=>()=>H.impact({style:s}),no=t=>()=>H.notification({type:t});
w('build',im('MEDIUM'));w('dice',im('LIGHT'));w('fanfare',no('SUCCESS'));w('rob',im('HEAVY'));w('win',no('SUCCESS'));w('lose',no('WARNING'));})();
}""")

# 外部の URL が残っていないか（招待リンク用のウェブ版 URL と SVG の名前空間だけは許す）
left = sorted(set(re.findall(r'https?://[^\s\'"`<>)]+', s)) - {WEB})
left = [u for u in left if not u.startswith(('http://www.w3.org/', WEB))]
assert not left, left

if os.path.isdir(WWW):
    shutil.rmtree(WWW)
os.makedirs(os.path.join(WWW, 'fonts', 'files'))
open(os.path.join(WWW, 'index.html'), 'w', encoding='utf-8').write(s)
shutil.copy(os.path.join(HERE, 'node_modules', 'peerjs', 'dist', 'peerjs.min.js'), WWW)

# 書体: 500 と 800 の太さ。woff2 だけを使う（iOS 14 以降・Android の WebView はすべて対応）
css = []
for w in ('500', '800'):
    t = open(os.path.join(FONT_PKG, w + '.css'), encoding='utf-8').read()
    t = re.sub(r", url\(\./files/[^)]+\.woff\) format\('woff'\)", '', t)
    css.append(t)
css = '\n'.join(css)
files = sorted(set(re.findall(r'url\(\./files/([^)]+\.woff2)\)', css)))
assert files, 'font files not found'
for f in files:
    shutil.copy(os.path.join(FONT_PKG, 'files', f), os.path.join(WWW, 'fonts', 'files', f))
open(os.path.join(WWW, 'fonts', 'fonts.css'), 'w', encoding='utf-8').write(css)
shutil.copy(os.path.join(FONT_PKG, 'LICENSE'), os.path.join(WWW, 'fonts', 'LICENSE-OFL.txt'))

print('www ok', len(s), 'fonts', len(files))
