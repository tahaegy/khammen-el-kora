#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
يبني نسخة GamePix من index.html: gamepix/index.html

اللعبة الأصلية على tahaegy.github.io تفضل زي ما هي. النسخة دي نسخة منفصلة
بتشيل كل حاجة GamePix بتمنعها (بوابة التثبيت، لينك واتساب، العدادات الخارجية،
الراعي، مانيفست/سيرفس وركر، لينك الموقع في نص المشاركة) وبتحط الـSDK بتاعهم
مع pause/resume وإعلان بين الجولات.

شغّله بعد أي تعديل في index.html:
    python3 tools/build_gamepix.py

لو أي جزء متوقع مش موجود (لأن الكود اتغيّر)، السكربت بيفشل ويقول أنهي جزء،
وبكده مستحيل يطلّع نسخة ناقصة من غير ما تعرف.
"""
import re
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "index.html"
OUT = ROOT / "gamepix" / "index.html"

t = SRC.read_text(encoding="utf-8")
orig = t
fails = []


def lit(old, new, label, count=1):
    """استبدال نصي حرفي، ولازم عدد المطابقات يطابق المتوقع بالظبط."""
    global t
    n = t.count(old)
    if n != count:
        fails.append("%s: expected %d literal match(es), found %d" % (label, count, n))
        return
    t = t.replace(old, new, count)


def rx(pattern, new, label):
    global t
    m = re.search(pattern, t, re.S)
    if not m:
        fails.append("%s: regex not found" % label)
        return
    t = t[:m.start()] + new + t[m.end():]


# ---------------------------------------------------------------- head
lit(
    '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">',
    '<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no, viewport-fit=cover">',
    "viewport (GamePix: user-scalable=no)",
)

lit(
    '<link rel="manifest" href="manifest.json">\n'
    '<link rel="apple-touch-icon" href="icon-192.png">\n'
    '<meta name="mobile-web-app-capable" content="yes">\n'
    '<meta name="apple-mobile-web-app-capable" content="yes">\n'
    '<meta name="apple-mobile-web-app-title" content="خمّن اللاعب">\n',
    "",
    "PWA head tags (no install flow inside the GamePix Player)",
)

# SDK: config first, then the SDK, before any game code (docs: "Load the SDK before
# your game bundle").
lit(
    "</style>\n</head>",
    "</style>\n"
    "<!-- GamePix SDK: config first, then the SDK, before any game code -->\n"
    "<script>window.GamePixConfig = { lifecycle: 'manual' };</script>\n"
    '<script src="https://integration.gamepix.com/sdk/v3/gamepix.sdk.js"></script>\n'
    "</head>",
    "SDK scripts in head",
)

# ---------------------------------------------------------------- css
lit(
    "  [hidden]{display:none!important}\n</style>",
    """  [hidden]{display:none!important}
  /* ---- GamePix build: iframe fit + touch (submission guidelines) ---- */
  html,body{height:100%}
  body{touch-action:none;-ms-touch-action:none;overscroll-behavior:none}
  .app{touch-action:pan-y}            /* لسه ينفع تعمل سكرول باللمس جوه اللعبة */
  html.gpx-paused .app{opacity:.55;pointer-events:none}
  .gpxLoad{
    position:fixed;inset:0;z-index:50;display:flex;flex-direction:column;
    align-items:center;justify-content:center;gap:10px;
    background:radial-gradient(900px 420px at 50% 0%, #12351f 0%, rgba(18,53,31,0) 62%), #070d18;
    color:var(--txt);font-family:inherit;
  }
  .gpxLoad .gpxBall{
    width:64px;height:64px;border-radius:50%;display:grid;place-items:center;font-size:32px;
    background:linear-gradient(180deg,#1b2b45,#101a2c);border:1px solid var(--line);
    animation:gpxspin 1.8s linear infinite;
  }
  @keyframes gpxspin{50%{transform:rotate(180deg)}100%{transform:rotate(360deg)}}
  .gpxLoad p{margin:0;font-size:18px;font-weight:800}
  .gpxLoad small{font-size:12px;color:var(--dim)}
  .sub-en{font-size:11px;color:#9db2ce;margin-top:3px;letter-spacing:.2px}
  .clueMore{display:none}
  /* ---- شاشات قصيرة (iframe 640x480 وأي إطار صغير): كل حاجة تبان من غير سكرول ---- */
  @media (max-height:620px){
    .app{padding:6px 10px 8px}
    h1{font-size:16px}
    .ball{width:28px;height:28px;font-size:15px}
    .badge{font-size:10.5px;padding:4px 9px}
    .sub{font-size:10px;margin:2px 0 0}
    .sub-en{display:none}
    .modeRow{margin-top:5px;gap:6px}
    .modeBtn{padding:7px 8px;font-size:12px;border-radius:10px}
    .card{margin-top:6px;padding:8px;border-radius:14px}
    .clue{padding:5px 9px;margin-bottom:4px;border-radius:10px;grid-template-columns:42px 1fr}
    .clue .k{font-size:9.5px}
    .clue .v{font-size:12.5px}
    /* الأدلة اللي لسه مقفولة تتحوّل لسطر واحد صغير، عشان اللعب يبان كله من غير سكرول */
    .clue.locked{display:none}
    .clueMore{display:block;font-size:11px;color:var(--dim);text-align:center;padding:5px 8px;border:1px dashed #33445f;border-radius:10px}
    /* بعد ما الدور يخلص على شاشة قصيرة: كارت النتيجة بس، من غير قايمة الأدلة */
    body.round-over #gameCard{display:none}
    .attempts{margin:7px 0 6px;gap:5px}
    .dot{width:16px;height:5px}
    input[type=text]{padding:9px 11px;font-size:14px;border-radius:10px}
    .guessRow button{padding:9px 12px;font-size:13px;border-radius:10px}
    .feedback{margin-top:5px;font-size:11.5px;min-height:14px}
    .hintRow{margin-top:6px}
    .btn-hint{padding:6px 9px;font-size:10.5px}
    .result .score b{font-size:28px}
    .result .score{margin:0 0 4px}
    .answer{margin:3px 0 0}
    .streak-line{margin:5px 0 7px;font-size:11.5px}
    .shareRow button{font-size:13px;padding:10px 8px}
    pre.share{padding:8px 9px;font-size:11px;margin-bottom:8px}
    .squares{margin:8px 0 9px}
    .sq{width:18px;height:18px;border-radius:5px}
    .answer{font-size:15px}
    footer{margin-top:8px}
    .stats{font-size:11px;margin:0 0 6px}
    .foot-note{display:none}
    .btn-ghost{padding:9px 12px;font-size:13px}
  }
</style>""",
    "css additions",
)

# ---------------------------------------------------------------- body
lit(
    "<body>\n<main class=\"app\">",
    "<body>\n"
    '<div class="gpxLoad" id="gpxLoad"><div class="gpxBall" aria-hidden="true">\u26bd</div>'
    "<p>خمّن اللاعب</p><small>Loading…</small></div>\n"
    '<main class="app">',
    "loading screen",
)

lit(
    '  <p class="sub">ست محاولات وخمسة أدلة</p>',
    '  <p class="sub">ست محاولات وخمسة أدلة</p>\n'
    '  <p class="sub sub-en" id="subEn" hidden>Guess the footballer \u00b7 6 tries, 5 clues \u00b7 a new player every day</p>',
    "english hint line",
)

# sponsor strip (third-party branding is not allowed in the game)
rx(r'\n  <div class="sponsor" id="sponsorBar" hidden>.*?</div>\n', "\n", "sponsor bar")

# install strip + note
rx(r'\n  <div class="installStrip" id="installStrip" hidden>.*?</div>\n  <p class="stripNote" id="stripNote" hidden></p>\n',
   "\n", "install strip")

# sponsor line in the result card
rx(r'\n    <p class="sponsor-line" id="resultSponsor" hidden>.*?</p>\n', "\n", "result sponsor line")

# install card (the gate itself)
rx(r'\n  <section class="card install" id="installCard" hidden>.*?</section>\n', "\n", "install card")

# whatsapp share button (external link)
rx(r'\n      <button class="btn-wa" id="waBtn" type="button">.*?</button>', "", "whatsapp button")

# build stamp + update link in the footer
rx(r'\n    <p class="build-line">.*?</p>', "", "build line")

# ---------------------------------------------------------------- js: removed pieces
lit(
    '/* ---------- رقم النسخة الظاهرة على الشاشة ---------- */\n'
    'var BUILD = "13";   /* ↑ الوحيد اللي بيتغيّر مع كل نشرة، وبيتقارن بملف build.json على السيرفر */\n\n',
    "",
    "BUILD const",
)

lit(
    '/* ---------- عدادات المسار (fire-and-forget: مش بتوقف الصفحة ومش بتكسر لو الخدمة وقعت) ---------- */\n'
    'var CNT_NS = "khammen-el-laeb-7k2";\n'
    'try{\n'
    '  var _ns = new URLSearchParams(location.search).get("ns");\n'
    '  if (_ns && /^[a-z0-9-]{4,40}$/.test(_ns)) CNT_NS = _ns;\n'
    '}catch(e){}\n'
    'function cnt(name){\n'
    '  try{ fetch("https://abacus.jasoncameron.dev/hit/" + CNT_NS + "/" + name, {mode:"no-cors", cache:"no-store", keepalive:true}); }catch(e){}\n'
    '}\n',
    "/* عدادات المسار اتشالت من نسخة GamePix: قواعدهم بتمنع أي تحليلات أو طلبات خارجية. */\n"
    "function cnt(){}\n",
    "counters",
)

lit(
    '/* ================= الراعي =================\n'
    '   اسم المحل الراعي اللي يظهر جوه اللعبة (شريط تحت العنوان + سطر في شاشة النتيجة).\n'
    '   سيبه فاضي "" ومش هيظهر أي حاجة خالص، واللعبة تفضل زي ما هي.\n'
    '   لما محل يوافق: حط اسمه هنا بالظبط زي ما عايز يظهر، وارفع الملف.            */\n'
    'var SPONSOR = "";\n'
    '/* اسم الراعي الحالي (بيتحدد من SPONSOR أو من لينك ?sponsor=...) */\n'
    'var SPONSOR_NAME = "";\n',
    '/* نسخة GamePix: مساحة الراعي اتشالت (ممنوع أي علامة تجارية أو لينك خارجي جوه اللعبة). */\n'
    'var SPONSOR_NAME = "";\n',
    "sponsor vars",
)

rx(r'/\* ---------- sponsor slot ---------- \*/\nfunction setSponsor\(name\)\{.*?\n\}\n', "", "setSponsor()")

lit(
    'var SHARE_URL = "https://tahaegy.github.io/khammen-el-kora/";\n',
    "",
    "SHARE_URL const",
)

lit(
    '  if (SPONSOR_NAME) lines.push("برعاية " + SPONSOR_NAME);\n  lines.push(SHARE_URL);\n',
    '  if (SPONSOR_NAME) lines.push("برعاية " + SPONSOR_NAME);\n',
    "share text url line",
)

# the whole install/gate machinery -> stubs
rx(
    r'/\* ---------- install ask \+ the gate ---------- \*/[\s\S]*?(?=/\* ---------- demo hooks for screenshots / testing ---------- \*/)',
    """/* ---------- install gate: removed for the GamePix build ----------
   اللعبة بتشتغل جوّه GamePix Player (iframe)، فالتثبيت على الشاشة الرئيسية مستحيل
   من هناك، وقواعد GamePix بتمنع أي بوابة تثبيت أو لينكات تفتح متصفح برّه.
   اللعب لازم يفتح من أول ضغطة، فالبوابة والشريط اتشالوا من النسخة دي بس. */
function installedAlready(){ return true; }
function gateLocked(){ return false; }
function setGate(){}
function reconcileInstall(){}
function renderInstall(){}
function renderStrip(){}

""",
    "install/gate block",
)

lit(
    "  if (!installedAlready()) setGate(true);\n",
    "",
    "finish(): setGate call",
)

lit(
    '  var demoSponsor = params.get("sponsor");\n  if (demoSponsor) setSponsor(demoSponsor);\n',
    "",
    "demo sponsor",
)

rx(
    r'  if \(mode === "install"\) \{.*?\n  \}\n  if \(mode === "strip"\) \{.*?\n  \}\n',
    "",
    "demo install/strip branches",
)

lit(
    'reconcileInstall();   /* فلاج تثبيت قديم مش دليل إن اللعبة لسه متثبتة */\n'
    'startDaily();\n'
    'setSponsor(SPONSOR);\n'
    '/* الراعي من اللينك: index.html?sponsor=اسم المحل — عشان نعمل نسخة لعرض الرعاية\n'
    '   من غير ما نلمس الكود. لو مفيش، اللعبة تفضل زي ما هي بالظبط. */\n'
    'try{\n'
    '  var qSponsor = new URLSearchParams(location.search).get("sponsor");\n'
    '  if (qSponsor) setSponsor(qSponsor);\n'
    '}catch(err){}\n'
    'if (isInAppBrowser()) cnt("webview");\n'
    'if (!runDemo()) { inputEl.focus({preventScroll:true}); }\n',
    "startDaily();\nif (!runDemo()) { inputEl.focus({preventScroll:true}); }\n",
    "boot block",
)

lit(
    'try{\n'
    '  window.__BUILD = BUILD;\n'
    '  var stampEl = document.getElementById("buildStamp");\n'
    '  if (stampEl) stampEl.textContent = "نسخة " + BUILD;\n'
    '}catch(e){}\n',
    "",
    "build stamp block",
)

rx(
    r'\n/\* ---------- installable app ---------- \*/\nif \("serviceWorker" in navigator[\s\S]*?\n\}\n',
    "\n",
    "service worker registration",
)

# ---------------------------------------------------------------- js: ads between rounds
lit(
    '  var over = state.status !== "playing";',
    '  var over = state.status !== "playing";\n'
    '  document.body.classList.toggle("round-over", over);',
    "round-over body class",
)

lit(
    '  cluesEl.innerHTML = html;',
    '  var lockedLeft = clues.length - revealed;\n'
    '  if (lockedLeft > 0) html += \'<div class="clueMore">\' + lockedLeft + (lockedLeft === 1 ? " دليل لسه مخفي" : " أدلة لسه مخفية") + \'</div>\';\n'
    '  cluesEl.innerHTML = html;',
    "locked clues summary",
)

lit(
    'function submitGuess(text){\n  if (state.status !== "playing") return;',
    'function submitGuess(text){\n  gpxGameStart();\n  if (state.status !== "playing") return;',
    "submitGuess -> gameStart",
)

lit(
    '  fbEl.textContent = state.status === "won" ? "إجابة صحيحة. برافو!" : "انتهت المحاولات. اللاعب كان " + p.name + ".";\n  render();',
    '  fbEl.textContent = state.status === "won" ? "إجابة صحيحة. برافو!" : "انتهت المحاولات. اللاعب كان " + p.name + ".";\n'
    '  if (state.status === "won") { try{ GamePix.happyMoment("round_won"); }catch(e){} }\n'
    '  else { try{ GamePix.sadMoment("round_lost"); }catch(e){} }\n'
    '  render();',
    "finish() -> happy/sad moment",
)

lit(
    'dailyBtn.addEventListener("click", function(){\n'
    '  if (gateLocked()) { renderInstall(); return; }\n'
    '  if (state.mode === "daily") { inputEl.focus({preventScroll:true}); return; }\n'
    '  startDaily();\n'
    '  fbEl.textContent = "";\n'
    '  inputEl.focus({preventScroll:true});\n'
    '});',
    'dailyBtn.addEventListener("click", function(){\n'
    '  if (state.mode === "daily") { inputEl.focus({preventScroll:true}); return; }\n'
    '  gpxBeforeNewRound(function(){\n'
    '    startDaily();\n'
    '    fbEl.textContent = "";\n'
    '    inputEl.focus({preventScroll:true});\n'
    '  });\n'
    '});',
    "daily button",
)

lit(
    'freeBtn.addEventListener("click", function(){\n'
    '  if (gateLocked()) { renderInstall(); return; }\n'
    '  if (state.mode === "practice") { startPractice(); return; }\n'
    '  startPractice();\n'
    '  inputEl.focus({preventScroll:true});\n'
    '});',
    'freeBtn.addEventListener("click", function(){\n'
    '  gpxBeforeNewRound(function(){\n'
    '    startPractice();\n'
    '    inputEl.focus({preventScroll:true});\n'
    '  });\n'
    '});',
    "free/practice mode button",
)

lit(
    'practiceBtn.addEventListener("click", function(){\n'
    '  if (gateLocked()) { renderInstall(); return; }\n'
    '  startPractice();\n'
    '});',
    'practiceBtn.addEventListener("click", function(){\n'
    '  gpxBeforeNewRound(function(){ startPractice(); });\n'
    '});',
    "practice button",
)

# whatsapp share listener (the button is gone, so is the external link)
rx(r'\n\$\("waBtn"\)\.addEventListener\("click", function\(\)\{\n  window\.open\("https://wa\.me/[\s\S]*?\n\}\);',
   "", "whatsapp listener")

# stale comment about the install prompt
lit(
    '/* give beforeinstallprompt a moment, then re-render so the gate and steps match */',
    '/* أول رندر بعد التحميل: يظبط حالة الأزرار والعدّاد */',
    "install prompt comment",
)

# install strip css (no strip in this build)
rx(r'\n  /\* شريط تثبيت صغير تحت كارت اللعب.*?\n  \.installStrip button:active\{transform:translateY\(1px\)\}\n',
   "\n", "install strip css")

# ---------------------------------------------------------------- final script -> GamePix glue
GLUE = """<script>
/* ================= GamePix integration =================
   Manual lifecycle + pause/resume + an interstitial between rounds only, per
   the GamePix JavaScript SDK guide (sdk/doc/javascript). No audio in the game, so
   the pause handler has nothing to mute: it blurs the input and freezes the UI
   while the Player shows an ad or its own overlay. */
var gpxStarted = false;
function gpxGameStart(){
  if (gpxStarted) return;
  gpxStarted = true;
  try{ GamePix.lifecycle.gameStart(); }catch(e){}
}
/* إعلان بين دور ودور بس: بعد ما الدور يخلص، ومش أكتر من مرة في الدقيقة */
var gpxLastAd = 0;
function gpxBeforeNewRound(next){
  var now = Date.now();
  if (state.status === "playing" || now - gpxLastAd < 60000) { next(); return; }
  gpxLastAd = now;
  var done = false;
  function go(){
    if (done) return;
    done = true;
    document.documentElement.classList.remove("gpx-paused");
    next();
  }
  try {
    var p = GamePix.ads.interstitial();
    if (p && typeof p.then === "function") p.then(go, go); else go();
  } catch(e) { go(); return; }
  /* الإعلان لو اتعلّق لأي سبب (شبكة، Player، إعلان مفتوح)، الجولة تبدأ بعد 15 ثانية على أي حال */
  setTimeout(go, 15000);
}
try{
  GamePix.events.on("pause", function(){
    document.documentElement.classList.add("gpx-paused");
    try{ inputEl.blur(); }catch(e){}
  });
  GamePix.events.on("resume", function(){
    document.documentElement.classList.remove("gpx-paused");
    try{ if (state.status === "playing") inputEl.focus({preventScroll:true}); }catch(e){}
  });
}catch(e){}
(function(){
  var loadEl = document.getElementById("gpxLoad");
  function done(){
    if (loadEl) loadEl.hidden = true;
    /* اللعبة عربي بالكامل، وGamePix مش بيوفّر عربي في Player: بنوريه سطر إنجليزي */
    try{
      if (GamePix.lang() !== "ar") {
        var se = document.getElementById("subEn");
        if (se) se.hidden = false;
      }
    }catch(e){}
  }
  try{ GamePix.lifecycle.loading(0); GamePix.lifecycle.loading(100); }catch(e){}
  var p = null;
  try{ p = GamePix.lifecycle.loaded(); }catch(e){ done(); return; }
  if (p && typeof p.then === "function") p.then(done, done); else done();
})();
</script>
</body>"""

rx(
    r'<script>\n\(function\(\)\{\n  cnt\("opens"\);[\s\S]*?</script>\n</body>',
    GLUE,
    "final script (counters / installs / build check) -> GamePix glue",
)

# ---------------------------------------------------------------- write + report
if fails:
    sys.stderr.write("FAILED - the game code changed and this build script needs an update:\n")
    for f in fails:
        sys.stderr.write("  - %s\n" % f)
    sys.exit(1)

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(t, encoding="utf-8")

# ما يجب أن يكون موجوداً
must = [
    "integration.gamepix.com/sdk/v3/gamepix.sdk.js",
    "window.GamePixConfig = { lifecycle: 'manual' }",
    'GamePix.events.on("pause"',
    'GamePix.events.on("resume"',
    "GamePix.lifecycle.loaded()",
    "GamePix.lifecycle.gameStart()",
    "GamePix.ads.interstitial()",
    "user-scalable=no",
    'id="gpxLoad"',
]
# وما يجب ألا يكون موجوداً
must_not = [
    "abacus.jasoncameron.dev",
    "wa.me",
    "tahaegy.github.io",
    "manifest.json",
    "sw.js",
    "installCard",
    "installStrip",
    "beforeinstallprompt",
    "sponsorBar",
    "setSponsor",
    "build.json",
    "apple-mobile-web-app",
]
missing = [m for m in must if m not in t]
found = [m for m in must_not if m in t]
# أي رابط خارجي غير SDK بتاع GamePix؟
ext = sorted(set(re.findall(r"https?://[a-zA-Z0-9.\-]+", t)))
other = [u for u in ext if "gamepix.com" not in u]

print("wrote %s (%d bytes, was %d)" % (OUT, len(t.encode("utf-8")), len(orig.encode("utf-8"))))
print("missing expected:", missing or "none")
print("forbidden leftovers:", found or "none")
print("external hosts:", ext)
if missing or found or other:
    sys.stderr.write("CHECK FAILED\n")
    sys.exit(2)
print("OK")
