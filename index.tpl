<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; connect-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; object-src 'none'; base-uri 'none'; form-action 'none'">
<title>数学研究库 · MathAtlas</title>
<style>
/* The two Atlas clients ship independently, with no runtime font or asset requests. */
:root{
 color-scheme:light;
 --ink:#24242e;--sub:#565666;--muted:#747484;--line:#e6e5eb;--field:#dbdae3;
 --bg:#fff;--side:#f8f8fb;--wash:#f5f5f8;--tint:#efecff;--accent:#6550d9;--purple:#5840c4;
 --good:#177359;--mint:#e6f6ef;--gold:#965a13;--cream:#fff8eb;--warn-line:#edcc94;
 --red:#b83949;--rose:#fbecef;--cyan:#24798e;--ice:#eaf6fa;
 --dot:#e3e1ed;--sheet:#fbfbfe;--shadow:0 12px 46px #2920471b,0 2px 7px #29204709;
 --rail:208px;--results:clamp(300px,24.5vw,377px);
 --sans:'Segoe UI','Microsoft YaHei UI','PingFang SC',system-ui,sans-serif;
 --mono:'Cascadia Mono',Consolas,monospace;
}
:root[data-theme=dark]{
 color-scheme:dark;
 --ink:#eeedf6;--sub:#c6c4d2;--muted:#a09fb1;--line:#32323c;--field:#454451;
 --bg:#1c1c23;--side:#17171d;--wash:#272730;--tint:#342e52;--accent:#ae9aff;--purple:#bcb0ff;
 --good:#76dcb2;--mint:#1c3c33;--gold:#efbf76;--cream:#342b22;--warn-line:#75532b;
 --red:#ffa5aa;--rose:#40232f;--cyan:#7fd0ea;--ice:#1d343e;
 --dot:#353440;--sheet:#202027;--shadow:0 14px 50px #0004;
}
*{box-sizing:border-box;scrollbar-width:thin;scrollbar-color:var(--field) transparent}
[hidden]{display:none!important}
html,body{margin:0;height:100%}
body{font:14px/1.6 var(--sans);color:var(--ink);background:var(--bg);-webkit-font-smoothing:antialiased}
button,select,input,textarea{font:inherit;color:inherit;max-width:100%;min-width:0}
button,select,input{border:1px solid var(--field);background:var(--bg);border-radius:7px;padding:6px 11px;font-size:13px;line-height:1.55}
button,select,summary{cursor:pointer;touch-action:manipulation}
button,a,summary{overflow-wrap:anywhere}
button{display:inline-flex;align-items:center;justify-content:center;gap:6px;transition:background .12s,color .12s}
button:not(:disabled):hover,.btn:hover{background:var(--wash);color:var(--purple);border-color:var(--field)}
button:disabled{opacity:.43;cursor:default}
button.solid{background:#6651da;color:white;border-color:#604bcd;font-weight:550}
button.solid:not(:disabled):hover{background:#533bc7;color:white;border-color:#533bc7}
button.flat,button.tool,button.navitem,.navitem,.entry,button.sub,button.tag,button.jump,.rail button{border:0;background:transparent}
button.tool{width:31px;height:31px;padding:0;flex:none;color:var(--sub)}
button.tool[aria-pressed=true]{color:var(--purple);background:var(--tint)}
button.flat{color:var(--sub)}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
input:focus,textarea:focus,select:focus{border-color:var(--accent);outline:none;box-shadow:0 0 0 3px var(--tint)}
::selection{background:#d9d1ff;color:#252135}
::placeholder{color:var(--muted);opacity:1}
a{color:var(--purple);text-decoration:none}
a:hover{text-decoration:underline}
h1,h2,h3,h4,p{margin:0}
h1{font-size:14px;font-weight:600}
h2{font-size:clamp(22px,1.78vw,29px);line-height:1.45;font-weight:660;letter-spacing:-.024em;margin:12px 0 9px}
h3{font-size:15px;font-weight:650;margin:23px 0 8px}
svg{display:block;flex:none}
.row,.apart,.topbar,.actions,.crumbs,.brand,.listhead,.command-head,.section-title,.heading,.read-actions,.tabs,.legend{display:flex;align-items:center;gap:8px}
.row{flex-wrap:wrap}
.apart,.topbar,.listhead,.heading{justify-content:space-between}
.row>*,.actions>*,.topbar>*,.row>* >*,.crumbs,.listhead>*{min-width:0}
small,.small,.minor,.muted,.details-context{color:var(--muted);font-size:12.5px}
code,.code,.mono,kbd,pre{font-family:var(--mono)}
.code,.mono{font-size:12.5px;color:var(--purple);overflow-wrap:anywhere}
kbd{border:1px solid var(--field);border-radius:4px;padding:0 5px;line-height:18px;font:11px/18px var(--sans);color:var(--muted);background:var(--bg);white-space:nowrap}
.rail{position:fixed;inset:0 auto 0 0;width:var(--rail);background:var(--side);border-right:1px solid var(--line);display:flex;flex-direction:column;z-index:5;overflow:hidden}
.brand{height:66px;flex-shrink:0;padding:0 19px;gap:9px;font-size:20px;letter-spacing:-.65px;font-weight:680}
.brand svg{width:29px;height:32px}
.rail button.quick{margin:2px 13px 9px;gap:8px;padding:7px 10px;background:var(--bg);color:var(--sub);border:1px solid var(--line);box-shadow:0 1px 2px #19102d06;justify-content:start;flex:none}
.quick kbd,.navitem .count{margin-left:auto}
.rail-scroll{padding:0 11px 14px;overflow:auto;min-height:0;overscroll-behavior:contain}
.caption{display:flex;justify-content:space-between;align-items:center;color:var(--muted);margin:22px 10px 7px;font-size:12px;font-weight:550;letter-spacing:.03em}
nav,.pinlist{display:grid;gap:3px;grid-template-columns:minmax(0,1fr)}
.rail .navitem{justify-content:flex-start;gap:11px;padding:9px 11px;color:var(--sub);font-size:13.5px;text-align:left;min-height:38px}
.rail button:hover{background:var(--wash);color:var(--ink)}
.navitem svg{color:var(--muted);width:17px;height:17px;stroke:currentColor;stroke-linecap:round;stroke-linejoin:round}
.rail .navitem.on,.rail .navitem[aria-pressed=true]{background:var(--tint);color:var(--purple);font-weight:620}
.navitem:is(.on,[aria-pressed=true]) svg,.navitem:is(.on,[aria-pressed=true]) .count{color:inherit}
.count{color:var(--muted);font-size:12px;font-weight:450;font-variant-numeric:tabular-nums}
.rail-foot{margin-top:auto;border-top:1px solid var(--line);padding:13px 17px;flex:none;font-size:12px;color:var(--sub)}
.state{display:flex;align-items:center;gap:7px;font-weight:550}
.state:before{content:"";display:block;width:7px;height:7px;border-radius:50%;background:#23b580;box-shadow:0 0 0 3px var(--mint)}
.rail-foot small{display:block;margin:4px 0 0 14px;font-size:11.5px;font-variant-numeric:tabular-nums}
main{margin-left:var(--rail);display:flex;flex-direction:column;height:100dvh;min-width:0}
.topbar{flex:none;border-bottom:1px solid var(--line);padding:0 22px 0 14px;height:56px;font-size:13px}
.crumbs{gap:11px;white-space:nowrap}
.crumbs>span{color:var(--muted);max-width:28vw;text-overflow:ellipsis;overflow:hidden}
.crumbs:has(.trail:empty) .trail-icon{display:none}
.sep{height:17px;width:1px;background:var(--line);margin:0 5px;flex-shrink:0}
.crumbs>svg{color:var(--muted);width:14px}
.actions{gap:7px;flex:none}
.actions button:not(.tool),.actions select{font-size:12.5px;padding:5px 10px;height:32px}
#shade{display:none}
#layout{flex:1;min-height:0;display:grid;grid-template-columns:var(--results) minmax(0,1fr)}
.sidebar{display:flex;flex-direction:column;overflow:hidden;border-right:1px solid var(--line);min-width:0}
.listhead{padding:12px 16px 10px 19px;flex:none;min-height:49px;line-height:1.45;color:var(--muted);font-size:12.5px}
.listhead strong{color:var(--sub);font-weight:550}
.listhead .row{gap:2px;flex:none}
.listhead .tool{width:25px;height:25px}
#list,#left{flex:1;min-height:0;overflow:auto;overscroll-behavior:contain;padding:0 9px 12px;position:relative}
.entry{position:relative;display:block;text-align:left;width:100%;min-width:0;padding:13px 11px;border-radius:8px;overflow-wrap:anywhere}
.entry+.entry:before{content:'';position:absolute;top:0;left:12px;right:12px;height:1px;background:var(--line)}
.entry:is([aria-current=true],.chosen):before,.entry:is([aria-current=true],.chosen)+.entry:before{display:none}
.entry:is([aria-current=true],.chosen),.entry:is([aria-current=true],.chosen):hover{background:var(--tint);color:var(--ink)}
.entry:is([aria-current=true],.chosen):after{content:'';position:absolute;left:0;top:13px;bottom:13px;width:3px;border-radius:5px;background:var(--accent)}
.entry strong,.entry .minor,.entry .excerpt{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;line-height:1.6}
.entry strong{font-size:14px;font-weight:500;margin-top:5px}
.entry:is(.chosen,[aria-current=true]) strong{font-weight:640}
.entry .minor,.entry .excerpt{font-size:12px;color:var(--muted);margin-top:4px}
.entry .row{flex-wrap:nowrap;justify-content:space-between;font-size:12px;color:var(--muted)}
.entry .row>*{text-overflow:ellipsis;white-space:nowrap;overflow:hidden}
.entry .row>:last-child{max-width:52%;flex-shrink:0}
.entry .mono,.entry .code{font-size:12px;letter-spacing:.015em;font-weight:600;color:var(--purple)}
.entry .code:only-child{max-width:100%}
.entry:focus-visible{outline-offset:-2px}
.reader{overflow:auto;min-height:0;padding:clamp(21px,2.1vw,36px) clamp(24px,3.05vw,58px) 72px;overflow-wrap:anywhere;scroll-padding:24px}
.reader>article{max-width:1020px;min-width:0;margin:0 auto}
.heading{gap:10px;flex-wrap:wrap}
.read-actions{gap:4px;margin-left:auto}
.read-actions button:not(.tool){font-size:12px;padding:5px 8px}
.badge,.tag:not(button){display:inline-flex;align-items:center;gap:5px;padding:2px 8px;line-height:1.55;border-radius:5px;color:var(--sub);font-size:12px;background:var(--wash);overflow-wrap:anywhere;max-width:100%}
.badge.mono,.identity-code,.badge.purple{background:var(--tint);color:var(--purple);font:600 13px/1.6 var(--mono);padding:2px 8px;border-radius:5px}
.badge.purple{font:500 12px/1.55 var(--sans)}
.badge.green,.tag:is(.active,.ready,.good){background:var(--mint);color:var(--good)}
.badge.amber,.tag:is(.pending,.blocked,.stale){background:var(--cream);color:var(--gold)}
.tag:is(.conflict,.revoked,.stopped,.opposed,.rejected){background:var(--rose);color:var(--red)}
.badge.green:before,.tag.good:before{content:"";width:6px;height:6px;border-radius:50%;background:currentColor;flex:none}
.tags{margin:8px 0 14px;gap:5px 15px;color:var(--muted);font-size:12.5px}
.tags button,.tags span{font-size:12.5px;color:inherit;padding:0}
.tags button:hover{text-decoration:underline;background:transparent}
.tags span{display:inline-flex;align-items:center;gap:5px}
.tabs{border-bottom:1px solid var(--line);gap:clamp(12px,1.7vw,30px);margin:11px 0 21px;overflow-x:auto;scrollbar-width:none}
.tabs button{border:none;border-bottom:2px solid transparent;color:var(--sub);background:none;border-radius:0;padding:10px 1px 11px;position:relative;gap:6px;font-size:13.5px;white-space:nowrap;flex:none}
.tabs button[aria-pressed=true]{color:var(--purple);border-color:var(--accent);font-weight:620}
.tabs button:hover{background:none}
.tabs button:focus-visible{outline-offset:-3px}
.tabs .count{background:var(--wash);border-radius:5px;padding:0 5px;font-size:11.5px}
.tabs [aria-pressed=true] .count{background:var(--tint);color:var(--purple)}
.body,p{white-space:pre-wrap;overflow-wrap:anywhere;line-height:1.9}
.body{margin:7px 0 12px;font-size:15px;color:var(--ink)}
.section-title{margin:21px 0 8px;font-size:15px;font-weight:650}
.section-title svg{color:var(--accent)}
.box,.note{margin:16px 0;border:1px solid var(--line);border-radius:9px;padding:14px 17px;background:var(--side);overflow-wrap:anywhere}
.box b,.note strong{display:block;margin-bottom:4px;font-weight:630}
.note,.box.warn{background:var(--cream);border-color:color-mix(in srgb,var(--warn-line) 65%,var(--cream))}
.box.warn b,.note strong{color:var(--gold)}
.note strong,.box.warn>b{display:flex;align-items:center;gap:7px;font-size:13.5px}
.box.good{background:var(--mint);border-color:transparent}
.box.good b{color:var(--good)}
.box .body,.note p{margin:0;font-size:14px;line-height:1.8}
details{margin:13px 0}
summary{color:var(--purple);font-weight:500;padding:3px 0;font-size:13.5px}
details[open]>summary{margin-bottom:9px}
pre,textarea{font:13px/1.78 var(--mono);white-space:pre-wrap;overflow-wrap:anywhere}
pre{padding:16px 18px;background:var(--wash);border:1px solid var(--line);border-radius:8px;max-height:58vh;overflow:auto}
.empty,.none{text-align:center;padding:40px 12px;color:var(--muted)}
.empty .row{justify-content:center}
.empty p{margin:13px 0}
dialog{color:var(--ink);background:var(--bg);box-shadow:var(--shadow);border:1px solid var(--line);border-radius:14px;max-height:86dvh;overflow:auto;width:min(850px,94vw);padding:24px;overflow-wrap:anywhere}
dialog::backdrop{background:#17142755;backdrop-filter:blur(3px)}
dialog h2{font-size:20px;margin:0}
#commands{margin:12vh auto auto;padding:0;width:min(560px,94vw);max-height:76dvh}
.command-head{padding:11px 15px;border-bottom:1px solid var(--line);color:var(--muted)}
#commandQuery{font-size:16px;flex:1;box-shadow:none;outline:none;border:0;padding:5px 0}
#matches{padding:6px;max-height:52dvh;overflow:auto}
#matches button{display:flex;width:100%;justify-content:start;text-align:left;gap:12px;padding:10px 12px;border:0}
#matches [aria-selected=true]{background:var(--tint);color:var(--purple)}
#matches .mono{flex:none;max-width:42%}
.command-foot{padding:10px 16px;font-size:12px;color:var(--muted);border-top:1px solid var(--line)}
#toast{position:fixed;bottom:22px;left:50%;transform:translateX(-50%);background:var(--ink);color:var(--bg);padding:8px 16px;border-radius:8px;z-index:12;box-shadow:var(--shadow);font-size:13px}
#toast:empty{display:none}
#toList,.mobileOnly{display:none}
@media(min-width:901px){
 body.fold .rail,body.reading .rail,body.reading .sidebar,body.reading .tools-wrap{display:none}
 body.fold main,body.reading main{margin-left:0}
 body.reading #layout{grid-template-columns:minmax(0,1fr)}
 body.reading .reader{padding-top:36px}
}
@media(max-width:1190px){
 :root{--rail:185px;--results:274px}
 .reader{padding:22px 24px 50px}
 .rail-scroll{padding-inline:8px}.rail .navitem{gap:8px;padding-inline:10px}
 .brand{padding:0 14px;font-size:19px}.rail button.quick{margin-inline:10px}
 .entry strong{font-size:13px}.wide{display:none}
 .tabs{gap:15px}.tabs button{font-size:13px}
}
@media(max-width:900px){
 :root{--rail:226px;--results:262px}
 .rail{display:none}
 main{margin:0}
 body.drawer .rail{display:flex;box-shadow:var(--shadow)}
 body.drawer #shade{display:block;position:fixed;inset:0;background:#15132766;z-index:4}
 .mobileOnly{display:inline-flex}
 .topbar{padding:0 12px;height:52px}.crumbs{gap:6px}
 .reader{padding:20px}
 #focus,.wide,.desktopOnly{display:none}
 .body{font-size:14.5px}
}
@media(max-width:720px){
 .topbar{height:51px;padding:0 9px;gap:5px}
 .actions{gap:3px}.actions button:not(.tool),.actions select{font-size:12px;padding:4px 7px}
 .crumbs{gap:5px}.crumbs span,.crumbs>svg,.sep,.hide-small{display:none!important}
 #layout{display:flex;flex-direction:column}
 .sidebar{height:clamp(176px,34dvh,315px);flex:none;border-right:0;border-bottom:1px solid var(--line)}
 .listhead{padding:5px 15px;min-height:35px}
 .entry{padding:9px 12px}.entry strong{font-size:13.5px;margin-top:2px}
 .entry .minor,.entry .excerpt{display:none}
 .reader{flex:1;min-height:0;padding:15px 17px 42px;overscroll-behavior:contain}
 body.picked .sidebar,body.picked .tools-wrap{display:none}
 body.picked #toList{display:inline-flex}
 body.picked h1{display:none}
 h2{font-size:21px;margin:10px 0}
 .tabs{gap:18px;margin:7px 0 16px}
 .tabs button{padding:9px 0;gap:5px}
 .tabs svg{display:none}
 .read-actions{gap:0}
 .heading{gap:5px}
 .heading .badge{max-width:100%}
 .note,.box{padding:12px 13px}
 dialog{padding:16px}
}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}


.preview{margin:22px 0 20px}
.preview .section-title{margin:0}
.preview .flat{color:var(--purple);font-size:12.5px;flex-direction:row-reverse;padding:5px 0 5px 8px}
.mapboard,.diagram{background-color:var(--sheet);background-image:radial-gradient(circle,var(--dot) .85px,transparent 1px);background-size:13px 13px;border:1px solid var(--line);border-radius:10px}
.mapboard{position:relative;margin:9px 0 10px;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));align-items:stretch;padding:12px 3% 18px;gap:11%;isolation:isolate}
.col{display:flex;flex-direction:column;min-width:0;text-align:center;gap:10px}
.col>span{font-size:11.5px;color:var(--muted)}
.spots{display:flex;flex-direction:column;justify-content:center;gap:11px;flex:1;min-height:75px}
.spot{position:relative;display:flex;align-items:center;justify-content:center;align-self:center;height:34px;border-radius:7px;background:var(--bg);font:600 13px/1.4 var(--mono);width:100%;max-width:164px;min-width:0;padding:0 7px;gap:7px;box-shadow:0 2px 3px #19124505}
.spot span{overflow:hidden;white-space:nowrap;text-overflow:ellipsis}
.spot:not(.hub):before{content:"";width:6px;height:6px;border-radius:50%;background:currentColor;flex:none}
.spot.hub{background:#6954dc;color:white;border:1px solid #5944cf;box-shadow:0 0 0 4px color-mix(in srgb,var(--accent) 13%,transparent),0 4px 10px #4a31852b;font-size:14px;min-height:40px}
.spot.math,.wires .math,.legend .math{color:var(--accent)}
.spot.math{border-color:color-mix(in srgb,var(--accent) 34%,var(--line))}
.spot.follow,.wires .follow,.legend .follow{color:var(--cyan)}
.spot.follow{border-color:color-mix(in srgb,var(--cyan) 35%,var(--line))}
.spot.schedule,.wires .schedule,.legend .schedule{color:var(--muted)}
.spot.schedule{border-style:dashed}
.wires,.connector{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;overflow:visible}
.wires{z-index:-1}
.wires .schedule path:first-child{stroke-dasharray:4 3}
.legend{margin:10px 0 5px;gap:5px 17px;flex-wrap:wrap;font-size:12px;color:var(--sub)}
.legend span,.legend button{display:flex;align-items:center;gap:6px}
.legend button{background:none;padding:3px 0;border:0;font-size:12px}
.legend button[aria-pressed=false]{opacity:.58;text-decoration:line-through}
.legend .line{display:inline-block;width:19px;border-top:2px solid currentColor}
.legend .schedule{border-top-style:dashed}
.preview .minor{font-size:12px}
@media(max-width:1100px){.mapboard{gap:8%;padding-inline:2%}.spot{font-size:12px}}
@media(max-width:560px){.mapboard{gap:6%}.spot{font-size:11px;gap:3px;padding:0 4px}.spot.hub{font-size:12px}.legend{gap:5px 10px;font-size:11px}.col>span{font-size:11px}.spot:not(.hub):before{display:none}}

.pinlist .navitem{font-size:12.5px;padding-block:5px;min-height:30px}
.pinlist .navitem span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pinlist .navitem svg,#pin[aria-pressed=true] svg{color:#ce8a1d;fill:#efb346}
.pinlist .minor{padding:3px 10px;font-size:12px;line-height:1.8}
.orbit{color:var(--accent);display:block;align-self:center;width:100%;max-height:144px;min-height:0;margin-top:auto;opacity:.63;flex-shrink:3}
.orbit+.rail-foot{margin-top:0}
.rail button#snapshot{width:100%;text-align:left;display:block;padding:2px 0}
#snapshot .state{justify-content:space-between}
#snapshot .state svg{margin-left:auto}
#snapshot small{font-size:11px}
#meter{display:grid;grid-template-columns:repeat(2,1fr);gap:9px;margin:18px 0}
.stat{background:var(--side);border-radius:9px;padding:10px 14px}
.stat strong{display:block;font-size:22px}
.stat span{font-size:13px;color:var(--sub)}
#info{width:min(500px,94vw)}
#info p,#provider{display:block;font-size:13px;color:var(--sub);margin:8px 0}
#datasets{border-top:1px solid var(--line);padding:12px 0 0;margin-top:14px}
#datasets:empty{display:none}
.search{margin:17px 16px 2px;padding:0 11px;display:flex;align-items:center;gap:9px;border:1px solid var(--field);border-radius:8px;min-height:38px;color:var(--muted)}
.search:focus-within{box-shadow:0 0 0 3px var(--tint);border-color:var(--accent)}
#q{border:0;outline:none;box-shadow:none;border-radius:0;background:none;padding:0;flex:1;color:var(--ink)}
#clear{height:24px;width:24px}
#q::-webkit-search-cancel-button{display:none}
#filter{font-size:12.5px;max-width:52%;background:var(--bg);color:var(--sub);border:0;padding:4px 0}
.selector{min-width:0;display:flex;gap:6px;align-items:center}
.selector select#filter{min-width:65px;max-width:calc(100% - 63px)}
#hitcount{white-space:nowrap;font-variant-numeric:tabular-nums}
#pages{border-top:1px solid var(--line);padding:10px 16px;font-size:12px;color:var(--sub)}
#pages button{padding:3px 8px;font-size:12px;border-color:transparent}
#pages button:hover{border-color:var(--line)}
.btn{max-width:100%;font-size:13px;padding:6px 10px;display:inline-flex;align-items:center;gap:6px;border:1px solid var(--field);border-radius:7px;line-height:1.5}
.btn.primary{background:var(--tint);border-color:transparent;color:var(--purple)}
.gap{margin-top:14px}
.details-context{line-height:1.7;margin-top:7px;font-size:13px}
.file{display:flex;align-items:center;gap:6px 12px;flex-wrap:wrap;border-bottom:1px solid var(--line);padding:8px 0;font-size:13px}
.file a,.file>span{flex:1;min-width:130px;overflow-wrap:anywhere}
.file .mono,.file button{color:var(--sub);font-size:12px}
.file button{background:none;border:none}
.section{border-top:1px solid var(--line);margin-top:22px;padding-top:16px}
.section h3{font-size:16px;margin:0}
.jump{display:flex;justify-content:flex-start;align-items:baseline;text-align:left;width:100%;padding:10px 0}
.jump .mono{flex:none;max-width:45%}
.graph{border-top:0;padding-top:0}
.graph .none{padding:14px 4px;font-size:12px}
.diagram{display:grid;grid-template-columns:1fr .9fr 1fr;gap:clamp(23px,2.6vw,53px);padding:13px;position:relative;align-items:stretch;margin:14px 0}
.lane{display:flex;flex-direction:column;min-width:0;position:relative;z-index:1}
.lane-title{font-size:12px;text-align:center;margin-bottom:10px;color:var(--muted)}
.lane-items{display:flex;align-items:stretch;justify-content:center;flex-direction:column;gap:10px;flex:1}
.node{position:relative;display:block;width:100%;border-radius:8px;background:var(--bg);border:1px solid var(--field);padding:11px;text-align:left;overflow-wrap:anywhere;line-height:1.55}
.node .mono{display:block;font-size:12px;margin-bottom:4px}
.node strong{font-size:13px;font-weight:580}
.node.focus{background:#6250cd;border-color:#5843bf;color:#fff}
.node.focus .mono{color:#eae6ff}
.node small{display:block;margin-top:6px;font-size:12px;color:var(--purple)}
.node .follow{color:var(--cyan)}
.node .schedule{color:var(--sub)}
.node strong{display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow:hidden}
.node .mono{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.node.focus .mono{white-space:normal}
.edge-kinds{gap:2px 7px;margin-top:4px}
.edge-kinds small{font-size:11px;margin:0}
.edge-info{padding:12px 0;border-top:1px solid var(--line)}
.edge-info .details-context{color:var(--ink);font-size:14px}
.edge-info .file{border:0;padding-bottom:0}
.graph .legend{margin-bottom:10px}
.graph .lane-items{gap:7px}
.graph .node{padding:8px 10px}
.graph .node.focus{padding:14px 10px}
.node.focus strong{-webkit-line-clamp:unset}
.node.schedule{border-style:dashed}
.node.math{border-color:color-mix(in srgb,var(--accent) 33%,var(--line))}
.node.follow{border-color:color-mix(in srgb,var(--cyan) 35%,var(--line))}
#detail{container-type:inline-size}
@container (max-width:550px){
 .diagram{display:flex;flex-direction:column;gap:0}
 .connector{display:none}
 .lane-title{text-align:left;margin:8px 0}
 .lane-items{gap:6px}.node{padding:9px 12px}
 .node .mono{display:inline;margin-right:8px}
 .lane:not(:last-of-type):after{content:"↓";font-size:19px;color:var(--muted);line-height:1;margin:10px auto 1px}
}
@media(max-width:720px){.search{margin:9px 13px 0;min-height:35px}#pages{padding:5px 12px}.sidebar{height:clamp(206px,38dvh,310px)}#pages button{padding:2px 6px}.listhead{min-height:32px}#snapshot small{font-size:12px}}

</style>
</head>
<body>
<div id="shade"></div>
<aside class="rail" aria-label="主导航">
 <div class="brand">
  <svg viewBox="0 0 32 32" aria-hidden="true">
   <path fill="#816aff" d="M2 25 13 4q3-5 6 0l11 21q1.5 4-3 4H5q-5 0-3-4Z"/>
   <path fill="#5339c5" d="M3 28 16 13l5 7-8 9H5Z"/><path fill="#b9acff" d="m16 13 2-10 12 22q1 2-1 3Z"/>
   <path fill="white" d="m9 23 7-13 7 13-7-5Z"/>
  </svg>MathAtlas
 </div>
 <button class="quick" id="quick" data-ico="search">快速跳转<kbd>Ctrl K</kbd></button>
 <div class="rail-scroll"><nav id="tabs" aria-label="资料类型"></nav><div class="caption">星标研究</div><div id="pins" class="pinlist"></div></div>
 <svg class="orbit" viewBox="0 0 210 144" aria-hidden="true"><path d="M215.0,46.3 214.4,51.7 212.5,57.1 209.5,62.5 205.5,67.5 200.6,72.0 195.0,75.8 188.9,78.8 182.6,80.8 176.2,81.7 170.1,81.6 164.5,80.4 159.6,78.2 155.6,75.1 152.6,71.2 150.7,66.5 150.1,61.4 150.7,56.0 152.6,50.6 155.6,45.2 159.6,40.2 164.5,35.7 170.1,31.9 176.2,28.9 182.5,26.9 188.9,26.0 195.0,26.1 200.6,27.3 205.5,29.5 209.5,32.6 212.5,36.5 214.4,41.2 215.0,46.3M217.0,59.6 216.3,64.9 214.5,70.3 211.4,75.4 207.3,80.2 202.3,84.3 196.6,87.7 190.4,90.2 184.0,91.8 177.5,92.3 171.3,91.8 165.6,90.2 160.6,87.7 156.5,84.3 153.4,80.1 151.6,75.4 150.9,70.2 151.6,64.9 153.4,59.5 156.5,54.4 160.6,49.6 165.6,45.5 171.3,42.1 177.5,39.5 184.0,38.0 190.4,37.5 196.6,38.0 202.3,39.6 207.3,42.1 211.4,45.5 214.5,49.7 216.3,54.4 217.0,59.6M215.6,72.7 214.9,78.1 213.1,83.3 210.1,88.2 206.0,92.6 201.1,96.4 195.4,99.4 189.3,101.5 183.0,102.5 176.6,102.6 170.5,101.6 164.8,99.6 159.9,96.7 155.8,93.0 152.8,88.6 151.0,83.7 150.4,78.5 151.0,73.2 152.8,68.0 155.8,63.1 159.9,58.6 164.8,54.9 170.5,51.9 176.6,49.8 183.0,48.7 189.3,48.7 195.4,49.7 201.1,51.7 206.0,54.6 210.1,58.3 213.1,62.7 214.9,67.6 215.6,72.7M210.8,85.0 210.2,90.2 208.4,95.3 205.5,100.0 201.6,104.1 196.9,107.5 191.5,110.0 185.7,111.6 179.6,112.2 173.5,111.8 167.6,110.3 162.3,107.9 157.5,104.6 153.7,100.6 150.8,96.0 149.0,90.9 148.4,85.7 149.0,80.4 150.8,75.4 153.7,70.7 157.5,66.5 162.3,63.1 167.6,60.6 173.5,59.0 179.6,58.4 185.7,58.9 191.5,60.3 196.9,62.7 201.6,66.0 205.5,70.1 208.4,74.7 210.2,79.7 210.8,85.0M202.8,95.5 202.2,100.7 200.6,105.6 197.9,110.1 194.3,113.9 190.0,116.9 185.0,119.0 179.6,120.1 174.0,120.2 168.3,119.3 162.9,117.3 157.9,114.5 153.6,110.8 150.0,106.5 147.3,101.6 145.7,96.4 145.1,91.1 145.7,85.9 147.3,81.0 150.0,76.6 153.6,72.8 157.9,69.7 162.9,67.6 168.3,66.5 174.0,66.4 179.6,67.3 185.0,69.3 190.0,72.1 194.3,75.8 197.9,80.2 200.6,85.0 202.2,90.2 202.8,95.5M191.8,103.9 191.3,109.0 189.9,113.8 187.5,118.0 184.3,121.5 180.4,124.2 176.0,125.9 171.2,126.5 166.2,126.1 161.2,124.7 156.4,122.3 152.0,119.0 148.1,115.0 144.9,110.3 142.6,105.2 141.1,99.9 140.6,94.6 141.1,89.4 142.6,84.6 144.9,80.4 148.1,76.9 152.0,74.3 156.4,72.6 161.2,71.9 166.2,72.3 171.2,73.7 176.0,76.1 180.4,79.4 184.3,83.5 187.5,88.1 189.9,93.2 191.3,98.5 191.8,103.9M178.2,109.8 177.8,114.9 176.6,119.6 174.6,123.6 171.9,126.8 168.6,129.1 164.9,130.4 160.8,130.6 156.6,129.7 152.4,127.9 148.4,125.0 144.6,121.3 141.4,116.9 138.7,112.0 136.7,106.7 135.5,101.3 135.0,95.9 135.5,90.8 136.7,86.1 138.7,82.1 141.4,78.9 144.6,76.6 148.4,75.3 152.4,75.1 156.6,75.9 160.8,77.8 164.9,80.6 168.6,84.3 171.9,88.7 174.6,93.7 176.6,99.0 177.8,104.4 178.2,109.8M162.4,113.3 162.1,118.4 161.1,122.9 159.6,126.7 157.4,129.7 154.9,131.6 152.0,132.6 148.8,132.4 145.5,131.1 142.2,128.9 139.0,125.6 136.1,121.6 133.5,116.8 131.4,111.6 129.8,106.1 128.9,100.6 128.6,95.2 128.9,90.1 129.8,85.5 131.4,81.7 133.5,78.8 136.1,76.8 139.0,75.9 142.2,76.1 145.5,77.3 148.8,79.6 152.0,82.8 154.9,86.9 157.4,91.6 159.6,96.8 161.1,102.3 162.1,107.9 162.4,113.3M144.8,114.6 144.6,119.7 143.9,124.1 142.9,127.7 141.4,130.4 139.6,132.1 137.6,132.7 135.4,132.2 133.1,130.6 130.8,128.0 128.6,124.4 126.6,120.0 124.8,115.0 123.3,109.6 122.2,103.9 121.6,98.2 121.3,92.8 121.6,87.7 122.2,83.3 123.3,79.7 124.8,77.0 126.6,75.3 128.6,74.7 130.8,75.2 133.1,76.8 135.4,79.4 137.6,83.0 139.6,87.4 141.4,92.4 142.9,97.8 143.9,103.5 144.6,109.2 144.8,114.6M126.1,114.1 125.9,119.1 125.6,123.5 125.0,127.0 124.2,129.5 123.3,131.0 122.2,131.3 121.1,130.5 119.8,128.6 118.6,125.7 117.5,121.8 116.4,117.2 115.5,111.9 114.7,106.3 114.1,100.5 113.8,94.8 113.6,89.3 113.8,84.3 114.1,79.9 114.7,76.4 115.5,73.9 116.4,72.4 117.5,72.1 118.6,72.9 119.8,74.8 121.1,77.7 122.2,81.6 123.3,86.2 124.2,91.5 125.0,97.1 125.6,102.9 125.9,108.6 126.1,114.1M106.6,112.3 106.6,117.3 106.6,121.6 106.6,125.0 106.5,127.4 106.4,128.7 106.3,128.8 106.3,127.8 106.2,125.7 106.1,122.5 106.0,118.5 105.9,113.6 105.8,108.2 105.8,102.5 105.7,96.6 105.7,90.8 105.7,85.2 105.7,80.3 105.7,76.0 105.8,72.6 105.8,70.2 105.9,68.9 106.0,68.8 106.1,69.8 106.2,71.9 106.3,75.0 106.3,79.1 106.4,84.0 106.5,89.4 106.6,95.1 106.6,101.0 106.6,106.8 106.6,112.3M87.2,109.9 87.3,114.8 87.6,119.1 88.1,122.4 88.7,124.7 89.5,125.9 90.4,125.9 91.4,124.8 92.4,122.5 93.5,119.2 94.4,115.0 95.4,110.0 96.1,104.5 96.8,98.7 97.3,92.7 97.6,86.8 97.7,81.3 97.6,76.3 97.3,72.1 96.8,68.8 96.1,66.5 95.4,65.3 94.4,65.3 93.5,66.4 92.4,68.7 91.4,72.0 90.4,76.2 89.5,81.1 88.7,86.6 88.1,92.5 87.6,98.5 87.3,104.3 87.2,109.9M68.2,107.2 68.5,112.1 69.1,116.4 70.1,119.7 71.4,121.9 73.1,123.1 74.9,123.0 77.0,121.8 79.1,119.5 81.2,116.2 83.2,111.9 85.1,106.9 86.7,101.3 88.1,95.5 89.1,89.5 89.7,83.6 89.9,78.1 89.7,73.1 89.1,68.9 88.1,65.6 86.7,63.3 85.1,62.2 83.2,62.2 81.2,63.4 79.1,65.7 77.0,69.1 74.9,73.3 73.1,78.3 71.4,83.9 70.1,89.8 69.1,95.8 68.5,101.6 68.2,107.2M50.4,104.7 50.7,109.7 51.7,113.9 53.2,117.2 55.2,119.5 57.6,120.7 60.4,120.7 63.4,119.5 66.5,117.2 69.7,113.9 72.7,109.6 75.5,104.7 77.9,99.1 79.9,93.3 81.4,87.3 82.3,81.4 82.6,75.9 82.3,70.9 81.4,66.7 79.9,63.4 77.9,61.1 75.5,59.9 72.7,59.9 69.7,61.1 66.5,63.4 63.4,66.7 60.4,70.9 57.6,75.9 55.2,81.4 53.2,87.3 51.7,93.3 50.7,99.2 50.4,104.7M34.3,102.7 34.7,107.6 35.9,111.9 37.8,115.3 40.4,117.6 43.6,118.9 47.2,119.0 51.1,117.9 55.1,115.8 59.2,112.6 63.1,108.4 66.7,103.6 69.9,98.1 72.5,92.3 74.4,86.4 75.6,80.6 76.0,75.1 75.6,70.1 74.4,65.8 72.5,62.4 69.9,60.1 66.7,58.8 63.1,58.7 59.2,59.8 55.1,62.0 51.1,65.2 47.2,69.3 43.6,74.2 40.4,79.6 37.8,85.4 35.9,91.3 34.7,97.1 34.3,102.7M20.3,101.2 20.8,106.2 22.2,110.5 24.5,114.0 27.6,116.5 31.4,117.9 35.7,118.1 40.4,117.3 45.3,115.3 50.1,112.3 54.8,108.4 59.1,103.7 62.9,98.4 66.0,92.7 68.3,86.9 69.8,81.1 70.2,75.6 69.8,70.6 68.3,66.3 66.0,62.8 62.9,60.3 59.1,58.9 54.8,58.6 50.1,59.5 45.3,61.5 40.4,64.5 35.7,68.4 31.4,73.1 27.6,78.4 24.5,84.1 22.2,89.9 20.8,95.7 20.3,101.2M8.9,100.1 9.4,105.1 11.0,109.5 13.6,113.1 17.2,115.8 21.5,117.4 26.4,117.9 31.7,117.3 37.2,115.6 42.7,112.9 48.1,109.2 53.0,104.7 57.3,99.7 60.8,94.2 63.4,88.5 65.0,82.8 65.6,77.3 65.0,72.3 63.4,67.9 60.8,64.3 57.3,61.6 53.0,60.0 48.1,59.5 42.7,60.1 37.2,61.8 31.7,64.5 26.4,68.2 21.5,72.6 17.2,77.7 13.6,83.2 11.0,88.9 9.4,94.6 8.9,100.1M0.3,99.1 0.9,104.1 2.7,108.6 5.5,112.4 9.4,115.3 14.1,117.2 19.4,118.0 25.2,117.7 31.2,116.3 37.2,113.9 43.0,110.6 48.4,106.5 53.0,101.6 56.9,96.4 59.7,90.8 61.5,85.2 62.1,79.8 61.5,74.7 59.7,70.2 56.9,66.5 53.0,63.6 48.4,61.7 43.0,60.9 37.2,61.2 31.2,62.5 25.2,64.9 19.4,68.3 14.1,72.4 9.4,77.2 5.5,82.5 2.7,88.0 0.9,93.6 0.3,99.1M-5.0,97.7 -4.4,102.8 -2.5,107.5 0.5,111.4 4.5,114.5 9.4,116.7 15.0,117.9 21.1,118.0 27.5,117.1 33.8,115.1 39.9,112.1 45.5,108.3 50.4,103.8 54.4,98.8 57.4,93.4 59.3,88.0 59.9,82.6 59.3,77.5 57.4,72.8 54.4,68.9 50.4,65.8 45.5,63.6 39.9,62.4 33.8,62.3 27.5,63.2 21.1,65.2 15.0,68.2 9.4,72.0 4.5,76.5 0.5,81.5 -2.5,86.9 -4.4,92.3 -5.0,97.7M-7.0,95.6 -6.3,100.8 -4.5,105.5 -1.4,109.7 2.7,113.1 7.7,115.6 13.4,117.2 19.6,117.7 26.0,117.2 32.5,115.7 38.7,113.1 44.4,109.7 49.4,105.6 53.5,100.8 56.6,95.7 58.4,90.4 59.1,85.0 58.4,79.9 56.6,75.1 53.5,70.9 49.4,67.5 44.4,65.0 38.7,63.4 32.5,62.9 26.0,63.4 19.6,65.0 13.4,67.5 7.7,70.9 2.7,75.1 -1.4,79.8 -4.5,84.9 -6.3,90.3 -7.0,95.6M-5.6,92.3 -4.9,97.5 -3.1,102.4 -0.1,106.8 4.0,110.5 8.9,113.4 14.6,115.4 20.7,116.4 27.0,116.3 33.4,115.3 39.5,113.2 45.2,110.2 50.1,106.4 54.2,102.0 57.2,97.1 59.0,91.8 59.6,86.5 59.0,81.3 57.2,76.5 54.2,72.1 50.1,68.4 45.2,65.4 39.5,63.5 33.4,62.5 27.0,62.5 20.7,63.6 14.6,65.7 8.9,68.7 4.0,72.4 -0.1,76.9 -3.1,81.8 -4.9,87.0 -5.6,92.3M-0.8,87.4 -0.2,92.7 1.6,97.7 4.5,102.3 8.4,106.3 13.1,109.6 18.5,112.1 24.3,113.5 30.4,114.0 36.5,113.4 42.4,111.8 47.7,109.2 52.5,105.8 56.3,101.7 59.2,97.0 61.0,91.9 61.6,86.7 61.0,81.4 59.2,76.4 56.3,71.8 52.5,67.8 47.7,64.5 42.4,62.1 36.5,60.6 30.4,60.1 24.3,60.7 18.5,62.3 13.1,64.9 8.4,68.3 4.5,72.4 1.6,77.1 -0.2,82.2 -0.8,87.4M7.2,80.8 7.8,86.1 9.4,91.2 12.1,96.1 15.7,100.4 20.0,104.1 25.0,107.0 30.4,108.9 36.0,109.9 41.7,109.8 47.1,108.6 52.1,106.5 56.4,103.5 60.0,99.7 62.7,95.2 64.3,90.3 64.9,85.1 64.3,79.8 62.7,74.7 60.0,69.8 56.4,65.4 52.1,61.8 47.1,58.9 41.7,57.0 36.0,56.0 30.4,56.1 25.0,57.3 20.0,59.4 15.7,62.4 12.1,66.2 9.4,70.6 7.8,75.6 7.2,80.8M18.2,72.4 18.7,77.7 20.1,83.1 22.5,88.1 25.7,92.8 29.6,96.8 34.0,100.1 38.8,102.5 43.8,104.0 48.8,104.3 53.6,103.7 58.0,102.0 61.9,99.4 65.1,95.9 67.4,91.6 68.9,86.8 69.4,81.7 68.9,76.3 67.4,71.0 65.1,66.0 61.9,61.3 58.0,57.2 53.6,54.0 48.8,51.6 43.8,50.1 38.8,49.7 34.0,50.4 29.6,52.1 25.7,54.7 22.5,58.2 20.1,62.5 18.7,67.2 18.2,72.4M31.8,62.6 32.2,68.0 33.4,73.4 35.4,78.7 38.1,83.6 41.4,88.0 45.1,91.7 49.2,94.6 53.4,96.4 57.6,97.3 61.6,97.1 65.4,95.8 68.6,93.5 71.3,90.3 73.3,86.3 74.5,81.6 75.0,76.5 74.5,71.1 73.3,65.7 71.3,60.4 68.6,55.4 65.4,51.0 61.6,47.3 57.6,44.5 53.4,42.6 49.2,41.8 45.1,42.0 41.4,43.3 38.1,45.6 35.4,48.8 33.4,52.8 32.2,57.5 31.8,62.6M47.6,51.8 47.9,57.2 48.9,62.7 50.4,68.2 52.6,73.4 55.1,78.2 58.0,82.2 61.2,85.5 64.5,87.7 67.8,89.0 71.0,89.2 73.9,88.2 76.5,86.3 78.6,83.3 80.2,79.5 81.1,75.0 81.4,69.9 81.1,64.5 80.2,58.9 78.6,53.4 76.5,48.2 73.9,43.5 71.0,39.4 67.8,36.2 64.5,33.9 61.2,32.7 58.0,32.5 55.1,33.4 52.6,35.4 50.4,38.3 48.9,42.1 47.9,46.7 47.6,51.8M65.2,40.6 65.4,46.1 66.1,51.7 67.1,57.4 68.6,62.8 70.4,67.8 72.4,72.2 74.6,75.8 76.9,78.4 79.2,80.0 81.4,80.5 83.4,79.9 85.2,78.3 86.7,75.5 87.8,71.9 88.4,67.5 88.7,62.4 88.4,57.0 87.8,51.3 86.7,45.6 85.2,40.2 83.4,35.2 81.4,30.8 79.2,27.2 76.9,24.6 74.6,23.0 72.4,22.5 70.4,23.1 68.6,24.8 67.1,27.5 66.1,31.1 65.4,35.6 65.2,40.6M83.9,29.9 84.1,35.4 84.4,41.1 85.0,46.9 85.8,52.5 86.7,57.8 87.8,62.4 88.9,66.3 90.1,69.2 91.4,71.1 92.5,71.9 93.6,71.6 94.5,70.1 95.3,67.6 95.9,64.1 96.2,59.7 96.4,54.7 96.2,49.2 95.9,43.5 95.3,37.7 94.5,32.1 93.6,26.8 92.5,22.2 91.4,18.3 90.1,15.4 88.9,13.5 87.8,12.7 86.7,13.0 85.8,14.5 85.0,17.0 84.4,20.5 84.1,24.9 83.9,29.9M103.4,20.4 103.4,26.0 103.4,31.8 103.4,37.7 103.5,43.4 103.6,48.8 103.7,53.7 103.7,57.7 103.8,60.9 103.9,63.0 104.0,64.0 104.1,63.9 104.2,62.6 104.2,60.2 104.3,56.8 104.3,52.5 104.3,47.5 104.3,42.0 104.3,36.2 104.2,30.3 104.2,24.5 104.1,19.1 104.0,14.3 103.9,10.2 103.8,7.1 103.7,5.0 103.7,4.0 103.6,4.1 103.5,5.4 103.4,7.8 103.4,11.2 103.4,15.5 103.4,20.4M122.8,13.1 122.7,18.6 122.4,24.5 121.9,30.4 121.3,36.3 120.5,41.8 119.6,46.8 118.6,51.0 117.6,54.3 116.5,56.5 115.6,57.7 114.6,57.7 113.9,56.5 113.2,54.2 112.7,50.8 112.4,46.6 112.3,41.6 112.4,36.1 112.7,30.2 113.2,24.3 113.9,18.4 114.6,12.9 115.6,8.0 116.5,3.7 117.6,0.4 118.6,-1.8 119.6,-3.0 120.5,-2.9 121.3,-1.8 121.9,0.5 122.4,3.9 122.7,8.1 122.8,13.1M141.8,8.5 141.5,14.0 140.9,19.9 139.9,25.9 138.6,31.8 136.9,37.3 135.1,42.3 133.0,46.6 130.9,49.9 128.8,52.3 126.8,53.4 124.9,53.5 123.3,52.3 121.9,50.1 120.9,46.8 120.3,42.5 120.1,37.6 120.3,32.0 120.9,26.2 121.9,20.2 123.3,14.3 124.9,8.7 126.8,3.7 128.8,-0.5 130.9,-3.9 133.0,-6.2 135.1,-7.4 136.9,-7.4 138.6,-6.3 139.9,-4.0 140.9,-0.7 141.5,3.5 141.8,8.5M159.6,7.1 159.3,12.6 158.3,18.5 156.8,24.4 154.8,30.3 152.4,35.8 149.6,40.8 146.6,45.0 143.5,48.4 140.3,50.7 137.3,51.8 134.5,51.8 132.1,50.7 130.1,48.4 128.6,45.0 127.7,40.8 127.4,35.8 127.7,30.3 128.6,24.5 130.1,18.5 132.1,12.6 134.5,7.1 137.3,2.1 140.3,-2.1 143.5,-5.5 146.6,-7.8 149.6,-8.9 152.4,-8.9 154.8,-7.8 156.8,-5.5 158.3,-2.1 159.3,2.1 159.6,7.1M175.7,9.1 175.3,14.6 174.1,20.4 172.2,26.4 169.6,32.1 166.4,37.6 162.8,42.5 158.9,46.6 154.9,49.8 150.8,52.0 146.9,53.0 143.3,52.9 140.1,51.7 137.5,49.3 135.6,45.9 134.4,41.7 134.0,36.7 134.4,31.2 135.6,25.3 137.5,19.4 140.1,13.6 143.3,8.2 146.9,3.3 150.8,-0.8 154.9,-4.0 158.9,-6.2 162.8,-7.3 166.4,-7.2 169.6,-5.9 172.2,-3.5 174.1,-0.2 175.3,4.1 175.7,9.1M189.7,14.5 189.2,20.0 187.8,25.7 185.5,31.6 182.4,37.2 178.6,42.5 174.3,47.2 169.6,51.1 164.7,54.2 159.9,56.1 155.2,57.0 150.9,56.7 147.1,55.3 144.0,52.8 141.7,49.4 140.2,45.0 139.8,40.0 140.2,34.5 141.7,28.8 144.0,22.9 147.1,17.3 150.9,12.0 155.2,7.3 159.9,3.3 164.7,0.3 169.6,-1.6 174.3,-2.5 178.6,-2.2 182.4,-0.8 185.5,1.7 187.8,5.1 189.2,9.5 189.7,14.5M201.1,22.9 200.6,28.3 199.0,34.0 196.4,39.7 192.8,45.2 188.5,50.3 183.6,54.8 178.3,58.4 172.8,61.2 167.3,62.9 161.9,63.5 157.0,63.0 152.7,61.3 149.2,58.7 146.6,55.1 145.0,50.7 144.4,45.6 145.0,40.2 146.6,34.5 149.2,28.8 152.7,23.3 157.0,18.2 161.9,13.8 167.3,10.1 172.8,7.3 178.3,5.6 183.6,5.0 188.5,5.6 192.8,7.2 196.4,9.8 199.0,13.4 200.6,17.8 201.1,22.9M209.7,33.7 209.1,39.2 207.3,44.8 204.5,50.3 200.6,55.6 195.9,60.4 190.6,64.5 184.8,67.9 178.8,70.3 172.8,71.6 167.0,71.9 161.6,71.1 157.0,69.2 153.1,66.3 150.3,62.6 148.5,58.1 147.9,53.0 148.5,47.6 150.3,42.0 153.1,36.4 157.0,31.1 161.6,26.3 167.0,22.2 172.8,18.9 178.8,16.5 184.8,15.1 190.6,14.8 195.9,15.6 200.6,17.5 204.5,20.4 207.3,24.2 209.1,28.7 209.7,33.7M215.0,46.3 216.1,51.2 216.8,56.2 217.0,61.2 216.7,66.2 215.9,71.1 214.7,75.9 213.0,80.5 210.8,85.0 208.1,89.1 205.1,93.0 201.6,96.7 197.7,100.0 193.3,102.9 188.7,105.6 183.6,107.9 178.2,109.8 172.5,111.4 166.5,112.6 160.3,113.6 153.8,114.2 147.1,114.6 140.2,114.6 133.2,114.5 126.1,114.1 118.8,113.6 111.5,112.9 104.2,112.1 96.9,111.2 89.6,110.2 82.4,109.2 75.2,108.2 68.2,107.2 61.4,106.2 54.8,105.3 48.3,104.4 42.1,103.6 36.2,102.9 30.6,102.2 25.3,101.7 20.3,101.2 15.7,100.7 11.5,100.3 7.6,99.9 4.2,99.6 1.2,99.2 -1.3,98.8 -3.4,98.3 -5.0,97.7 -6.1,97.1 -6.8,96.3 -7.0,95.3 -6.7,94.2 -5.9,92.8 -4.7,91.2 -3.0,89.5 -0.8,87.4 1.9,85.1 4.9,82.6 8.4,79.8 12.3,76.8 16.7,73.5 21.3,70.1 26.4,66.4 31.8,62.6 37.5,58.6 43.5,54.5 49.7,50.4 56.2,46.2 62.9,42.0 69.8,37.8 76.8,33.8 83.9,29.9 91.2,26.1 98.5,22.6 105.8,19.4 113.1,16.5 120.4,13.9 127.6,11.7 134.8,9.8 141.8,8.5 148.6,7.5 155.2,7.1 161.7,7.1 167.9,7.6 173.8,8.6 179.4,10.1 184.7,12.1 189.7,14.5 194.3,17.3 198.5,20.5 202.4,24.1 205.8,28.0 208.8,32.3 211.3,36.7 213.4,41.4 215.0,46.3M211.8,58.7 212.9,63.6 213.5,68.5 213.7,73.4 213.4,78.3 212.7,83.1 211.5,87.8 209.8,92.3 207.7,96.7 205.1,100.7 202.2,104.6 198.8,108.1 195.0,111.3 190.8,114.2 186.2,116.7 181.3,118.9 176.1,120.8 170.6,122.3 164.7,123.5 158.7,124.3 152.4,124.9 145.9,125.2 139.2,125.2 132.4,125.0 125.4,124.6 118.4,124.0 111.3,123.2 104.2,122.4 97.1,121.5 90.0,120.5 83.0,119.4 76.1,118.4 69.3,117.4 62.7,116.4 56.2,115.5 50.0,114.7 44.0,113.9 38.2,113.2 32.7,112.6 27.6,112.0 22.8,111.6 18.3,111.2 14.2,110.8 10.5,110.5 7.2,110.2 4.3,109.9 1.8,109.5 -0.2,109.1 -1.8,108.7 -2.9,108.1 -3.5,107.4 -3.7,106.5 -3.4,105.4 -2.7,104.2 -1.5,102.7 0.2,101.0 2.3,99.1 4.9,96.9 7.8,94.4 11.2,91.7 15.0,88.8 19.2,85.6 23.8,82.3 28.7,78.7 33.9,74.9 39.4,71.0 45.3,67.0 51.3,63.0 57.6,58.8 64.1,54.7 70.8,50.6 77.6,46.6 84.6,42.8 91.6,39.1 98.7,35.6 105.8,32.4 112.9,29.5 120.0,27.0 127.0,24.8 133.9,23.0 140.7,21.6 147.3,20.7 153.8,20.2 160.0,20.2 166.0,20.7 171.8,21.7 177.3,23.1 182.4,25.0 187.2,27.4 191.7,30.2 195.8,33.4 199.5,36.9 202.8,40.8 205.7,44.9 208.2,49.3 210.2,53.9 211.8,58.7M202.8,70.2 203.8,74.8 204.4,79.5 204.5,84.2 204.3,88.8 203.6,93.4 202.5,97.8 201.0,102.1 199.0,106.1 196.7,109.9 194.0,113.5 190.9,116.8 187.4,119.7 183.5,122.3 179.4,124.6 174.9,126.6 170.1,128.2 165.0,129.5 159.7,130.5 154.2,131.1 148.4,131.5 142.4,131.6 136.3,131.4 130.1,131.0 123.7,130.5 117.3,129.8 110.8,128.9 104.3,128.0 97.8,126.9 91.3,125.9 84.9,124.8 78.5,123.7 72.3,122.7 66.2,121.8 60.3,120.9 54.6,120.0 49.1,119.3 43.8,118.7 38.8,118.2 34.1,117.7 29.7,117.4 25.6,117.1 21.8,116.9 18.4,116.8 15.4,116.6 12.8,116.5 10.5,116.4 8.7,116.2 7.2,115.9 6.2,115.6 5.6,115.1 5.5,114.4 5.7,113.6 6.4,112.6 7.5,111.4 9.0,110.0 11.0,108.3 13.3,106.4 16.0,104.2 19.1,101.8 22.6,99.1 26.5,96.2 30.6,93.1 35.1,89.8 39.9,86.2 45.0,82.6 50.3,78.8 55.8,74.9 61.6,71.0 67.6,67.0 73.7,63.1 79.9,59.3 86.3,55.6 92.7,52.0 99.2,48.7 105.7,45.6 112.2,42.8 118.7,40.3 125.1,38.1 131.5,36.3 137.7,35.0 143.8,34.1 149.7,33.6 155.4,33.6 160.9,34.0 166.2,34.9 171.2,36.3 175.9,38.1 180.3,40.3 184.4,43.0 188.2,46.0 191.6,49.4 194.6,53.1 197.2,57.0 199.5,61.2 201.3,65.6 202.8,70.2M189.8,78.4 190.6,82.7 191.2,87.0 191.3,91.4 191.1,95.7 190.5,99.9 189.5,103.9 188.2,107.8 186.5,111.5 184.5,114.9 182.1,118.1 179.4,121.0 176.4,123.5 173.1,125.8 169.5,127.7 165.6,129.3 161.4,130.6 157.0,131.6 152.4,132.2 147.6,132.6 142.6,132.6 137.5,132.5 132.2,132.1 126.7,131.5 121.2,130.7 115.7,129.8 110.0,128.8 104.4,127.7 98.7,126.5 93.1,125.4 87.6,124.2 82.1,123.1 76.7,122.1 71.4,121.1 66.3,120.2 61.3,119.5 56.5,118.8 52.0,118.3 47.6,117.9 43.5,117.6 39.7,117.5 36.2,117.4 32.9,117.4 29.9,117.5 27.3,117.6 25.0,117.8 23.1,117.9 21.5,118.0 20.2,118.1 19.4,118.0 18.8,117.9 18.7,117.6 18.9,117.2 19.5,116.6 20.5,115.7 21.8,114.7 23.5,113.4 25.5,111.8 27.9,110.0 30.6,108.0 33.6,105.7 36.9,103.1 40.5,100.4 44.4,97.4 48.6,94.2 53.0,90.9 57.6,87.4 62.4,83.8 67.4,80.2 72.5,76.5 77.8,72.9 83.3,69.3 88.8,65.8 94.3,62.4 100.0,59.2 105.6,56.3 111.3,53.6 116.9,51.1 122.4,49.1 127.9,47.3 133.3,46.0 138.6,45.1 143.7,44.6 148.7,44.5 153.5,44.9 158.0,45.7 162.4,46.9 166.5,48.6 170.3,50.6 173.8,53.1 177.1,55.9 180.1,59.0 182.7,62.5 185.0,66.2 186.9,70.1 188.5,74.2 189.8,78.4M175.3,81.8 176.1,85.7 176.5,89.7 176.6,93.6 176.4,97.5 175.9,101.3 175.1,104.9 174.0,108.4 172.6,111.6 171.0,114.6 169.0,117.4 166.8,119.9 164.3,122.0 161.5,123.9 158.5,125.4 155.3,126.6 151.8,127.5 148.2,128.1 144.4,128.4 140.4,128.4 136.2,128.2 131.9,127.7 127.5,127.0 123.0,126.2 118.5,125.2 113.8,124.1 109.2,122.9 104.5,121.6 99.8,120.3 95.1,119.1 90.5,117.8 86.0,116.7 81.5,115.6 77.1,114.6 72.9,113.8 68.8,113.1 64.8,112.5 61.0,112.1 57.4,111.9 54.0,111.8 50.8,111.8 47.9,111.9 45.2,112.2 42.7,112.5 40.5,112.9 38.6,113.4 37.0,113.8 35.7,114.3 34.7,114.7 33.9,115.0 33.5,115.3 33.4,115.4 33.6,115.4 34.1,115.1 34.9,114.7 36.0,114.1 37.4,113.2 39.0,112.1 41.0,110.7 43.2,109.1 45.7,107.2 48.5,105.1 51.5,102.7 54.7,100.1 58.2,97.3 61.8,94.4 65.6,91.2 69.6,88.0 73.8,84.7 78.1,81.3 82.5,77.9 87.0,74.6 91.5,71.3 96.2,68.1 100.8,65.1 105.5,62.3 110.2,59.8 114.9,57.5 119.5,55.5 124.0,53.8 128.5,52.5 132.9,51.6 137.1,51.0 141.2,50.9 145.2,51.2 149.0,51.9 152.6,53.0 156.0,54.5 159.2,56.3 162.1,58.6 164.8,61.1 167.3,64.0 169.5,67.2 171.4,70.6 173.0,74.2 174.3,77.9 175.3,81.8M162.3,79.6 162.9,83.2 163.3,86.8 163.4,90.4 163.2,94.0 162.8,97.4 162.2,100.6 161.3,103.7 160.1,106.6 158.8,109.2 157.2,111.6 155.3,113.7 153.3,115.5 151.1,116.9 148.6,118.1 146.0,119.0 143.2,119.5 140.2,119.8 137.1,119.8 133.8,119.5 130.4,119.0 127.0,118.2 123.4,117.3 119.7,116.2 116.0,115.0 112.2,113.7 108.4,112.3 104.6,110.9 100.8,109.5 97.0,108.2 93.2,106.9 89.5,105.7 85.8,104.6 82.3,103.6 78.8,102.8 75.5,102.2 72.2,101.7 69.1,101.4 66.2,101.2 63.4,101.3 60.8,101.5 58.4,101.8 56.2,102.3 54.2,102.8 52.5,103.5 50.9,104.2 49.6,105.0 48.5,105.7 47.7,106.5 47.1,107.1 46.7,107.7 46.6,108.2 46.8,108.5 47.2,108.7 47.8,108.6 48.7,108.4 49.9,107.9 51.2,107.1 52.8,106.1 54.7,104.9 56.7,103.4 58.9,101.6 61.4,99.6 64.0,97.4 66.8,94.9 69.8,92.3 72.9,89.5 76.2,86.5 79.6,83.5 83.0,80.4 86.6,77.3 90.3,74.1 94.0,71.1 97.8,68.1 101.6,65.3 105.4,62.6 109.2,60.2 113.0,58.0 116.8,56.0 120.5,54.4 124.2,53.1 127.7,52.2 131.2,51.6 134.5,51.4 137.8,51.6 140.9,52.2 143.8,53.2 146.6,54.6 149.2,56.3 151.6,58.3 153.8,60.7 155.8,63.3 157.5,66.2 159.1,69.3 160.4,72.6 161.5,76.1 162.3,79.6M153.3,72.4 153.8,75.7 154.1,79.1 154.2,82.5 154.1,85.7 153.7,88.9 153.2,91.9 152.4,94.7 151.5,97.3 150.3,99.7 149.0,101.8 147.4,103.6 145.7,105.1 143.8,106.4 141.8,107.3 139.5,107.9 137.2,108.2 134.7,108.3 132.0,108.0 129.3,107.5 126.4,106.8 123.5,105.9 120.5,104.8 117.4,103.5 114.3,102.2 111.1,100.7 107.9,99.3 104.6,97.8 101.4,96.3 98.2,94.9 95.1,93.5 91.9,92.3 88.8,91.2 85.8,90.2 82.9,89.4 80.1,88.8 77.4,88.4 74.8,88.1 72.3,88.1 70.0,88.2 67.8,88.5 65.7,89.0 63.9,89.6 62.2,90.4 60.7,91.2 59.4,92.1 58.3,93.1 57.4,94.0 56.7,95.0 56.2,95.9 55.9,96.7 55.8,97.4 55.9,98.0 56.3,98.4 56.8,98.6 57.6,98.6 58.5,98.4 59.7,97.9 61.0,97.2 62.6,96.2 64.3,95.0 66.2,93.5 68.2,91.7 70.5,89.7 72.8,87.5 75.3,85.1 78.0,82.5 80.7,79.8 83.6,76.9 86.5,74.0 89.5,71.0 92.6,68.1 95.7,65.2 98.9,62.3 102.1,59.6 105.4,57.0 108.6,54.7 111.8,52.5 114.9,50.7 118.1,49.1 121.2,47.8 124.2,46.9 127.1,46.3 129.9,46.1 132.6,46.2 135.2,46.7 137.7,47.6 140.0,48.9 142.2,50.4 144.3,52.3 146.1,54.6 147.8,57.0 149.3,59.8 150.6,62.7 151.7,65.8 152.6,69.0 153.3,72.4M150.1,61.4 150.6,64.7 150.9,68.0 150.9,71.3 150.8,74.5 150.5,77.5 150.0,80.4 149.3,83.2 148.4,85.7 147.3,88.0 146.1,90.0 144.6,91.7 143.0,93.1 141.2,94.3 139.3,95.1 137.3,95.6 135.0,95.9 132.7,95.8 130.2,95.5 127.7,94.9 125.0,94.1 122.3,93.2 119.5,92.0 116.6,90.7 113.6,89.3 110.7,87.8 107.7,86.3 104.7,84.7 101.7,83.2 98.7,81.8 95.7,80.4 92.8,79.2 89.9,78.1 87.1,77.1 84.4,76.3 81.7,75.7 79.2,75.3 76.8,75.1 74.5,75.1 72.3,75.2 70.2,75.6 68.4,76.1 66.6,76.8 65.1,77.6 63.7,78.5 62.4,79.5 61.4,80.5 60.5,81.5 59.9,82.6 59.4,83.5 59.1,84.5 59.1,85.3 59.2,85.9 59.5,86.4 60.0,86.7 60.7,86.8 61.6,86.7 62.7,86.3 63.9,85.7 65.4,84.8 67.0,83.6 68.8,82.2 70.7,80.5 72.7,78.6 75.0,76.5 77.3,74.2 79.8,71.7 82.3,69.0 85.0,66.2 87.7,63.4 90.5,60.5 93.4,57.6 96.4,54.7 99.3,51.9 102.3,49.3 105.3,46.7 108.3,44.4 111.3,42.3 114.3,40.4 117.2,38.8 120.1,37.6 122.9,36.6 125.6,36.0 128.3,35.8 130.8,35.9 133.2,36.4 135.5,37.3 137.7,38.5 139.8,40.0 141.6,41.9 143.4,44.0 144.9,46.5 146.3,49.1 147.6,52.0 148.6,55.0 149.5,58.2 150.1,61.4M153.3,49.0 153.8,52.4 154.1,55.8 154.2,59.1 154.1,62.4 153.7,65.5 153.2,68.5 152.4,71.4 151.5,74.0 150.3,76.3 149.0,78.4 147.4,80.3 145.7,81.8 143.8,83.0 141.8,83.9 139.5,84.6 137.2,84.9 134.7,84.9 132.0,84.7 129.3,84.2 126.4,83.5 123.5,82.5 120.5,81.4 117.4,80.2 114.3,78.8 111.1,77.4 107.9,75.9 104.6,74.4 101.4,72.9 98.2,71.5 95.1,70.2 91.9,68.9 88.8,67.8 85.8,66.9 82.9,66.1 80.1,65.5 77.4,65.0 74.8,64.8 72.3,64.7 70.0,64.9 67.8,65.2 65.7,65.7 63.9,66.3 62.2,67.0 60.7,67.9 59.4,68.8 58.3,69.7 57.4,70.7 56.7,71.6 56.2,72.5 55.9,73.4 55.8,74.1 55.9,74.6 56.3,75.1 56.8,75.3 57.6,75.3 58.5,75.1 59.7,74.6 61.0,73.9 62.6,72.9 64.3,71.6 66.2,70.1 68.2,68.3 70.5,66.4 72.8,64.1 75.3,61.7 78.0,59.1 80.7,56.4 83.6,53.6 86.5,50.6 89.5,47.7 92.6,44.7 95.7,41.8 98.9,39.0 102.1,36.3 105.4,33.7 108.6,31.3 111.8,29.2 114.9,27.3 118.1,25.7 121.2,24.5 124.2,23.5 127.1,22.9 129.9,22.7 132.6,22.9 135.2,23.4 137.7,24.3 140.0,25.5 142.2,27.1 144.3,29.0 146.1,31.2 147.8,33.7 149.3,36.4 150.6,39.4 151.7,42.5 152.6,45.7 153.3,49.0M162.3,37.5 162.9,41.1 163.3,44.8 163.4,48.4 163.2,51.9 162.8,55.3 162.2,58.5 161.3,61.6 160.1,64.5 158.8,67.1 157.2,69.5 155.3,71.6 153.3,73.4 151.1,74.9 148.6,76.0 146.0,76.9 143.2,77.5 140.2,77.7 137.1,77.7 133.8,77.4 130.4,76.9 127.0,76.1 123.4,75.2 119.7,74.1 116.0,72.9 112.2,71.6 108.4,70.2 104.6,68.8 100.8,67.5 97.0,66.1 93.2,64.8 89.5,63.6 85.8,62.5 82.3,61.5 78.8,60.7 75.5,60.1 72.2,59.6 69.1,59.3 66.2,59.2 63.4,59.2 60.8,59.4 58.4,59.7 56.2,60.2 54.2,60.8 52.5,61.4 50.9,62.1 49.6,62.9 48.5,63.6 47.7,64.4 47.1,65.1 46.7,65.6 46.6,66.1 46.8,66.4 47.2,66.6 47.8,66.5 48.7,66.3 49.9,65.8 51.2,65.1 52.8,64.1 54.7,62.8 56.7,61.3 58.9,59.5 61.4,57.5 64.0,55.3 66.8,52.8 69.8,50.2 72.9,47.4 76.2,44.5 79.6,41.4 83.0,38.3 86.6,35.2 90.3,32.1 94.0,29.0 97.8,26.0 101.6,23.2 105.4,20.5 109.2,18.1 113.0,15.9 116.8,14.0 120.5,12.3 124.2,11.1 127.7,10.1 131.2,9.6 134.5,9.4 137.8,9.6 140.9,10.2 143.8,11.1 146.6,12.5 149.2,14.2 151.6,16.2 153.8,18.6 155.8,21.2 157.5,24.1 159.1,27.2 160.4,30.6 161.5,34.0 162.3,37.5M175.3,29.3 176.1,33.2 176.5,37.2 176.6,41.1 176.4,45.0 175.9,48.8 175.1,52.4 174.0,55.9 172.6,59.2 171.0,62.2 169.0,64.9 166.8,67.4 164.3,69.6 161.5,71.4 158.5,72.9 155.3,74.1 151.8,75.0 148.2,75.6 144.4,75.9 140.4,76.0 136.2,75.7 131.9,75.2 127.5,74.6 123.0,73.7 118.5,72.7 113.8,71.6 109.2,70.4 104.5,69.1 99.8,67.9 95.1,66.6 90.5,65.4 86.0,64.2 81.5,63.1 77.1,62.2 72.9,61.3 68.8,60.6 64.8,60.1 61.0,59.7 57.4,59.4 54.0,59.3 50.8,59.3 47.9,59.4 45.2,59.7 42.7,60.0 40.5,60.4 38.6,60.9 37.0,61.4 35.7,61.8 34.7,62.2 33.9,62.6 33.5,62.8 33.4,62.9 33.6,62.9 34.1,62.7 34.9,62.2 36.0,61.6 37.4,60.7 39.0,59.6 41.0,58.2 43.2,56.6 45.7,54.7 48.5,52.6 51.5,50.2 54.7,47.6 58.2,44.9 61.8,41.9 65.6,38.8 69.6,35.5 73.8,32.2 78.1,28.8 82.5,25.4 87.0,22.1 91.5,18.8 96.2,15.7 100.8,12.7 105.5,9.9 110.2,7.3 114.9,5.0 119.5,3.0 124.0,1.3 128.5,0.0 132.9,-0.9 137.1,-1.4 141.2,-1.6 145.2,-1.3 149.0,-0.6 152.6,0.5 156.0,2.0 159.2,3.9 162.1,6.1 164.8,8.7 167.3,11.5 169.5,14.7 171.4,18.1 173.0,21.7 174.3,25.4 175.3,29.3M189.8,25.9 190.6,30.2 191.2,34.6 191.3,38.9 191.1,43.2 190.5,47.4 189.5,51.4 188.2,55.3 186.5,59.0 184.5,62.4 182.1,65.6 179.4,68.5 176.4,71.1 173.1,73.3 169.5,75.3 165.6,76.9 161.4,78.1 157.0,79.1 152.4,79.7 147.6,80.1 142.6,80.2 137.5,80.0 132.2,79.6 126.7,79.0 121.2,78.2 115.7,77.3 110.0,76.3 104.4,75.2 98.7,74.1 93.1,72.9 87.6,71.8 82.1,70.7 76.7,69.6 71.4,68.6 66.3,67.8 61.3,67.0 56.5,66.4 52.0,65.8 47.6,65.4 43.5,65.2 39.7,65.0 36.2,64.9 32.9,64.9 29.9,65.0 27.3,65.1 25.0,65.3 23.1,65.4 21.5,65.5 20.2,65.6 19.4,65.6 18.8,65.4 18.7,65.2 18.9,64.7 19.5,64.1 20.5,63.3 21.8,62.2 23.5,60.9 25.5,59.4 27.9,57.6 30.6,55.5 33.6,53.2 36.9,50.7 40.5,47.9 44.4,44.9 48.6,41.8 53.0,38.4 57.6,34.9 62.4,31.4 67.4,27.7 72.5,24.1 77.8,20.4 83.3,16.8 88.8,13.3 94.3,9.9 100.0,6.7 105.6,3.8 111.3,1.1 116.9,-1.3 122.4,-3.4 127.9,-5.1 133.3,-6.5 138.6,-7.4 143.7,-7.9 148.7,-8.0 153.5,-7.6 158.0,-6.8 162.4,-5.6 166.5,-3.9 170.3,-1.8 173.8,0.6 177.1,3.4 180.1,6.6 182.7,10.0 185.0,13.7 186.9,17.6 188.5,21.7 189.8,25.9M202.8,28.1 203.8,32.7 204.4,37.4 204.5,42.1 204.3,46.7 203.6,51.3 202.5,55.7 201.0,60.0 199.0,64.1 196.7,67.9 194.0,71.4 190.9,74.7 187.4,77.6 183.5,80.3 179.4,82.6 174.9,84.5 170.1,86.1 165.0,87.4 159.7,88.4 154.2,89.0 148.4,89.4 142.4,89.5 136.3,89.3 130.1,89.0 123.7,88.4 117.3,87.7 110.8,86.8 104.3,85.9 97.8,84.9 91.3,83.8 84.9,82.7 78.5,81.7 72.3,80.6 66.2,79.7 60.3,78.8 54.6,78.0 49.1,77.2 43.8,76.6 38.8,76.1 34.1,75.7 29.7,75.3 25.6,75.0 21.8,74.8 18.4,74.7 15.4,74.6 12.8,74.4 10.5,74.3 8.7,74.1 7.2,73.8 6.2,73.5 5.6,73.0 5.5,72.4 5.7,71.6 6.4,70.6 7.5,69.4 9.0,67.9 11.0,66.2 13.3,64.3 16.0,62.1 19.1,59.7 22.6,57.0 26.5,54.1 30.6,51.0 35.1,47.7 39.9,44.2 45.0,40.5 50.3,36.7 55.8,32.8 61.6,28.9 67.6,25.0 73.7,21.1 79.9,17.2 86.3,13.5 92.7,10.0 99.2,6.6 105.7,3.5 112.2,0.7 118.7,-1.8 125.1,-4.0 131.5,-5.7 137.7,-7.1 143.8,-8.0 149.7,-8.5 155.4,-8.5 160.9,-8.1 166.2,-7.2 171.2,-5.8 175.9,-4.0 180.3,-1.8 184.4,0.9 188.2,3.9 191.6,7.3 194.6,11.0 197.2,14.9 199.5,19.1 201.3,23.5 202.8,28.1M211.8,35.3 212.9,40.2 213.5,45.1 213.7,50.1 213.4,55.0 212.7,59.8 211.5,64.5 209.8,69.0 207.7,73.3 205.1,77.4 202.2,81.2 198.8,84.7 195.0,87.9 190.8,90.8 186.2,93.4 181.3,95.6 176.1,97.4 170.6,98.9 164.7,100.1 158.7,101.0 152.4,101.5 145.9,101.8 139.2,101.8 132.4,101.6 125.4,101.2 118.4,100.6 111.3,99.9 104.2,99.0 97.1,98.1 90.0,97.1 83.0,96.1 76.1,95.1 69.3,94.0 62.7,93.1 56.2,92.2 50.0,91.3 44.0,90.5 38.2,89.8 32.7,89.2 27.6,88.7 22.8,88.2 18.3,87.8 14.2,87.5 10.5,87.2 7.2,86.9 4.3,86.5 1.8,86.2 -0.2,85.8 -1.8,85.3 -2.9,84.7 -3.5,84.0 -3.7,83.1 -3.4,82.1 -2.7,80.8 -1.5,79.3 0.2,77.6 2.3,75.7 4.9,73.5 7.8,71.1 11.2,68.4 15.0,65.5 19.2,62.3 23.8,58.9 28.7,55.3 33.9,51.6 39.4,47.7 45.3,43.7 51.3,39.6 57.6,35.5 64.1,31.4 70.8,27.3 77.6,23.3 84.6,19.4 91.6,15.7 98.7,12.3 105.8,9.1 112.9,6.2 120.0,3.6 127.0,1.4 133.9,-0.4 140.7,-1.8 147.3,-2.7 153.8,-3.1 160.0,-3.1 166.0,-2.6 171.8,-1.7 177.3,-0.2 182.4,1.7 187.2,4.1 191.7,6.8 195.8,10.0 199.5,13.5 202.8,17.4 205.7,21.6 208.2,26.0 210.2,30.6 211.8,35.3" fill="none" stroke="currentColor" stroke-width=".63"/></svg><div class="rail-foot"><button id="snapshot" title="查看本地快照"><span class="state">本地离线快照<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m9 6 6 6-6 6"/></svg></span><small id="built"></small></button></div>
</aside>
<main id="main">
 <header class="topbar">
  <div class="crumbs">
   <button class="tool" id="menu" data-ico="side" title="切换导航" aria-expanded="true"></button>
   <span class="sep"></span><span class="desktopOnly">数学研究库</span><span class="desktopOnly" data-ico="right"></span>
   <button class="flat" id="toList" data-ico="left">列表</button>
   <h1 id="title">研究目录</h1>
   <span class="trail-icon" data-ico="right"></span><span class="trail" id="crumb"></span>
  </div>
  <div class="actions"><button class="flat" id="resources" data-ico="db" title="快照与科研资源"><span id="resourceVersion"></span></button><span class="sep"></span>
   <button class="tool" id="theme"></button><button class="tool" id="focus"></button>
  </div>
 </header>

 <div id="layout">
  <section class="sidebar" aria-label="结果列表">
   <div class="search" id="bar" data-ico="search">
  <input id="q" type="search" autocomplete="off" placeholder="搜索题号、定理或关键词" aria-label="在所有分栏搜索，空格分隔多个关键词">
  <kbd id="slash">/</kbd><button id="clear" class="tool" data-ico="close" title="清除" hidden></button>
 </div>
   <div class="listhead"><div><div class="selector"><select id="filter" aria-label="筛选当前分栏"></select><span id="hitcount" aria-live="polite"></span></div></div>
    <div class="row">
     <button id="prev" class="tool" title="上一条 (K)" data-ico="up"></button>
     <button id="next" class="tool" title="下一条 (J)" data-ico="down"></button>
    </div>
   </div>
   <div class="results" id="list"></div>
   <div class="row apart" id="pages"></div>
  </section>
  <div id="reader" class="reader"><article id="detail" aria-label="所选条目"></article></div>
 </div>
</main>
<dialog id="commands" aria-label="快速跳转">
 <div class="command-head" data-ico="search">
  <input id="commandQuery" type="search" role="combobox" aria-expanded="true" aria-controls="matches" aria-label="查找页面或研究" autocomplete="off" placeholder="跳转到页面或研究编号…">
  <button id="cmdClose" class="tool" title="关闭 (Esc)" data-ico="close"></button>
 </div>
 <div id="matches" role="listbox" aria-label="匹配结果"></div>
 <div class="command-foot">↑ ↓ 选择　 Enter 打开　 Esc 关闭　 ·　/ 搜索　 J K 切换条目</div>
</dialog>
<div id="toast" role="status" aria-live="polite"></div>

<dialog id="info" aria-label="快照与科研资源">
 <div class="row apart"><h2>快照与科研资源</h2><button id="infoClose" class="tool" data-ico="close" title="关闭"></button></div>
 <div id="meter"></div>
 <p>本机离线索引覆盖已收录的摘要与声明。查完整正文请用本机检索工具。</p>
 <span id="provider"></span><p id="datasets"></p>
 <p>如已将快照导入 AgentAtlas，可用相同编号检索。两库的快照时间可能不同。</p>
 <button id="copyStudy" class="btn primary" data-ico="copy"></button>
</dialog>
<script>
'use strict';
(() => {
const data=/*DATA*/;
const $=x=>document.getElementById(x);
// Small UI primitives, shared by the offline catalogue and the local workbench.
const desk=(()=>{
 const ns='http://www.w3.org/2000/svg';
 const paths={
  side:'M4 4h16a1 1 0 0 1 1 1v14a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1ZM9 4v16',
  right:'m9 6 6 6-6 6',left:'m15 6-6 6 6 6',up:'m6 15 6-6 6 6',down:'m6 9 6 6 6-6',
  search:'M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 1 1 15 0Zm-2 5.5 5 5',
  moon:'M20.6 14.3A9 9 0 0 1 9.7 3.4 9 9 0 1 0 20.6 14.3Z',
  sun:'M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0ZM12 2v2m0 16v2M2 12h2m16 0h2M5 5l1 1m12 12 1 1M5 19l1-1M18 6l1-1',
  expand:'M3 9V4h6M15 4h6v5m0 6v5h-6m-6 0H3v-5',shrink:'M9 4v5H3m18 0h-6V4M3 15h6v5m6 0v-5h6',
  close:'m6 6 12 12M18 6 6 18',refresh:'M3 12a9 9 0 0 1 16-6l2 3M21 3v6h-6m6 3a9 9 0 0 1-16 6l-2-3m0 6v-6h6',
  file:'M5 3h10l4 4v14H5zM14 3v5h5M9 12h6m-6 4h5',
  copy:'M8 8h12v13H8zM4 16V3h11',link:'M10 14l4-4m-7 1-2 2a5 5 0 0 0 7 7l3-3m2-4 2-2a5 5 0 0 0-7-7L9 7',
  star:'m12 2 3 6.5 7 .9-5 5 .9 7-5.9-3.2-6 3.2 1-7-5-5 7-.9Z',
  clock:'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0ZM12 7v5l3 2',
  graph:'M4 9h5v6H4zm11-6h6v5h-6zm0 13h6v5h-6zM9 12h3m3-6h-3v12h3',
  book:'M12 6C9 4 6 4 2 5v14c4-1 7-1 10 1 3-2 6-2 10-1V5c-4-1-7-1-10 1Zm0 0v14',
  grid:'M3 3h7v7H3zm11 0h7v7h-7zM3 14h7v7H3zm11 0h7v7h-7z',
  db:'M4 6a8 3.5 0 1 0 16 0A8 3.5 0 1 0 4 6Zm0 0v12a8 3.5 0 0 0 16 0V6M4 12a8 3.5 0 0 0 16 0',
  shield:'M12 2 4 5v6q0 7 8 11 8-4 8-11V5ZM12 7v5m0 4v.2',
  check:'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0ZM8 12l3 3 5-6',
  hash:'M4 9h17M3 15h17M10 3 7 21M17 3l-3 18',plus:'M5 12h14M12 5v14',
  power:'M12 3v8m-6-5a9 9 0 1 0 12 0',filter:'M3 6h18M6 12h12m-9 6h6',
  arrow:'M5 12h14m-6-6 6 6-6 6',branch:'M5 7a2 2 0 1 0 0-4 2 2 0 1 0 0 4Zm0 0v10m0 4a2 2 0 1 0 0-4 2 2 0 1 0 0 4Zm14-14a2 2 0 1 0 0-4 2 2 0 1 0 0 4ZM5 17c0-8 14 0 14-10'
 };
 function make(t,c,...kids){const n=document.createElement(t);n.className=c;n.append(...kids);return n}
 function svg(t,attr){const n=document.createElementNS(ns,t);for(const [k,v] of Object.entries(attr))n.setAttribute(k,v);return n}
 function glyph(name,size=17){
  const n=svg('svg',{viewBox:'0 0 24 24',width:size,height:size,'aria-hidden':true,fill:'none',stroke:'currentColor','stroke-width':1.7,'stroke-linecap':'round','stroke-linejoin':'round'});
  n.append(svg('path',{d:paths[name]}));return n
 }
 function hint(n,label){n.title=label;n.setAttribute('aria-label',label);return n}
 function action(name,label,cb,visible=false){
  const b=hint(make('button',visible?'':'tool',glyph(name,16)),label);b.type='button';if(visible)b.append(label);b.onclick=cb;return b
 }
 function pref(k){try{return localStorage.getItem('atlas-'+k)}catch{return null}}
 function save(k,v){try{localStorage.setItem('atlas-'+k,v);return true}catch{return false}}
 function theme(dark){
  document.documentElement.dataset.theme=dark?'dark':'light';
  hint($('theme'),dark?'切换到浅色':'切换到深色').replaceChildren(glyph(dark?'sun':'moon'))
 }
 function section(t,ico){return make('h3','section-title',glyph(ico,18),t)}
 function tabs(items,selected){
  const bar=make('div','tabs');
  items.forEach(([label,ico,cb,count],i)=>{
   const b=make('button','',glyph(ico,16),label);
   if(count!=null)b.append(make('span','count',String(count)));
   b.setAttribute('aria-pressed',i===selected);b.onclick=cb;bar.append(b)
  });
  requestAnimationFrame(()=>{if(bar.isConnected){const current=bar.children[selected];if(current)bar.scrollLeft=Math.max(0,current.offsetLeft-bar.offsetLeft-(bar.clientWidth-current.offsetWidth)/2)}});
  return bar
 }
 const body=document.body, mobile=matchMedia('(max-width:720px)'),narrow=matchMedia('(max-width:900px)');
 function drawer(open){
  body.classList.toggle('drawer',open);
  $('menu').setAttribute('aria-expanded',narrow.matches?open:!body.matches('.fold,.reading'));
  $('main').inert=open;
  if(open)$('quick').focus()
 }
 function reading(on){
  body.classList.toggle('reading',on);$('focus').setAttribute('aria-pressed',on);
  hint($('focus'),on?'退出专注阅读 (Esc)':'专注阅读').replaceChildren(glyph(on?'shrink':'expand'));drawer(false)
 }
 function reset(){drawer(false);reading(false);body.classList.remove('picked')}
 function pick(){drawer(false);if(mobile.matches)body.classList.add('picked')}
 function showList(){body.classList.remove('picked');reading(false)}
 function reveal(b){
  if(!b)return;
  const area=b.parentElement,box=area.getBoundingClientRect(),r=b.getBoundingClientRect();
  if(r.top<box.top||r.bottom>box.bottom){
   let first=b;
   const room=Math.max(0,(box.height-r.height)/2);
   while(first.previousElementSibling&&r.top-first.previousElementSibling.getBoundingClientRect().top<=room)first=first.previousElementSibling;
   area.scrollTop+=first.getBoundingClientRect().top-box.top
  }
 }
 function move(step){
  const active=document.querySelector('.entry[aria-current=true]');
  if(!active)return;
  const next=step>0?active.nextElementSibling:active.previousElementSibling;
  if(!next?.matches('.entry'))return;
  next.click();const selected=document.querySelector('.entry[aria-current=true]');reveal(selected);
  if(!mobile.matches)selected?.focus({preventScroll:true})
 }
 function arrows(){
  const current=document.querySelector('.entry[aria-current=true]');
  $('prev').disabled=!current?.previousElementSibling?.matches('.entry');
  $('next').disabled=!current?.nextElementSibling?.matches('.entry')
 }
 function init(find,searchInput){
  document.querySelectorAll('[data-ico]').forEach(n=>n.prepend(glyph(n.dataset.ico)));
  document.querySelectorAll('button[title]').forEach(n=>n.setAttribute('aria-label',n.title));
  theme(pref('theme')==='dark');
  $('theme').onclick=()=>{theme(document.documentElement.dataset.theme!=='dark');save('theme',document.documentElement.dataset.theme)};
  $('menu').onclick=()=>{if(narrow.matches)return drawer(true);if(body.matches('.reading'))reading(false);else body.classList.toggle('fold');drawer(false)};
  $('focus').onclick=()=>reading(!body.matches('.reading'));
  $('shade').onclick=()=>drawer(false);$('toList').onclick=showList;
  narrow.addEventListener('change',reset);mobile.addEventListener('change',reset);
  $('prev').onclick=()=>move(-1);$('next').onclick=()=>move(1);
  const resultPane=document.querySelector('.sidebar .results');
  new MutationObserver(arrows).observe(resultPane,{subtree:true,childList:true,attributes:true,attributeFilter:['aria-current']});
  reset();arrows();
  const palette=$('commands'),field=$('commandQuery'),out=$('matches');
  let idx=0,turn=0,timer;
  function highlight(i){
   const options=out.querySelectorAll('button');
   if(!options.length)return;
   idx=(i+options.length)%options.length;
   options.forEach((b,j)=>b.setAttribute('aria-selected',idx===j));
   field.setAttribute('aria-activedescendant',options[idx].id);reveal(options[idx])
  }
  async function results(){
   const id=++turn;out.replaceChildren();field.removeAttribute('aria-activedescendant');
   const q=field.value.trim();
   try{
    const matches=await find(q);
    if(turn!==id||!palette.open)return;
    for(const [key,title,run] of matches){
     const b=make('button','',key?make('span','mono',key):glyph('grid'),make('span','',title));
     b.setAttribute('role','option');b.tabIndex=-1;b.id='choice-'+out.childElementCount;
     b.onclick=()=>{palette.close();reset();run()};out.append(b)
    }
    if(!out.childElementCount)out.append(make('div','empty','没有匹配的页面或研究'));
    out.scrollTop=0;highlight(0)
   }catch(e){if(turn===id)out.replaceChildren(make('div','empty',e.message))}
  }
  function quick(){drawer(false);palette.showModal();field.value='';field.focus();results()}
  $('quick').onclick=quick;$('cmdClose').onclick=()=>palette.close();
  field.oninput=()=>{turn++;clearTimeout(timer);out.replaceChildren();timer=setTimeout(results,130)};
  field.onkeydown=e=>{
   if(e.isComposing)return;
   if(['ArrowDown','ArrowUp'].includes(e.key)){e.preventDefault();highlight(idx+(e.key==='ArrowDown'?1:-1))}
   if(e.key==='Enter'){e.preventDefault();out.querySelector('[aria-selected=true]')?.click()}
  };
  palette.onclose=()=>{turn++;clearTimeout(timer)};
  document.addEventListener('keydown',e=>{
   if(e.defaultPrevented||e.isComposing||document.querySelector('dialog[open]'))return;
   if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault();quick();return}
   if(e.ctrlKey||e.altKey||e.metaKey)return;
   if(e.key==='Escape'){
    if(body.matches('.drawer')){drawer(false);$('menu').focus()}
    else if(body.matches('.reading,.picked'))showList();
    return
   }
   if(e.target.matches('input,select,textarea,[contenteditable]'))return;
   if(e.key==='/'){e.preventDefault();reset();const q=searchInput();if(q){q.focus();q.select()}else quick()}
   if(!body.matches('.drawer')&&['j','k'].includes(e.key)){e.preventDefault();move(e.key==='j'?1:-1)}
  })
 }
 // Collapse repeated edges only in the preview. The full view keeps all relations.
 function preview(id,edges,visit,more){
  if(!edges.length)return null;
  const kinds={math:'定理演化',follow:'研究承接',schedule:'开题调度'};
  const group=[new Map(),new Map()],counts=new Map();
  for(const e of edges){
   const incoming=e.to===id,key=incoming?e.from:e.to;
   const lane=group[incoming?0:1];
   if(!lane.has(key))lane.set(key,[]);
   lane.get(key).push(e);counts.set(e.type,(counts.get(e.type)||0)+1)
  }
  const root=make('section','preview'),top=make('div','row apart',section('研究脉络','branch'));
  const jump=action('arrow','全部关系 · '+edges.length,more,true);jump.className='flat';top.append(jump);
  const board=make('div','mapboard'),columns=[],targets=[];
  for(let i=0;i<3;i++){
   const map=i===1?null:group[i/2];
   const column=make('div','col'),nodes=make('div','spots');
   const cap=map?(i===0?'来源':'后续')+' · '+map.size:'当前研究';
   column.append(make('span','',cap),nodes);columns.push(nodes);board.append(column);
   if(!map){nodes.append(make('div','spot hub',make('span','',id)));continue}
   if(!map.size)nodes.append(make('span','muted','暂无记录'));
   const priority=e=>Object.keys(kinds).indexOf(e.type);
   const sorted=[...map].map(([k,es])=>[k,es.sort((a,b)=>priority(a)-priority(b))[0]]).sort((a,b)=>priority(a[1])-priority(b[1]));
   for(const [key,e] of sorted.slice(0,3)){
    const b=make('button','spot '+e.type,make('span','',key));
    hint(b,key+' · '+kinds[e.type]+(e.relation?' · '+e.relation:''));
    b.onclick=()=>visit(key);nodes.append(b);targets.push([b,i,e.type])
   }
  }
  const legend=make('div','legend');
  for(const [key,label] of Object.entries(kinds))if(counts.has(key))legend.append(make('span','',make('i','line '+key),label+' '+counts.get(key)));
  const truncated=group.some(m=>m.size>3);
  root.append(top,board,legend,make('div','minor',(truncated?'每侧预览最多 3 个相邻课题。':'')+'连线记录研究关系，不代表证明蕴含。'));
  const svgBox=svg('svg',{'aria-hidden':true,class:'wires'});board.prepend(svgBox);
  function draw(){
   if(!board.isConnected||!board.clientWidth)return;
   svgBox.replaceChildren();
   const frame=board.getBoundingClientRect(),mid=columns[1].firstElementChild.getBoundingClientRect();
   for(const [b,i,type] of targets){
    const box=b.getBoundingClientRect(),[a,z]=i?[mid,box]:[box,mid];
    const x=a.right-frame.left,y=a.top+a.height/2-frame.top,u=z.left-frame.left,v=z.top+z.height/2-frame.top,m=(x+u)/2;
    const g=svg('g',{class:type});
    g.append(svg('path',{d:'M'+x+' '+y+' C'+m+' '+y+' '+m+' '+v+' '+(u-4)+' '+v,stroke:'currentColor',fill:'none','stroke-width':1.5}),
       svg('path',{d:'M'+(u-6)+' '+(v-3.5)+'l6 3.5 -6 3.5Z',fill:'currentColor'}));
    svgBox.append(g)
   }
  }
  // Observer lifetime follows the article, including switches between detail tabs.
  requestAnimationFrame(()=>{
   if(!board.isConnected)return;
   draw();
   if(typeof ResizeObserver==='undefined')return;
   const ro=new ResizeObserver(draw);ro.observe(board);
   const mo=new MutationObserver(()=>{if(!board.isConnected){ro.disconnect();mo.disconnect()}});
   mo.observe($('reader'),{childList:true,subtree:true})
  });
  return root
 }
 return {make,init,glyph,action,section,tabs,preview,reset,pick,reveal,save,pref,showList}
})();


const array=v=>Array.isArray(v)?v:(v==null||v===''?[]:[v]);
const str=v=>Array.isArray(v)?v.join(' · '):String(v??'');
const text=(tag,c,t)=>{const e=document.createElement(tag);if(c)e.className=c;if(t!==undefined)e.textContent=str(t);return e};
function node(tag,c,...children){const e=text(tag,c);e.append(...children.filter(x=>x!=null));return e}
const row=(...a)=>node('div','row',...a);
const apart=(...a)=>node('div','row apart',...a);
const badge=(t,c='')=>text('span','badge '+c,t);
function btn(t,action,c='btn'){const b=text('button',c,t);b.type='button';b.addEventListener('click',action);return b}
function link(t,href,c=''){const a=text('a',c,t);a.rel='noreferrer noopener';a.target='_blank';a.href=href;return a}
function icon(path){const ns='http://www.w3.org/2000/svg',svg=document.createElementNS(ns,'svg'),p=document.createElementNS(ns,'path');for(const [k,v] of Object.entries({viewBox:'0 0 24 24',width:17,height:17,stroke:'currentColor','stroke-width':1.65,'stroke-linecap':'round','stroke-linejoin':'round',fill:'none','aria-hidden':'true'}))svg.setAttribute(k,v);p.setAttribute('d',path);svg.append(p);return svg}
const fm=n=>Number(n||0).toLocaleString('zh-CN');
function date(t){const n=Number(t);if(!n)return str(t).slice(0,16).replace('T',' ');const x=new Date(n>1e12?n:n*1000);return Number.isFinite(x.getTime())?new Intl.DateTimeFormat('sv-SE',{year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',timeZone:'Asia/Shanghai'}).format(x):''}
function fold(t){return str(t).normalize('NFKC').toLowerCase().replace(/\s+/g,' ').replace(/第\s*(\d{1,3})\s*轮/g,(_,a)=>'r'+a.padStart(2,'0')).replace(/\br0*([1-9]\d{0,2})\b/g,(_,a)=>'r'+a.padStart(2,'0'))}
const stats=data.stats||{},studies=array(data.studies),edges=array(data.edges),cases=array(data.examples),ideas=array(data.ideas),lean=array(data.theorems),chats=array(data.chats).slice().sort((a,b)=>b.updated-a.updated);
const byId=new Map(studies.map(s=>[s.id,s]));
const profile={pending:'待总结',active:'对话进行中',local:'本地提要',helium:'Helium',failed:'待重试',metadata:'仅题名'};
const provider=t=>/helium/i.test(t)?'Helium':profile[t]||t||'来源未标明';
const kinds={exec:'执行记录',agent_created_thread:'协作线程',user:'用户对话',voice_chat:'语音对话'};
const isRound=s=>!array(s.parents).length;
const cat=s=>isRound(s)?(str(s.status).includes('内部')?'内部复核':'独立记录'):'后续研究';
const graphType=e=>/schedul|调度|派题/.test(fold(e.kind))?'schedule':/evol|定理|数学演化|演进|演化/.test(fold(e.kind))?'math':'follow';
const graphLabel={math:'定理演化',follow:'研究承接',schedule:'开题调度'};
const linesFor=id=>edges.filter(e=>e.from===id||e.to===id);
const studyRef=x=>array(x.study).join(' · ');
const slist=x=>array(x.study).some(t=>byId.has(t))?array(x.study):str(x.study).split(/[ ,，、/]+/);
const categories=[
 {label:'研究目录',rows:studies,path:'M3 5h7l2 3h9v12H3zM3 9h18'},
 {label:'演化图',rows:studies,path:'M9 5h6v5H9zM3 16h6v5H3zM15 16h6v5h-6zM12 10v3M6 16v-3h12v3'},
 {label:'反例库',rows:cases,path:'M12 2 22 20H2zM12 9v4M12 16v.5'},
 {label:'候选方向',rows:ideas,path:'M9 21h6M9 17c0-2-4-4-4-8a7 7 0 0 1 14 0c0 4-4 6-4 8zM12 17v-6'},
 {label:'Lean 声明',rows:lean,path:'M8 6 2 12l6 6M16 6l6 6-6 6M14 3l-4 18'},
 {label:'对话索引',rows:chats,path:'M3 4h18v13H8l-5 4zM8 9h8M8 13h5'}
];
for(const [n,k,c] of [[stats.rounds,'独立记录',''],[stats.followups,'后续研究',''],[stats.theorems,'Lean 声明','minor'],[stats.threads,'已索引对话','autoHide']]){
 $('meter').append(node('div','stat '+c,text('strong','',fm(n)),text('span','',k)))
}
if(stats.resources){
 const r=stats.resources,c=r.counts||{};
 $('datasets').textContent='AgentAtlas · 科研资源　'+(r.paused?'自动接收已暂停':r.bundle_current?
 'v'+r.rev+'　演化记录 '+c.history+'　反例或边界 '+(c.failures_by_kind?.case||0)+'　待核线索 '+(c.failures_by_kind?.lead||0)+'　评测条目 '+c.tasks:
 r.state==='review'?'差异待核，旧版已保留':'等待接收或重试')+'　｜　在本机 AgentAtlas 打开「科研资源」';
}
$('provider').textContent='本地执行记录 '+fm(chats.filter(x=>x.kind==='exec').length)+' 条';
let tab=0,query='',filter='',active=null,page=0,shown=[],tim,timerDraw=()=>{},focusHistory=[];
const pageSize=38,flags=new Set(['schedule','follow','math']);
const first=studies[0];
const evidenceTerms=x=>[...array(x.main_claims).flatMap(c=>[c.id,c.name,c.statement,c.scope,c.remaining,...array(c.evidence).map(e=>e.declaration)]),...array(x.external_refs).map(r=>r.title)];
const fields=(x,j)=>j<2?[x.id,x.title,x.tags,x.summary,x.limits,x.status,x.verification,x.thread_id,x.novelty,evidenceTerms(x),array(x.questions).map(q=>q.question),cat(x),j===1?linesFor(x.id).map(e=>e.relation):'']:j===5?[x.title,x.id,x.kind,kinds[x.kind],provider(x.provider),x.summary,x.local,date(x.updated)]:j===4?[x.name,x.signature,x.study,x.file]:[x.title,x.id,x.statement,x.witness,x.scope,x.verification,x.question,x.method,x.stop,x.study,x.source,x.label,x.freshness?.reason,x.freshness?.successor,x.freshness?.remaining];
for(let j=0;j<categories.length;j++){
 const c=categories[j];c.keys=c.rows.map(x=>fold(fields(x,j)));c.filtered=c.rows;
 if(j===0||j===4)$('tabs').append(text('div','caption',j===0?'研究空间':'资料索引'));
 const b=btn('',()=>{desk.reset();switchTo(j,j<2&&tab<2?active:null)},'navitem');b.append(icon(c.path),text('span','',c.label),text('span','count'));b.setAttribute('aria-label',c.label);$('tabs').append(b);c.tab=b;
}
function notice(t){$('toast').textContent=t;clearTimeout(tim);tim=setTimeout(()=>$('toast').textContent='',2300)}
async function copy(t){
 const s=str(t);if(!s)return;
 try{await navigator.clipboard.writeText(s);notice('已复制');return}catch{}
 const input=text('textarea');input.style.cssText='position:fixed;top:0;left:0;width:1px;height:1px;opacity:0';input.value=s;document.body.append(input);input.select();
 let done=false;try{done=document.execCommand('copy')}catch{}input.remove();
 if(done)notice('已复制');else window.prompt('请复制以下内容',s);
}
function fileHref(value){
 const s=str(value).replaceAll('\\','/');if(!/^[A-Za-z]:\//.test(s)||s.includes('\0')||s.slice(2).includes(':')||s.split('/').includes('..')||!/\.(?:md|txt|lean|log|tex|csv|tsv|pdf|json|html?|rst|svg)$/i.test(s))return '';
 return 'file:///'+s.slice(0,3)+s.slice(3).split('/').map(encodeURIComponent).join('/');
}
function web(v){try{const u=new URL(v);return u.protocol==='https:'&&!u.username&&!u.password?u.href:''}catch{return ''}}
function thread(t){return /^[a-z0-9-]{8,80}$/i.test(t)?link('回到 Codex 对话 ↗','codex://threads/'+t,'btn primary'):null}
function source(v,ln){
 const file=str(v),href=fileHref(file)||web(file),label=file.replaceAll('\\','/').split('/').slice(-2).join(' / ');
 const a=href?link(label+' ↗',href):text('span','',label);a.title=file;
 return node('div','file',a,+ln>0?text('span','mono','L'+ln):null,btn('复制路径',()=>copy(file),''));
}
function resetFilters(){
 const select=$('filter');select.replaceChildren();filter='';
 const items=tab<2?['独立记录','后续研究','内部复核',...new Set(studies.map(x=>array(x.tags)[0]).filter(Boolean))]:tab===5?['未归档','已归档',...new Set(chats.map(x=>provider(x.provider))),...new Set(chats.map(x=>kinds[x.kind]||x.kind).filter(Boolean))]:[...new Set(categories[tab].rows.flatMap(x=>slist(x)))].filter(Boolean).sort();
 if(tab===3)items.unshift('已过期',...new Set(ideas.map(x=>x.label).filter(Boolean)));
 for(const name of new Set(['',...items])){const o=text('option','',name||(tab===5?'全部对话':tab<2?'全部研究':'全部课题'));o.value=name;select.append(o)}
 select.hidden=!items.length;
}
function include(x){
 if(!filter)return true;
 if(tab<2)return cat(x)===filter||array(x.tags).includes(filter);
 if(tab===5)return filter==='已归档'?!!+x.archived:filter==='未归档'?!+x.archived:filter===provider(x.provider)||filter===(kinds[x.kind]||x.kind);
 if(tab===3&&(x.label===filter||(filter==='已过期'&&x.freshness?.stale)))return true;
 return slist(x).includes(filter);
}
function updateKeys(){
 query=$('q').value.trim();$('clear').hidden=!query;$('slash').hidden=!!query;
 const words=fold(query).split(' ').filter(Boolean);
 for(const [j,c] of categories.entries()){
   c.filtered=!words.length?c.rows:c.rows.filter((_,i)=>words.every(w=>c.keys[i].includes(w)));
   if(query&&j<2){const id=fold(query);c.filtered.sort((a,b)=>Number(fold(b.id)===id)-Number(fold(a.id)===id))}
   c.tab.lastElementChild.textContent=fm(c.filtered.length)
 }
}
function switchTo(j,item=null,retain=true,move=false){
 if(!retain){$('q').value='';updateKeys()}
 tab=j;pane='overview';resetFilters();refresh(item);if(move)goDetail();
}
function refresh(prefer){
 for(const [i,c] of categories.entries())c.tab.setAttribute('aria-pressed',String(i===tab));
 const c=categories[tab];shown=c.filtered.filter(include);
 active=shown.includes(prefer)?prefer:(!query&&!filter&&tab<2&&shown.includes(first)?first:shown[0]);
 page=Math.max(0,Math.floor(shown.indexOf(active)/pageSize));

 $('hitcount').textContent=fm(shown.length)+' 条';renderList(true);renderDetail();
}
function goDetail(){desk.pick()}
function renderList(reset=false){
 const list=$('list'),old=list.scrollTop;list.replaceChildren();
 const start=page*pageSize;
 for(const x of shown.slice(start,start+pageSize)){
  const b=btn('',()=>{active=x;renderList();renderDetail();goDetail()},'entry');
  b.setAttribute('aria-current',String(active===x));
  const key=tab===5?date(x.updated):tab<=1?x.id:studyRef(x)||x.id;
  const part=tab===5?provider(x.provider):tab<2?(array(x.tags)[0]||cat(x)):tab===4?(x.line?'L'+x.line:'Lean'):tab===3?(x.label||x.id):x.id;
  const meta=apart(text('span','mono',key),text('span','',part));meta.classList.add('meta');
  b.append(meta,text('strong','',x.title||x.name||x.id));
  if(tab===5&&x.summary)b.append(text('span','excerpt',x.summary));list.append(b);
 }
 if(!shown.length)list.append(text('div','none','没有符合条件的条目'));
 if(!reset)list.scrollTop=old;
 const pages=$('pages');pages.replaceChildren();pages.hidden=shown.length<=pageSize;
 const prev=btn('上一页',()=>jumpPage(-1)),next=btn('下一页',()=>jumpPage(1));
 prev.disabled=page===0;next.disabled=start+pageSize>=shown.length;pages.append(prev,text('span','','第 '+(page+1)+' / '+Math.ceil(shown.length/pageSize)+' 页'),next);
 if(reset){
  list.scrollTop=0;
  const selected=list.querySelector('[aria-current=true]');
  desk.reveal(selected);
  requestAnimationFrame(()=>{if(selected?.isConnected)desk.reveal(selected)})
 }
}
function jumpPage(change){page+=change;active=shown[page*pageSize];renderList(true);renderDetail()}
function openStudy(id,j=0){
 const study=byId.get(id);if(!study){notice('当前快照未收录此课题');return}
 if(j===1&&active&&tab<2&&active.id!==id)focusHistory.push(active.id);
 switchTo(j,study,false,true);
}
function openTab(j,x){switchTo(j,x,false,true)}
const title=(label)=>text('h3','',label);
function block(parent,k,v){
 if(str(v).trim())parent.append(title(k),text('p','body',v));
}
function caution(parent,v,label='适用边界'){
 if(str(v).trim())parent.append(node('div','note',node('strong','',desk.glyph('shield',16),label),text('p','',v)))
}
function related(parent,x){
 const bar=row();
 for(const id of slist(x)){const s=byId.get(id);if(s)bar.append(btn('↗ '+id+' · '+s.title,()=>openStudy(id),'btn'))}
 if(bar.childElementCount){bar.classList.add('gap');parent.append(bar)}
}
function pickList(parent,label,set,j){
 if(!set.length)return;
 const top=node('div','section',apart(title(label+' · '+fm(set.length)),btn('查看全部',()=>{
    const id=active.id;switchTo(j,set[0],false);$('filter').value=id;filter=$('filter').value;refresh(set[0]);desk.showList()
 },'btn')));
 for(const x of set.slice(0,4)){
   const b=btn('',()=>openTab(j,x),'jump');b.append(text('span','mono',j===4?'Lean':x.id),text('span','',x.title||x.name));top.append(b)
 }
 parent.append(top)
}
function graph(root,x){
 const g=node('section','graph section');root.append(g);
 const top=apart(title('定理演化图'),row());g.append(top);
 if(focusHistory.length)top.lastChild.append(btn('← 上一节点',()=>{const old=focusHistory.pop();switchTo(1,byId.get(old),false,true)}));
 if(tab===0)top.lastChild.append(btn('浏览关系图',()=>openStudy(x.id,1)));

 const legend=node('div','row legend');g.append(text('p','details-context','选择相邻课题可切换中心。连线区分数学变化、研究沿用与任务安排，不能据此认定逻辑蕴含。'),legend);
 const all=linesFor(x.id);
 for(const [key,label] of Object.entries(graphLabel)){
  const n=all.filter(e=>graphType(e)===key).length;
  const b=btn('',()=>{if(flags.has(key))flags.delete(key);else flags.add(key);renderDetail(false)},'');b.setAttribute('aria-pressed',String(flags.has(key)));
  b.append(text('span','line '+key),document.createTextNode(label+' '+n));legend.append(b)
 }
 const visible=all.filter(e=>flags.has(graphType(e)));
 if(!visible.length){g.append(text('p','none',all.length?'当前连线已隐藏，可选上方图例恢复':'当前没有已登记的直接关系'));return}
 const board=node('div','diagram');g.append(board);
 const ns='http://www.w3.org/2000/svg';const svg=document.createElementNS(ns,'svg');svg.setAttribute('class','connector');svg.setAttribute('aria-hidden','true');board.append(svg);
 const nodes=[];
 function box(s,cls,callback){
  const b=callback?btn('',callback,'node '+cls):node('div','node '+cls);
  b.append(text('span','mono',s.id),text('strong','',s.title||s.id));return b;
 }
 const center=box(x,'focus');
 for(const [d,name] of [[-1,'来源'],[0,'当前研究'],[1,'后续']]){
  const lane=node('div','lane'),items=node('div','lane-items');board.append(lane);
  if(!d){lane.append(text('div','lane-title',name),items);items.append(center);continue}
  const sub=new Map();
  for(const e of visible){
   if((d===-1?e.to:e.from)!==x.id)continue;
   const id=d===-1?e.from:e.to;
   if(!sub.has(id))sub.set(id,[]);sub.get(id).push(e)
  }
  lane.append(text('div','lane-title',name+' · '+sub.size),items);
  if(!sub.size)items.append(text('div','none','暂无记录'));
  let i=0;
  const sorted=[...sub].sort((a,b)=>Number(b[1].some(e=>graphType(e)==='math'))-Number(a[1].some(e=>graphType(e)==='math')));
  for(const [id,links] of sorted){
   const s=byId.get(id)||{id,title:'未收录详情'};
   const preferred=links.find(e=>graphType(e)==='math')||links[0];
   const b=box(s,graphType(preferred),byId.has(id)?()=>openStudy(id,1):null);
   b.title=[s.title||id,...links.map(e=>graphLabel[graphType(e)]+' · '+str(e.relation))].join('\n');
   const types=new Set(links.map(graphType));
   const badges=row();badges.className='row edge-kinds';
   for(const type of types)badges.append(text('small',type,graphLabel[type]));
   b.append(badges);
   items.append(b);nodes.push({element:b,d,links});
   if(++i>5)b.hidden=true;
  }
  if(i>5){const more=btn('另有 '+(i-5)+' 项 ↓',()=>{for(const b of items.querySelectorAll('.node'))b.hidden=false;more.remove();requestAnimationFrame(timerDraw)},'btn');items.append(more)}
 }
 timerDraw=()=>{
   svg.replaceChildren();if(!board.isConnected||!svg.clientWidth)return;
   const bounds=board.getBoundingClientRect(),rect=center.getBoundingClientRect();
   for(const {element,d,links} of nodes){
    if(element.hidden)continue;
    const r=element.getBoundingClientRect();
    links.forEach((e,i)=>{
      const c=graphType(e),dy=(i-(links.length-1)/2)*6;
      const l=d===-1?r:rect,h=d===-1?rect:r;
      const x1=l.right-bounds.left,y1=l.top+l.height/2-bounds.top+dy,x2=h.left-bounds.left,y2=h.top+h.height/2-bounds.top+dy;
      const mid=(x1+x2)/2,color=c==='math'?'var(--accent)':c==='follow'?'var(--cyan)':'var(--muted)';
      const path=document.createElementNS(ns,'path');path.setAttribute('d','M'+x1+' '+y1+' C'+mid+' '+y1+' '+mid+' '+y2+' '+(x2-4)+' '+y2);path.setAttribute('fill','none');path.setAttribute('stroke',color);path.setAttribute('stroke-width','1.6');
      if(c==='schedule')path.setAttribute('stroke-dasharray','4 3');svg.append(path);
      const head=document.createElementNS(ns,'path');head.setAttribute('d','M'+(x2-6)+' '+(y2-3.5)+'l6 3.5 -6 3.5z');head.setAttribute('fill',color);svg.append(head)
    });
   }
 };
 requestAnimationFrame(timerDraw);
 const info=node('details','links',text('summary','','关系说明与出处 · '+visible.length));
 for(const e of visible){
  const entry=node('div','edge-info',row(badge(graphLabel[graphType(e)]),text('span','mono',e.from+' → '+e.to)));
  if(e.relation)entry.append(text('p','details-context',e.relation));
  if(e.source)entry.append(source(e.source,e.line));
  info.append(entry)
 }
 g.append(info);
}
const pageNames=['research','graph','cases','ideas','lean','chats'];
let pane='overview';
const pins=new Set();
try{for(const id of JSON.parse(desk.pref('pins')||'[]'))if(byId.has(id))pins.add(id)}catch{}
function drawPins(){
 const list=$('pins');list.replaceChildren();
 if(!pins.size)list.append(text('div','minor','点研究标题旁的星标，收藏常看的课题。'));
 for(const id of pins){
  const x=byId.get(id),b=btn('',()=>{desk.reset();openStudy(id)},'navitem');
  b.title=id+' · '+x.title;b.append(desk.glyph('star',15),text('span','',b.title));list.append(b)
 }
}
function togglePin(id,b){
 if(pins.has(id))pins.delete(id);else pins.add(id);
 b.setAttribute('aria-pressed',pins.has(id));drawPins();
 if(!desk.save('pins',JSON.stringify([...pins])))notice('浏览器限制了存储，本次收藏仅在当前页面有效')
}
function address(x){
 const path='#'+pageNames[tab];
 if(!x)return path;
 const val=tab===4?x.name:x.id;
 const components=[path,encodeURIComponent(val)];
 if(tab===4)components.push(encodeURIComponent(x.file||''),String(x.line||0));
 if(tab===0&&pane!=='overview')components.push(pane);
 return components.join('/')
}
function locationBar(){
 $('title').textContent=categories[tab].label;
 $('crumb').textContent=active?(tab===5?date(active.updated):tab===4?active.name:active.id):'';
 $('crumb').title=$('crumb').textContent;
 const fragment=address(active);
 if(location.hash!==fragment)try{history.replaceState(null,'',fragment)}catch{}
}
function claimTrace(d,x){
 const claims=array(x.main_claims).filter(c=>Array.isArray(c.evidence)),refs=array(x.external_refs);
 const labels={lean:'Lean 声明',paper:'纸笔论证',finite:'有限检查',external:'外部结果',receipt:'核验记录'};
 const hits=array(x.trace_links);
 const box=node('details','links',text('summary','',claims.length?'逐条证据 · '+claims.length:hits.length?'证据追溯 · '+hits.length+' 处待核定位':'证据追溯与送审包'));
 box.append(text('p','details-context',claims.length?'位置按快照核对。链接打开本地原件，原件可能已有变化。':'这条记录未分列登记证据。可在 AgentAtlas 核对文稿引用与送审包附件。'));
 for(const c of claims){
  const part=node('details','',text('summary','',c.id+' · '+c.name));
  part.append(text('p','body',c.statement),text('p','details-context','适用范围　'+c.scope));
  for(const e of c.evidence){
   const current=e.anchor_state==='located';
   const state=current?'快照位置匹配':e.anchor_state==='missing'?'未找到原件':'版本或声明待核';
   const head=row(badge(labels[e.kind]),text('span','minor',state));
   const entry=node('div','edge-info',head);
   if(e.declaration)entry.append(text('p','mono body',e.declaration));
   if(e.ref)entry.append(text('p','details-context','参照文献　'+e.ref));
   if(e.note)entry.append(text('p','details-context',e.note));
   const loc='L'+e.line+(e.end_line>e.line?'–'+e.end_line:'');
   if(current)entry.append(source(e.source,e.line));
   else entry.append(text('p','body',e.source+' · '+loc));
   const identity=row(text('span','minor',loc+' · '+e.sha.slice(0,12)),btn('复制原件摘要',()=>copy(e.sha)));
   entry.append(identity);part.append(entry)
  }
  if(c.remaining)caution(part,c.remaining,'剩余前提与未覆盖部分');
  box.append(part)
 }
 if(hits.length){
  box.append(text('p','details-context','下列链接在目标文件内唯一命中声明。仅供定位，证明范围仍待核对。链接打开当前原件。'));
  for(const h of hits){
   const part=node('details','',text('summary','','L'+h.line+' → '+h.declaration));
   part.append(source(x.sources[0],h.line),source(h.target_path,h.target_line),
    row(text('span','minor','快照摘要 '+h.sha.slice(0,12)),btn('复制源码摘要',()=>copy(h.sha))));
   box.append(part)
  }
 }
 for(const ref of refs){
  const entry=node('div','edge-info',text('p','body',[ref.id,ref.title,ref.version,ref.locator].filter(Boolean).join(' · ')));
  if(web(ref.url))entry.append(link('查看外部文献 ↗',web(ref.url),'btn'));
  box.append(entry)
 }
 if(/^[A-Za-z0-9-]+$/.test(x.id)){
  const commands=row(btn('复制 AgentAtlas 送审包查询命令',()=>copy('python -B -X utf8 atlas.py query reviewpack --id '+x.id)));
  commands.append(btn('复制 MathAtlas 证据查询命令',()=>copy('python -B -X utf8 atlas.py trace '+x.id)));
  box.append(commands)
 }
 d.append(box)
}
function researchView(d,x){
 const relations=linesFor(x.id);
 const relatedSets=[['相关反例',cases,2],['候选与后续',ideas,3],['重点声明',lean,4]].map(([name,set,j])=>[name,set.filter(e=>slist(e).includes(x.id)),j]);
 const count=relatedSets.reduce((n,[,set])=>n+set.length,0);
 const tags=row();tags.classList.add('tags');
 for(const t of array(x.tags)){
  const b=btn(t,()=>{$('q').value=t;resetFilters();updateKeys();refresh(x)},'tag');
  b.prepend(desk.glyph('hash',13));tags.append(b)
 }
 if(tags.childElementCount)d.append(tags);
 function selectPane(value){
  if((tab===1)!==(value==='graph')){
   tab=value==='graph'?1:0;pane=tab===1?'overview':value;
   if(!categories[tab].filtered.includes(x)){$('q').value='';updateKeys()}
   refresh(x);return
  }
  pane=value;renderDetail()
 }
 const current=tab===1?'graph':pane;
 d.append(desk.tabs([
  ['研究概览','book',()=>selectPane('overview')],
  ['演化图','graph',()=>selectPane('graph'),relations.length],
  ['相关条目','grid',()=>selectPane('related'),count],
  ['原题与来源','file',()=>selectPane('sources')]
 ],['overview','graph','related','sources'].indexOf(current)));
 if(tab===1){
  graph(d,x);
  d.append(desk.section('研究结论','book'),text('p','body',x.summary||'详见原始资料。'));caution(d,x.limits);
  return
 }
 if(pane==='related'){
  for(const args of relatedSets)pickList(d,...args);
  if(!count)d.append(text('div','empty','当前快照中没有直接标注此编号的反例、方向或声明。'));
  return
 }
 if(pane==='sources'){
  for(const q of array(x.questions)){block(d,'原题 · '+q.label,q.question);block(d,'原轮范围 · '+q.group,q.scope)}
  if(x.novelty)block(d,'查新范围',x.novelty);
  const refs=row(thread(x.thread_id),web(x.url)?link('公开记录 ↗',web(x.url),'btn'):null);
  const chat=chats.find(c=>c.id===x.thread_id);
  if(x.thread_id&&chat)refs.append(btn('对话提要',()=>openTab(5,chat)));
  if(refs.childElementCount)d.append(refs);
  if(array(x.linked_threads).length){
   const threads=node('details','',text('summary','','关联对话依据 · '+x.linked_threads.length));
   for(const e of x.linked_threads)threads.append(row(thread(e.id),text('span','details-context',e.basis)));
   d.append(threads)
  }
  const files=array(x.sources);
  d.append(desk.section('原始资料 · '+fm(files.length),'file'));
  for(const file of files)d.append(source(file));
  if(!files.length)d.append(text('p','minor','当前快照无原件路径。'));
  return
 }
 d.append(desk.section('研究结论','book'),text('p','body',x.summary||'详见原始资料。'));
 caution(d,x.limits);
 const map=desk.preview(x.id,relations.map(e=>({...e,type:graphType(e)})),id=>openStudy(id,1),()=>selectPane('graph'));
 if(map)d.append(map);
 if(x.verification)d.append(desk.section('核验记录','check'),text('p','body',x.verification));
 claimTrace(d,x);
 const refs=row();
 for(const [label,set] of relatedSets)if(set.length)refs.append(btn(label+' · '+fm(set.length),()=>selectPane('related')));
 refs.append(btn('原题与来源',()=>selectPane('sources')));d.append(refs)
}
function renderDetail(reset=true){
 timerDraw=()=>{};const d=$('detail');d.replaceChildren();const x=active;
 if(reset)$('reader').scrollTop=0;
 locationBar();
 if(!x){
  const message=node('div','empty',text('h2','','没有匹配结果'),text('p','',query?'可减少关键词，或切换到其他有结果的分栏。':'尝试调整筛选条件。'));
  const options=row(btn('重置检索',()=>switchTo(tab,null,false)));
  for(const [i,c] of categories.entries())if(i!==tab&&query&&c.filtered.length)options.append(btn(c.label+' '+c.filtered.length,()=>switchTo(i)));
  message.append(options);d.append(message);return
 }
 const id=tab===4?x.name:x.id,meta=row(),actions=node('div','read-actions');
 if(tab<2){
  const star=desk.action('star','收藏研究',()=>togglePin(x.id,star));
  star.id='pin';star.setAttribute('aria-pressed',pins.has(x.id));actions.append(star)
 }
 actions.append(desk.action('link','复制本机链接',()=>copy(location.href.split('#')[0]+address(x))));
 actions.append(desk.action('copy',tab===4?'复制名称':'复制 ID',()=>copy(id),true));
 if(tab===5)meta.append(badge(provider(x.provider),provider(x.provider)==='Helium'?'green':'neutral'),badge(kinds[x.kind]||x.kind,'neutral'),badge(date(x.updated),'neutral'));
 else if(tab<2)meta.append(badge(x.id,'mono'),badge(x.status||cat(x),x.status==='原轮已验收'?'green':cat(x)==='内部复核'?'purple':'neutral'));
 else meta.append(badge(tab===4?'Lean':x.id,'mono'),badge(studyRef(x),'neutral'));
 d.append(node('div','heading',meta,actions),text('h2','',x.title||x.name||x.id));
 if(tab<2){
  researchView(d,x);
 }else if(tab===2){
  block(d,'被检验的断言',x.statement);block(d,'具体见证',x.witness);caution(d,x.scope,'反例的适用范围');block(d,'核验记录',x.verification);related(d,x);if(x.source)d.append(source(x.source,x.line))
 }else if(tab===3){
  const f=x.freshness||{};
  block(d,'研究问题',x.question);
  if(f.label)meta.append(badge(f.label,'neutral'));
  if(f.reason)caution(d,f.reason,f.label);
  if(f.remaining)block(d,'保留的边界与余项',f.remaining);
  if(f.successor)d.append(btn('查看后继 · '+f.successor,()=>switchTo(0,studies.find(v=>v.id===f.successor),false)));
  if(f.evidence)block(d,f.evidence.file+' L'+f.evidence.line+'–'+f.evidence.end,f.evidence.quote);
  block(d,f.stale?'原方法记录':'先尝试的方法',x.method);caution(d,x.stop,'何时停止或换方向');related(d,x);if(x.source)d.append(source(x.source,x.line));
  d.append(text('p','details-context',f.stale?'旧目标已归档。判断限于上列范围。':'候选方向仍需查新与验证。'))
 }else if(tab===4){
  d.append(text('pre','',x.signature||'请查下方源文件。'),btn('复制声明',()=>copy(x.signature||x.name)));
  related(d,x);if(x.file)d.append(source(x.file,x.line));d.append(text('p','details-context','此处展示收录的声明文本，完整的命名空间、变量、假设与证明以对应源码为准。'))
 }else{
  if(+x.archived)meta.append(badge('已归档','amber'));
  d.append(text('p','body',x.summary||'尚无可读摘要。'));
  if(x.provider==='helium')d.append(text('p','details-context','Helium 仅依据本地筛选的通用标签概括。请查原对话确认细节。'));
  if(x.local)block(d,'本地摘记',x.local);
  if(x.rounds!==undefined&&x.rounds!==null)d.append(text('p','details-context',Array.isArray(x.rounds)?str(x.rounds):'记录轮数 '+str(x.rounds)));
  const links=row(thread(x.id));links.classList.add('gap');if(x.summary)links.append(btn('复制摘要',()=>copy(x.summary)));d.append(links);
  d.append(text('p','mono muted gap',x.id));
  for(const s of studies.filter(s=>s.thread_id===x.id))d.append(btn(s.id+' · '+s.title,()=>openStudy(s.id),'jump'));
 }
}
function search(){updateKeys();resetFilters();if(!categories[tab].filtered.length){const hit=categories.findIndex(c=>c.filtered.length);if(hit!==-1){tab=hit;resetFilters()}}refresh()}
let timer;
$('q').addEventListener('input',e=>{clearTimeout(timer);if(!e.isComposing)timer=setTimeout(search,130)});
$('q').addEventListener('compositionend',()=>{clearTimeout(timer);timer=setTimeout(search,90)});
$('q').addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.isComposing){clearTimeout(timer);search()}});
$('clear').addEventListener('click',()=>{clearTimeout(timer);$('q').value='';search();$('q').focus()});
$('filter').addEventListener('change',()=>{filter=$('filter').value;refresh()});
window.addEventListener('resize',()=>requestAnimationFrame(()=>{
  timerDraw();desk.reveal($('list').querySelector('[aria-current=true]'))
 }));
 document.fonts.ready.then(()=>desk.reveal($('list').querySelector('[aria-current=true]')));
if('ResizeObserver' in window)new ResizeObserver(()=>requestAnimationFrame(timerDraw)).observe($('detail'));
function decodeKey(value){try{return decodeURIComponent(value)}catch{return value}}
function route(){
 const [view,key,extra,line]=location.hash.slice(1).split('/').map(decodeKey);
 const target=Math.max(0,pageNames.indexOf(view));
 const record=key?categories[target].rows.find(r=>target===4?r.name===key&&(!extra||((r.file||'')===extra&&String(r.line||0)===line)):r.id===key):null;
 switchTo(target,record||(target<2?first:null),false);
 if(target===0&&record&&['sources','related'].includes(extra)){pane=extra;renderDetail()}
 if(key&&!record)notice('当前快照未找到指定条目，已显示默认记录')
}
desk.init(q=>{
 const term=fold(q);
 const sections=categories.flatMap((c,i)=>fold(c.label).includes(term)?[['',c.label,()=>switchTo(i,null,false)]]:[]);
 const studiesFound=studies.filter(s=>fold([s.id,s.title]).includes(term)).sort((a,b)=>Number(fold(b.id)===term)-Number(fold(a.id)===term));
 return [...sections,...studiesFound.slice(0,9).map(x=>[x.id,x.title,()=>openStudy(x.id)])]
},()=>$('q'));
drawPins();
$('snapshot').onclick=$('resources').onclick=()=>{
 const b=$('copyStudy');b.hidden=tab>1||!active;
 if(!b.hidden){
  const id=active.id;
  b.replaceChildren(desk.glyph('copy',15),'复制研究编号 '+id);
  b.onclick=()=>{$('info').close();copy(id)}
 }
 $('info').showModal()
};
$('infoClose').onclick=()=>$('info').close();
$('built').textContent=date(stats.built);
$('resourceVersion').textContent=stats.resources?.rev?'AgentAtlas · v'+stats.resources.rev:'快照信息';
window.addEventListener('hashchange',route);
route();
})();
</script>
</body>
</html>
