#!/usr/bin/env bash
set -u
cd /tmp/opencode/mirror
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
SITE=site
mkdir -p "$SITE"

# 1. copy captured _next tree
mkdir -p "$SITE/_next"
cp -r work/next/_next/static "$SITE/_next/" 2>/dev/null

# 2. fetch the 12 fonts referenced by CSS (into media)
FONTS="21ca8f3f56c22ca2-s.p.14a9xpaqsbppk.woff2 30fd09fbaafebc17-s.p.3go__d1fwqfu8.woff2 4ae66b896b591e96-s.02aqyp7acl16b.woff2 4fa387ec64143e14.3f4zuumv8svu0.woff2 5ce348bf30bf5439.27spqqad3wyeo.woff2 6306c77e7c8268e4.34r5yzckw0h2s.woff2 797e433ab948586e.p.1v5bejj26fx9h.woff2 7d817b4c03b0c5f1.2jyz_zw3a8jit.woff2 7e314ccfd4e06172-s.1w76bu4vqxqqv.woff2 af21ab248943f479-s.0z23a3hpu8ttr.woff2 bbc41e54d2fcbd21.30bdpjkrtcces.woff2 ede9723bef64b582-s.32qwji8typ-o6.woff2"
mkdir -p "$SITE/_next/static/immutable/media"
for f in $FONTS; do
  [ -f "$SITE/_next/static/immutable/media/$f" ] && continue
  curl -sSL -A "$UA" -o "$SITE/_next/static/immutable/media/$f" "https://mikewilcockdesign.com/_next/static/immutable/media/$f"
done
echo "fonts: $(ls -1 $SITE/_next/static/immutable/media | wc -l)"

# 3. icons + text files
curl -sSL -A "$UA" -o "$SITE/icon-4usi79.png" "https://mikewilcockdesign.com/icon-4usi79.png"
curl -sSL -A "$UA" -o "$SITE/apple-icon-4usi79.png" "https://mikewilcockdesign.com/apple-icon-4usi79.png"
for t in robots.txt sitemap.xml llms.txt llms-full.txt; do
  curl -sSL -A "$UA" -o "$SITE/$t" "https://mikewilcockdesign.com/$t"
done
echo "text files:"; ls -la "$SITE"/*.txt "$SITE"/*.xml 2>/dev/null | awk '{print $5, $9}'

# 4. blob media -> media/<path>, via a URL<TAB>dest list + parallel curl
python3 - <<'PY' > work/blob_dl.tsv
import json
d=json.load(open('work/lists.json'))
blobs=set(d['image_blobs'])|set(d['blob_raw'])
from urllib.parse import urlparse
for u in sorted(blobs):
    p=urlparse(u).path.lstrip('/')
    print(f"{u}\tsite/media/{p}")
PY
echo "blob files to fetch: $(wc -l < work/blob_dl.tsv)"
export UA
xargs -a work/blob_dl.tsv -P 8 -n 2 -- bash -c '
  url="$0"; dest="$1"; mkdir -p "$(dirname "$dest")";
  [ -s "$dest" ] || curl -sSL --fail -A "$UA" -o "$dest" "$url" || echo "FAIL $url"
' 2>/dev/null
echo "media downloaded: $(find site/media -type f | wc -l) files, $(du -sh site/media | cut -f1)"
