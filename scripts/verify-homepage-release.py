#!/usr/bin/env python3
"""Verify an exact homepage release, without changing hosting or executing analytics."""
import argparse
import base64
import hashlib
import json
import re
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
REPO = 'readypackets/ReadyPackets-Marketing-Site'
ORIGIN = 'https://www.readypackets.com'
EXPECTED = {'Static marketing site validation', 'Publish Hostinger static branch'}
HEADERS = {'User-Agent': 'ReadyPackets homepage release verification (read-only)',
           'Referer': ORIGIN + '/', 'Cache-Control': 'no-cache'}
IDS = ['8yhyoRTAix8', 'Rf2ccqA9Hck', 'Q2rzpBO6wDo', 'q25nVYmujYM',
       'neanF-Gpc4w', 'o0x4x9Ym_3U', 'HdivkKw4N6I', 'G4ihEgnN81A']
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('sha')
parser.add_argument('--ci-only', action='store_true')
parser.add_argument('--output-dir', type=Path, default=ROOT / 'docs')
parser.add_argument('--evidence-prefix', choices=['HOMEPAGE', 'GLASS'], default='HOMEPAGE')
args = parser.parse_args()
assert re.fullmatch(r'[a-f0-9]{40}', args.sha)
args.output_dir.mkdir(parents=True, exist_ok=True)


def gh(*argv):
    return subprocess.check_output(['gh', *argv], cwd=ROOT, text=True, timeout=60)


def save(name, content):
    (args.output_dir / name).write_text(json.dumps(content, indent=2) + '\n')


def get(path):
    response = requests.get(ORIGIN + path, headers=HEADERS, timeout=35)
    # Static documents declare UTF-8; requests otherwise assumes Latin-1 for text/html.
    # Response bytes and actual security-header strings remain unmodified.
    response.encoding = 'utf-8'
    return response


end = time.monotonic() + 480
while True:
    runs = json.loads(gh('run', 'list', '--repo', REPO, '--commit', args.sha, '--limit',
                         '10', '--json', 'databaseId,name,status,conclusion,url,headSha'))
    relevant = [r for r in runs if r['name'] in EXPECTED]
    print('GitHub: ' + ('; '.join(f"{r['name']}: {r['status']}/{r['conclusion']}" for r in relevant)
                       or 'waiting for exact-commit workflows'), flush=True)
    if any(r['status'] == 'completed' and r['conclusion'] != 'success' for r in relevant):
        raise RuntimeError(f'Exact-commit workflow failed: {relevant}')
    if {r['name'] for r in relevant} == EXPECTED and all(r['status'] == 'completed' for r in relevant):
        break
    if time.monotonic() > end:
        raise TimeoutError('Exact-commit workflows did not finish in eight minutes')
    time.sleep(15)
marker_data = json.loads(gh('api', f'repos/{REPO}/contents/.readypackets-source-commit?ref=hostinger-static'))
marker = base64.b64decode(marker_data['content']).decode().strip()
assert marker == args.sha, f'Generated deployment branch points to {marker}'
save(f'GITHUB_{args.evidence_prefix}_PUBLICATION_2026-12-28.json', {
    'checkedAt': datetime.now(timezone.utc).isoformat(), 'sourceCommit': args.sha,
    'runs': relevant, 'deployBranchSourceMarker': marker})
print('Exact CI and generated deployment marker passed.', flush=True)
if args.ci_only:
    raise SystemExit(0)

revision = re.search(r'/assets/css/site.css\?v=([a-f0-9]{12})',
                     (ROOT / 'dist/index.html').read_text())[1]
end = time.monotonic() + 300
while True:
    home = get('/')
    privacy = get('/privacy.html')
    llms = get('/llms.txt')
    ready = home.status_code == privacy.status_code == llms.status_code == 200
    ready = ready and 'id="home-overview-title">Company Overview</h2>' in home.text
    ready = ready and home.text.count('data-tutorial-video ') == 1
    ready = ready and 'Home page Company Overview' in privacy.text
    ready = ready and ORIGIN + '/#company-overview' in llms.text
    ready = ready and f'/assets/css/site.css?v={revision}' in home.text
    print('Live homepage: ' + ('updated HTML/privacy/AI guide found' if ready else 'waiting for new content'), flush=True)
    if ready:
        break
    if time.monotonic() > end:
        raise TimeoutError('New homepage content did not reach live hosting in five minutes')
    time.sleep(20)

paths = ['/', '/process.html', '/solutions.html', '/tutorials.html', '/faq.html', '/about.html',
         '/contact.html', '/privacy.html', '/accessibility.html', '/terms/', '/refunds/', '/missing/deep/page']


