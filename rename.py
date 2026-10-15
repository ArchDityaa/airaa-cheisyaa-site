#!/usr/bin/env python3
"""Rename the displayed author name 'Mike Wilcock' -> 'Airaa Cheisyaa'.

- Consistent across SSR HTML + RSC flight data + the JS chunk that holds the
  wordmark/hero letters, so React hydration stays exact.
- Protects URLs that contain the old name (domain, email, LinkedIn, GitHub).
- Rebuilds the per-letter hero animation spans to match the new name.
"""
import re, os, glob

SITE = '/tmp/opencode/mirror/site'
# Placeholders must NOT contain any replacement source string
# ("Mike", "Michael", "MIKE", "Wilcock", "WILCOCK", "ilcock").
P_LOW = '\u0000LOW0\u0000'   # mikewilcock (domain/email/linkedin)
P_GH  = '\u0000GH0\u0000'    # MikeWilcock  (github handle)

def gen_first(name):   # hero clip --first letters
    return ''.join(f'<span class="intro__letter" data-il="">{c}</span>' for c in name)
def gen_rest(name):    # hero clip --rest letters (italic)
    return ''.join(f'<span class="intro__letter intro__letter--italic" data-il="italic">{c}</span>' for c in name)

FIRST_RE = re.compile(r'(<span class="intro__clip intro__clip--first">)(?:<span class="intro__letter" data-il="">[^<]</span>)+(</span>)')
REST_RE  = re.compile(r'(<span class="intro__clip intro__clip--rest">)(?:<span class="intro__letter intro__letter--italic" data-il="italic">[^<]</span>)+(</span>)')

def transform(t):
    t = t.replace('mikewilcock', P_LOW)
    t = t.replace('MikeWilcock', P_GH)
    # full names first
    t = t.replace('Michael Wilcock', 'Airaa Cheisyaa')
    t = t.replace('Mike Wilcock', 'Airaa Cheisyaa')
    t = t.replace('MIKE WILCOCK', 'AIRAA CHEISYAA')
    # surname (full) then the split remainder used by the wordmark
    t = t.replace('Wilcock', 'Cheisyaa')
    t = t.replace('WILCOCK', 'CHEISYAA')
    t = t.replace('ilcock', 'heisyaa')
    # first name
    t = t.replace('Michael', 'Airaa')
    t = t.replace('Mike', 'Airaa')
    t = t.replace('MIKE', 'AIRAA')
    # the styled wordmark letter W -> C (hero box + header logo, HTML + JSX)
    t = t.replace('children:"w"', 'children:"c"')
    t = t.replace('>w<', '>c<')
    # rebuild hero per-letter spans
    t = FIRST_RE.sub(lambda m: m.group(1) + gen_first('Airaa') + m.group(2), t)
    t = REST_RE.sub(lambda m: m.group(1) + gen_rest('heisyaa') + m.group(2), t)
    # restore protected urls
    t = t.replace(P_LOW, 'mikewilcock')
    t = t.replace(P_GH, 'MikeWilcock')
    return t

files = []
files += glob.glob(os.path.join(SITE, '**', 'index.html'), recursive=True)
files += [os.path.join(SITE, 'llms.txt'), os.path.join(SITE, 'llms-full.txt')]
files += glob.glob(os.path.join(SITE, '_next', '**', '*.js'), recursive=True)

total = 0
for f in files:
    src = open(f, encoding='utf-8').read()
    if not re.search(r'Mike|Michael|Wilcock|mikewilcock', src):
        continue
    out = transform(src)
    if out != src:
        open(f, 'w', encoding='utf-8').write(out)
        n = src.count('Mike') + src.count('Michael') + src.count('Wilcock')
        total += 1
        print(f'{os.path.relpath(f, SITE):52s} changed ({n} name hits)')
print('files changed:', total)

# report
print('\n--- remaining display-name hits (should be 0) ---')
for f in files:
    s = open(f, encoding='utf-8').read()
    a = len(re.findall(r'\bMike\b', s)) + len(re.findall(r'\bMichael\b', s)) + s.count('Wilcock')
    if a:
        print(f'  {os.path.relpath(f, SITE)}: {a}')
print('--- new name hits ---')
s = open(os.path.join(SITE, 'index.html'), encoding='utf-8').read()
print('  index.html Airaa:', s.count('Airaa'), ' Cheisyaa:', s.count('Cheisyaa'))
print('--- urls preserved ---')
print('  mikewilcockdesign.com:', s.count('mikewilcockdesign.com'), ' github/MikeWilcock:', s.count('github.com/MikeWilcock'))
