#!/usr/bin/env python3
"""Build the deployable static mirror.

Strategy: keep the original server-rendered HTML 100% byte-identical so React
hydration is exact. All URL resolution (Next image optimizer, Vercel Blob,
pretty URLs, analytics) is handled by a Service Worker (site/sw.js).

Injected (and nothing else changes byte-for-byte):
  1. <head>  : "mw-intro-cinematic" <style>  -> subtle cinematic polish applied
               ONLY while the site's own intro runs ([data-intro]); uses the site
               design tokens (bg #111010, text #edeae4, accent #7fa8ff).
  2. <body>  : "mw-intro-guard" script, placed BEFORE the site's inline boot
               script. With the forced SW reload the built-in intro was skipped;
               this makes it play exactly once per session, on the controlled load.
  3. </body> : "static-mirror" script (navigation isolation + SW registration).
"""
import os, re, glob

ROOT = '/tmp/opencode/mirror'
SRC = os.path.join(ROOT, '_src_pages')
SITE = os.path.join(ROOT, 'site')

# ---------------------------------------------------------------- 1. head CSS
HEAD_CSS = (
    '<style id="mw-intro-cinematic">'
    # vignette
    '[data-intro] .intro__bg::before{content:"";position:absolute;inset:0;pointer-events:none;'
    'background:radial-gradient(125% 105% at 50% 44%,rgba(0,0,0,0) 34%,rgba(0,0,0,.62) 100%);'
    'opacity:0;animation:mwVig 1100ms cubic-bezier(.16,1,.3,1) 100ms both}'
    # film grain
    '[data-intro] .intro__bg::after{content:"";position:absolute;inset:-60%;pointer-events:none;'
    'background-image:url("data:image/svg+xml;utf8,<svg xmlns=\'http://www.w3.org/2000/svg\' '
    'width=\'160\' height=\'160\'><filter id=\'n\'><feTurbulence type=\'fractalNoise\' '
    'baseFrequency=\'.85\' numOctaves=\'2\' stitchTiles=\'stitch\'/></filter>'
    '<rect width=\'100%\' height=\'100%\' filter=\'url(%23n)\' opacity=\'.55\'/></svg>");'
    'mix-blend-mode:overlay;opacity:0;will-change:transform,opacity;'
    'animation:mwGrainIn 900ms ease 60ms both,mwGrain 1000ms steps(5) 0ms infinite}'
    # soft accent bloom behind the lockup (absolute -> no flex layout shift)
    '[data-intro] .intro__lockup::before{content:"";position:absolute;inset:0;pointer-events:none;'
    'background:radial-gradient(44% 40% at 50% 50%,rgba(127,168,255,.17),rgba(127,168,255,0) 72%);'
    'opacity:0;animation:mwBloom 1500ms cubic-bezier(.16,1,.3,1) 180ms both}'
    # accent glow on the branded pieces
    '[data-intro] .intro__box{box-shadow:0 0 0 1px rgba(127,168,255,.35),0 0 58px rgba(127,168,255,.4)}'
    '[data-intro] .intro__line{box-shadow:0 0 16px rgba(127,168,255,.6)}'
    '[data-intro] .intro__count{text-shadow:0 0 30px rgba(127,168,255,.3)}'
    '[data-intro] .intro__letter{text-shadow:0 0 34px rgba(237,234,228,.13)}'
    '@keyframes mwVig{from{opacity:0}to{opacity:1}}'
    '@keyframes mwGrainIn{from{opacity:0}to{opacity:.055}}'
    '@keyframes mwGrain{0%{transform:translate3d(0,0,0)}25%{transform:translate3d(-2.5%,1.5%,0)}'
    '50%{transform:translate3d(2%,-2.5%,0)}75%{transform:translate3d(-1.5%,-2%,0)}'
    '100%{transform:translate3d(2.5%,1%,0)}}'
    '@keyframes mwBloom{from{opacity:0;transform:scale(.93)}to{opacity:1;transform:none}}'
    '@media (prefers-reduced-motion:reduce){[data-intro] .intro__bg::after{animation:none;opacity:.04}'
    '[data-intro] .intro__bg::before{animation:none;opacity:1}'
    '[data-intro] .intro__lockup::before{animation:none;opacity:1}}'
    '</style>'
)

