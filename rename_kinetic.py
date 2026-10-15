#!/usr/bin/env python3
"""Second pass: rename the per-letter 'kinetic' hero title.

The hero (h1.hero__name) renders the name as one <span class="kinetic__letter"
data-char="X"> per letter, shown through CSS ::before{content:attr(data-char)}.
Those single-char attributes were missed by the first (contiguous) pass, and the
same expanded spans also live in the RSC flight payload -> both must change to
keep React hydration identical.

Only the home hero spells "Mike"/"Wilcock"; other pages spell page titles.
"""
import re, glob, os

SITE = '/tmp/opencode/mirror/site'

# DOM: <span class="kinetic__letter" data-char="M" data-k="420" data-in=""></span>
DOM_RE = re.compile(
    r'<span class="kinetic__letter" data-char="([^"]*)" data-k="420" data-in=""></span>')

# RSC flight (escaped): [\"$\",\"span\",\"0-0\",{\"className\":\"kinetic__letter\",\"data-char\":\"M\",\"data-k\":\"420\",\"data-in\":\"\"}]
FLT_RE = re.compile(
    r'\[\\"\$\\",\\"span\\",\\"0-(\d+)\\",\{\\"className\\":\\"kinetic__letter\\",'
    r'\\"data-char\\":\\"([^"]*?)\\",\\"data-k\\":\\"420\\",\\"data-in\\":\\"\\"\}\]')

RENAME = {'Mike': 'Airaa', 'Wilcock': 'Cheisyaa'}

def dom_span(c):
    return ('<span class="kinetic__letter" data-char="%s" data-k="420" '
            'data-in=""></span>' % c)

def flt_span(i, c):
    return ('[\\"$\\",\\"span\\",\\"0-%d\\",{\\"className\\":\\"kinetic__letter\\",'
            '\\"data-char\\":\\"%s\\",\\"data-k\\":\\"420\\",\\"data-in\\":\\"\\"}]' % (i, c))

def group_runs(matches, text):
    """Group matches that are directly adjacent (DOM) or separated only by commas (flight)."""
    runs, cur = [], []
    for m in matches:
        if cur:
            gap = text[cur[-1].end():m.start()]
            if len(gap) <= 3 and set(gap) <= set(',[]'):
                cur.append(m)
                continue
        if cur:
            runs.append(cur)
        cur = [m]
    if cur:
        runs.append(cur)
    return runs

def fix(text, regex, char_group, is_flight):
    matches = list(regex.finditer(text))
    if not matches:
        return text
    out, last = [], 0
    for run in group_runs(matches, text):
        spelled = ''.join(m.group(char_group) for m in run)
        if spelled not in RENAME:
            continue
        new = RENAME[spelled]
        if is_flight:
            # flight array elements are comma-separated; the consumed run text
            # contained those commas, so re-insert them here
            repl = ','.join(flt_span(i, c) for i, c in enumerate(new))
        else:
            # DOM spans are directly adjacent, no separator
            repl = ''.join(dom_span(c) for c in new)
        out.append(text[last:run[0].start()])
        out.append(repl)
        last = run[-1].end()
    out.append(text[last:])
    return ''.join(out)

files = [SITE + '/index.html'] + sorted(glob.glob(SITE + '/**/index.html', recursive=True))
changed = 0
for f in sorted(set(files)):
    s = open(f, encoding='utf-8').read()
    n = fix(s, DOM_RE, 1, False)
    n = fix(n, FLT_RE, 2, True)
    if n != s:
        open(f, 'w', encoding='utf-8').write(n)
        changed += 1
        print('fixed:', os.path.relpath(f, SITE))
print('files changed:', changed)

# report
s = open(SITE + '/index.html', encoding='utf-8').read()
def runs(text, regex, gi):
    return [''.join(m.group(gi) for m in r) for r in group_runs(list(regex.finditer(text)), text)]
print('\nindex.html DOM runs :', runs(s, DOM_RE, 1))
print('index.html FLT runs :', runs(s, FLT_RE, 2))
