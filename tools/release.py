"""Log a change and bump the build in one step.

Usage:
    python3 tools/release.py "feat: what changed" [--hash abc1234] [--bump minor|patch|none]

Every change to the site is logged in two places that must agree:
  * CHANGELOG.md (repo)
  * the DEV HISTORY CHRONICLES devlog inside index.html (metamorphosis.bin, dossier HISTORY)
and bumps window.OS_BUILD / window.OS_VERSION (shown on the boot screen and footer).

The day's heading reads "## DD/MM · build X.YY". Entries for the same day share it;
a later bump on the same day renames that heading to the new build.
"""
import argparse, datetime, json, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from bundle import OPEN_T  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / 'index.html'
CHANGELOG = ROOT / 'CHANGELOG.md'

ENCODERS = [
    lambda t: json.dumps(t, ensure_ascii=False)[1:-1],
    lambda t: json.dumps(t, ensure_ascii=False)[1:-1].replace('</', '<\\u002F'),
    lambda t: json.dumps(t, ensure_ascii=False)[1:-1].replace('</script', '<\\/script'),
    lambda t: json.dumps(t, ensure_ascii=False)[1:-1].replace('</', '<\\/'),
    lambda t: json.dumps(t)[1:-1],
]


def patch_template(html, edits):
    """Replace text inside the bundle's JSON template without re-encoding the rest."""
    b0 = html.find(OPEN_T) + len(OPEN_T)
    b1 = html.find('</script>', b0)
    raw = html[b0:b1]
    dec = json.loads(raw)
    for old, new in edits:
        assert dec.count(old) == 1, f'expected one {old[:60]!r}, found {dec.count(old)}'
        for f in ENCODERS:
            if raw.count(f(old)) == 1:
                raw = raw.replace(f(old), f(new))
                break
        else:
            raise SystemExit(f'could not locate {old[:60]!r} in raw template')
        dec = dec.replace(old, new)
    assert json.loads(raw) == dec
    return html[:b0] + raw + html[b1:]


def bump(v, how):
    major, minor = v.split('.')
    if how == 'none':
        return v
    if how == 'minor':
        return f'{major}.{int(minor) + 1:02d}' if len(minor) == 2 else f'{major}.{int(minor) + 1}'
    return f'{v}.1' if v.count('.') == 1 else re.sub(r'(\d+)$', lambda m: str(int(m.group(1)) + 1), v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('message')
    ap.add_argument('--hash', default=None, help='short commit hash; defaults to HEAD')
    ap.add_argument('--bump', default='minor', choices=['minor', 'patch', 'none'])
    a = ap.parse_args()
    h = a.hash or subprocess.check_output(['git', 'rev-parse', '--short=7', 'HEAD'], cwd=ROOT, text=True).strip()

    html = INDEX.read_text(encoding='utf-8')
    dec = json.loads(html[html.find(OPEN_T) + len(OPEN_T):html.find('</script>', html.find(OPEN_T))])
    cur = re.search(r'window\.OS_BUILD="([^"]+)"', dec).group(1)
    new = bump(cur, a.bump)
    ver_old = f'window.OS_BUILD="{cur}";window.OS_VERSION="{cur}"'
    ver_new = f'window.OS_BUILD="{new}";window.OS_VERSION="{new}"'

    day = datetime.date.today().strftime('%d/%m')
    year = datetime.date.today().year
    entry_os = f'*   \\`[lunarot-os:{h}]\\` {a.message}\n'
    entry_md = f'*   `[lunarot-os:{h}]` {a.message}\n'
    head = f'## {day} · build {new}\n'
    year_h = f'# ✦ {year}\n\n'

    # devlog inside the OS
    m = re.search(r'## ' + re.escape(day) + r'(?: · build [0-9.]+)?\n', dec)
    if m and dec.count(m.group(0)) == 1:
        edits = [(m.group(0), head + entry_os)]
    else:
        anchor = '# ✦ DEV HISTORY CHRONICLES\n\n' + year_h
        para_end = dec.index(anchor) + len(anchor)
        nxt = dec.index('\n## ', para_end) + 1
        edits = [(dec[para_end:nxt], dec[para_end:nxt] + head + entry_os + '\n')]
    if ver_old != ver_new:
        edits.append((ver_old, ver_new))
    html = patch_template(html, edits)
    INDEX.write_text(html, encoding='utf-8')

    # CHANGELOG.md
    md = CHANGELOG.read_text(encoding='utf-8')
    m = re.search(r'## ' + re.escape(day) + r'(?: · build [0-9.]+)?\n', md)
    if m:
        md = md.replace(m.group(0), head + entry_md, 1)
    else:
        md = md.replace(year_h, year_h + head + entry_md + '\n', 1)
    CHANGELOG.write_text(md, encoding='utf-8')
    print(f'build {cur} -> {new}; logged {h}: {a.message}')


if __name__ == '__main__':
    main()