def check_page(path):
    r = get(path)
    assert r.status_code == (404 if path == '/missing/deep/page' else 200), (path, r.status_code)
    assert f'/assets/css/site.css?v={revision}' in r.text, path
    csp = r.headers.get('Content-Security-Policy', '')
    assert "frame-ancestors 'none'" in csp and 'unsafe-inline' not in csp and 'unsafe-eval' not in csp, path
    assert 'frame-src https://www.youtube-nocookie.com ' in csp, path
    assert r.headers.get('X-Frame-Options', '').upper() == 'DENY', path
    assert r.headers.get('Referrer-Policy') == 'strict-origin-when-cross-origin', path
    policy = r.headers.get('Permissions-Policy', '')
    assert 'autoplay=("https://www.youtube-nocookie.com")' in policy, (path, policy)
    assert 'camera=()' in policy and 'microphone=()' in policy
    assert r.headers.get('X-Content-Type-Options') == 'nosniff', path
    assert 'data-google-container="GTM-KBV88BVM"' in r.text, path
    if path == '/':
        assert r.text.count('data-tutorial-video ') == r.text.count('data-watch-link') == 1
        assert 'data-video-id="8yhyoRTAix8" data-video-title="Company Overview"' in r.text
        assert 'href="#company-overview">Watch Company Overview' in r.text
        assert 'src="/assets/tutorials/8yhyoRTAix8.jpg"' in r.text
        assert 'href="https://www.youtube.com/watch?v=8yhyoRTAix8"' in r.text
        assert 'playing a video does not turn on this website’s optional Analytics' in r.text
        assert not re.search(r'<iframe|<video', r.text, re.I)
        assert 'rel="canonical" href="https://www.readypackets.com/"' in r.text
        schemas = [json.loads(m[1]) for m in re.finditer(r'<script type="application/ld\+json">([\s\S]*?)</script>', r.text)]
        schema = next(s for s in schemas if s['@type'] == 'WebPage')
        assert schema['hasPart']['@id'] == ORIGIN + '/#company-overview'
        assert schema['hasPart']['about']['url'] == 'https://www.youtube.com/watch?v=8yhyoRTAix8'
    if path == '/tutorials.html':
        assert all(f'data-video-id="{video_id}"' in r.text for video_id in IDS)
        assert r.text.count('data-watch-link') == 8 and r.text.count('data-tutorial-packet=') == 7
        assert not re.search(r'<iframe|<video', r.text, re.I)
        assert 'CollectionPage' in r.text and 'tutorial-thumbnail__poster' in r.text
    if path == '/privacy.html':
        assert 'December 28, 2026' in r.text and 'Home page Company Overview' in r.text
    if path in ['/', '/solutions.html']:
        assert r.text.count('class="packet-card__tutorial"') == 7
        assert r.text.count('class="packet-offering"') == 115
    return {'path': path, 'status': r.status_code,
            'headers': {k: r.headers.get(k) for k in ['Content-Security-Policy', 'Permissions-Policy',
                         'X-Frame-Options', 'Referrer-Policy', 'X-Content-Type-Options']}}


with ThreadPoolExecutor(max_workers=4) as pool:
    pages = list(pool.map(check_page, paths))
files = ['assets/css/site.css', 'assets/js/site.js', 'assets/js/theme.js', 'assets/js/google-analytics.js']
files += [f'assets/tutorials/{p.name}' for p in (ROOT / 'dist/assets/tutorials').iterdir() if p.is_file()]


def check_asset(file):
    r = get(f'/{file}?v={revision}')
    expected = (ROOT / 'dist' / file).read_bytes()
    assert r.status_code == 200 and r.content == expected, (file, r.status_code)
    return {'path': file, 'byteMatchesTestedArtifact': True, 'sha256': hashlib.sha256(r.content).hexdigest()}


with ThreadPoolExecutor(max_workers=4) as pool:
    assets = list(pool.map(check_asset, files))
discovery = []
for file in ['sitemap.xml', 'llms.txt', 'ai.txt', 'robots.txt']:
    r = get('/' + file)
    assert r.status_code == 200, (file, r.status_code)
    if file == 'llms.txt':
        assert ORIGIN + '/#company-overview' in r.text
    if file == 'robots.txt':
        assert 'OAI-SearchBot' in r.text and 'ChatGPT-User' in r.text
        assert 'search=yes,ai-input=yes,ai-train=no' in r.text
    discovery.append({'path': file, 'status': r.status_code})
save(f'LIVE_{args.evidence_prefix}_MARKETING_CHECK_2026-12-28.json', {
    'checkedAt': datetime.now(timezone.utc).isoformat(), 'sourceCommit': args.sha,
    'assetRevision': revision, 'pages': pages, 'assets': assets, 'discoveryFiles': discovery,
    'providerPlaybackVerifiedByThisScript': False, 'hostingSettingsChanged': False})
print(f'LIVE ACCEPTED: {len(pages)} routes, {len(assets)} exact-byte assets, four discovery files and new homepage content.', flush=True)
