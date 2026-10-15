#!/usr/bin/env python3
"""Build the deployable static mirror.

Strategy: keep the original server-rendered HTML 100% byte-identical so React
hydration is exact. All URL resolution (Next image optimizer, Vercel Blob,
pretty URLs, analytics) is handled by a Service Worker (site/sw.js).
Only a tiny registration + navigation-isolation script is injected.
"""
import os, glob

ROOT = '/tmp/opencode/mirror'
SRC = os.path.join(ROOT, '_src_pages')
SITE = os.path.join(ROOT, 'site')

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
    'navigator.serviceWorker.register("/sw.js").then(function(){if(navigator.serviceWorker.controller)_sw();}).catch(function(){});});}'
    '})();</script>'
)

def route_of(fn):
    b = os.path.basename(fn)[:-5]
    return '/' if b == 'ROOT' else '/' + b.replace('__', '/')

def out_path(route):
    return os.path.join(SITE, 'index.html') if route == '/' else os.path.join(SITE, route.strip('/'), 'index.html')

# clean previously built pages
for f in glob.glob(os.path.join(SITE, '**', 'index.html'), recursive=True):
    os.remove(f)

count = 0
for f in sorted(glob.glob(os.path.join(SRC, '*.html'))):
    route = route_of(f)
    html = open(f, encoding='utf-8').read()
    if '</body>' in html:
        html = html.replace('</body>', SNIPPET + '</body>', 1)
    else:
        html = html + SNIPPET
    dest = out_path(route)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    open(dest, 'w', encoding='utf-8').write(html)
    count += 1
    print(f'{route:28s} -> {os.path.relpath(dest, ROOT)}')
print('pages written:', count)
print('unchanged byte-for-byte except injected snippet:', count)
