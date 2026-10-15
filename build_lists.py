import re, os, glob, json, urllib.parse, collections

PAGES = glob.glob('/tmp/opencode/mirror/_src_pages/*.html')
NEXT_DIR = '/tmp/opencode/mirror/work/next'
BLOB_HOST = '9jombptrb8huankv.public.blob.vercel-storage.com'

next_assets = set()      # /_next/... paths to fetch (no query)
image_encoded = set()    # decoded blob urls coming from /_next/image?url=
blob_raw = set()         # raw blob urls found in flight/HTML
icons = set()
page_links = set()
other_root = set()

html_all = ''
for f in PAGES:
    html_all += open(f, encoding='utf-8').read()

# 1. /_next/static refs
for m in re.findall(r'/_next/static/[A-Za-z0-9._/\-]+', html_all):
    next_assets.add(m)

# 2. /_next/image?url=<encoded>&w=..&q=..  (also &amp; / \u0026 escaped forms)
def clean(u):
    return u.split('u0026')[0].split('#')[0].rstrip('\\')
for m in re.findall(r'/_next/image\?url=([^"&\s]+)', html_all):
    image_encoded.add(clean(urllib.parse.unquote(m)))

# 3. raw blob urls  (flight data escapes '&' as \u0026 -> strip any u0026 tail)
for m in re.findall(r'https://' + re.escape(BLOB_HOST) + r'/[^\s"\'\\<>)]+', html_all):
    m = m.split('#')[0].split('u0026')[0].rstrip('\\')
    blob_raw.add(m)

# 4. icons / other root-level files
for m in re.findall(r'<link[^>]+href="(/[^"]+)"', html_all):
    if m.startswith('/_next/'): continue
    if m.startswith('/icon') or m.startswith('/apple-icon'):
        icons.add(m.split('?')[0])
    elif re.search(r'\.(png|jpg|jpeg|svg|ico|webp|txt|xml|webmanifest)$', m):
        other_root.add(m)

# 5. extra .js chunk names referenced inside chunk sources
chunk_js = set()
for root, _, files in os.walk(NEXT_DIR):
    for fn in files:
        if fn.endswith('.js'):
            txt = open(os.path.join(root, fn), encoding='utf-8', errors='ignore').read()
            for m in re.findall(r'["\']([0-9a-z_\-]{8,})\.js["\']', txt):
                chunk_js.add(m + '.js')
# fonts referenced by CSS
fonts = set()
for root, _, files in os.walk(NEXT_DIR):
    for fn in files:
        if fn.endswith('.css'):
            txt = open(os.path.join(root, fn), encoding='utf-8', errors='ignore').read()
            for m in re.findall(r'url\(["\']?\.\./media/([^)"\']+)', txt):
                fonts.add(m)

# page links (internal nav)
for m in re.findall(r'href="(/[a-z0-9/\-]*)"', html_all):
    page_links.add(m)

print("next_assets:", len(next_assets))
print("image_encoded(unique blob):", len(image_encoded))
print("blob_raw:", len(blob_raw))
print("icons:", sorted(icons))
print("other_root:", sorted(other_root))
print("extra chunk .js names:", sorted(chunk_js))
print("fonts:", sorted(fonts))
print("page_links:", sorted(page_links))

json.dump({
  'next_assets': sorted(next_assets),
  'image_blobs': sorted(image_encoded),
  'blob_raw': sorted(blob_raw),
  'icons': sorted(icons),
  'other_root': sorted(other_root),
  'extra_chunks': sorted(chunk_js),
  'fonts': sorted(fonts),
  'page_links': sorted(page_links),
}, open('/tmp/opencode/mirror/work/lists.json','w'), indent=1)

all_blobs = set()
for u in image_encoded | blob_raw:
    all_blobs.add(u)
print("\nTOTAL unique blob media:", len(all_blobs))