# ------------------------------------------------------- 2. body guard script
# Runs BEFORE the site's boot script (which sets <html data-intro="run"> only when
# sessionStorage['mw-intro'] is empty). The mirror's first load is uncontrolled by
# the SW and is followed by one forced reload, which used to swallow the intro.
BODY_GUARD = (
    '<script id="mw-intro-guard">(function(){try{'
    'if(!("serviceWorker"in navigator))return;'
    'var secure=location.protocol==="https:"||location.hostname==="localhost"||location.hostname==="127.0.0.1";'
    'if(!secure)return;'
    'if(navigator.serviceWorker.controller){'
    # controlled load: if we owed an intro after the forced reload, allow it now
    'if(sessionStorage.getItem("mw-intro-pending")){sessionStorage.removeItem("mw-intro");'
    'sessionStorage.removeItem("mw-intro-pending");}'
    '}else{'
    # uncontrolled first load: suppress the (soon interrupted) intro and mark it owed
    'sessionStorage.setItem("mw-intro","1");sessionStorage.setItem("mw-intro-pending","1");}'
    '}catch(e){}})();</script>'
)

# ------------------------------------------------------------- 3. tail snippet
SNIPPET = (
    '<script id="static-mirror">(function(){'
    # ---- force full-page navigation instead of Next.js client (RSC) routing ----
    'try{var _f=window.fetch;window.fetch=function(u,o){try{'
    'var url=(typeof u==="string")?u:(u&&u.url)||"";'
    'var h=o&&o.headers;var rsc=h&&(h.RSC||h.rsc);'
    'if(rsc||/[?&]_rsc=/.test(url))return Promise.reject(new Error("rsc-disabled"));'
    '}catch(e){}return _f.apply(this,arguments);};}catch(e){}'
    'document.addEventListener("click",function(e){'
    'if(e.defaultPrevented||e.button!==0||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;'
    'var a=e.target&&e.target.closest?e.target.closest("a"):null;if(!a)return;'
    'var href=a.getAttribute("href");if(!href)return;'
    'if(href.charAt(0)==="#"||/^(mailto:|tel:|javascript:)/i.test(href))return;'
    'if(a.target&&a.target!=="_self")return;if(a.hasAttribute("download"))return;'
    'var u;try{u=new URL(a.href,location.href);}catch(x){return;}'
    'if(u.origin!==location.origin)return;'
    'e.preventDefault();e.stopPropagation();e.stopImmediatePropagation();'
    'location.assign(u.pathname+u.search+u.hash);},true);'
    # ---- register the service worker (one clean reload so the first load is controlled) ----
    'if("serviceWorker"in navigator){'
    'var _rl=false;'
    'function _sw(){try{if(_rl||!navigator.serviceWorker.controller)return;'
    'if(sessionStorage.getItem("mw-sw"))return;_rl=true;sessionStorage.setItem("mw-sw","1");'
    'location.reload();}catch(e){}}'
    'navigator.serviceWorker.addEventListener("controllerchange",_sw);'
    'window.addEventListener("load",function(){'
    'navigator.serviceWorker.register("/sw.js").then(function(){if(navigator.serviceWorker.controller)_sw();})'
    # if SW registration fails there will be no forced reload -> release the owed intro
    '.catch(function(){try{sessionStorage.removeItem("mw-intro-pending");'
    'sessionStorage.removeItem("mw-intro");}catch(e){}});});}'
    '})();</script>'
)

def route_of(fn):
    b = os.path.basename(fn)[:-5]
    return '/' if b == 'ROOT' else '/' + b.replace('__', '/')

def out_path(route):
    return os.path.join(SITE, 'index.html') if route == '/' else os.path.join(SITE, route.strip('/'), 'index.html')

def inject(html):
    if '</head>' in html:
        html = html.replace('</head>', HEAD_CSS + '</head>', 1)
    m = re.search(r'<body[^>]*>', html)
    if m:
        html = html[:m.end()] + BODY_GUARD + html[m.end():]
    if '</body>' in html:
        html = html.replace('</body>', SNIPPET + '</body>', 1)
    else:
        html = html + SNIPPET
    return html

# clean previously built pages
for f in glob.glob(os.path.join(SITE, '**', 'index.html'), recursive=True):
    os.remove(f)

count = 0
for f in sorted(glob.glob(os.path.join(SRC, '*.html'))):
    route = route_of(f)
    html = inject(open(f, encoding='utf-8').read())
    dest = out_path(route)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    open(dest, 'w', encoding='utf-8').write(html)
    count += 1
    print(f'{route:28s} -> {os.path.relpath(dest, ROOT)}')
print('pages written:', count)
print('unchanged byte-for-byte except injected style/guard/snippet:', count)
