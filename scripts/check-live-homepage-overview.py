#!/usr/bin/env python3
"""Read-only live homepage controls/provider observations; no login or analytics activation."""
import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = 'https://www.readypackets.com'
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--glass', action='store_true', help='Verify styled surfaces and preserve earlier homepage evidence.')
args = parser.parse_args()
OUTPUT = ROOT / ('docs/LIVE_HOMEPAGE_BROWSER_CHECK_2026-12-28-glass.json' if args.glass else 'docs/LIVE_HOMEPAGE_BROWSER_CHECK_2026-12-28.json')
SHOTS = ROOT / ('docs/screenshots/2026-12-28-glass' if args.glass else 'docs/screenshots/2026-12-28-homepage')
revision = re.search(r'site.css\?v=([a-f0-9]{12})', (ROOT / 'dist/index.html').read_text())[1]
SHOTS.mkdir(parents=True, exist_ok=True)
results = []

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/chromium', headless=True,
                               args=['--no-sandbox'])
    try:
        for width in [390, 1440]:
            for mode in ['light', 'dark']:
                context = browser.new_context(viewport={'width': width, 'height': 1000},
                                              color_scheme=mode)
                requests = []
                optional = []
                page = context.new_page()
                page.on('request', lambda r: requests.append(r.url))

                def gate(route):
                    url = route.request.url
                    if any(host in url for host in ['googletagmanager.com', 'google-analytics.com',
                                                    'clarity.ms', 'posthog.com', 'doubleclick.net']):
                        optional.append(url)
                        route.abort()
                    else:
                        route.continue_()

                context.route('**/*', gate)
                response = page.goto(ORIGIN + '/#company-overview', wait_until='domcontentloaded',
                                     timeout=45000)
                assert response.status == 200
                page.locator('[data-consent-essential]').click()
                section = page.locator('#company-overview')
                section.scroll_into_view_if_needed()
                play = section.locator('[data-video-play]')
                close = section.locator('[data-video-close]')
                assert play.is_visible() and section.locator('iframe').count() == 0
                assert not any('youtube' in url or 'ytimg' in url for url in requests)
                assert not optional
                assert section.locator('[data-watch-link]').get_attribute('href') == 'https://www.youtube.com/watch?v=8yhyoRTAix8'
                styles = page.evaluate("""() => ({revision: document.querySelector('link[href*="site.css"]').href,
                    headerGradient: getComputedStyle(document.querySelector('.header')).backgroundImage,
                    cardGradient: getComputedStyle(document.querySelector('.hero-card')).backgroundImage,
                    cardShadow: getComputedStyle(document.querySelector('.hero-card')).boxShadow})""")
                if args.glass:
                    assert f'site.css?v={revision}' in styles['revision']
                    assert 'linear-gradient' in styles['headerGradient'] and 'linear-gradient' in styles['cardGradient']
                    assert 'inset' in styles['cardShadow']
                consent_before = page.evaluate("localStorage.getItem('rp_website_consent_v3')")
                play.focus()
                page.keyboard.press('Enter')
                iframe = section.locator('iframe')
                iframe.wait_for(state='visible', timeout=10000)
                assert '/embed/8yhyoRTAix8?' in iframe.get_attribute('src')
                assert iframe.get_attribute('title') == 'Company Overview — YouTube video player'
                assert iframe.get_attribute('referrerpolicy') == 'strict-origin-when-cross-origin'
                assert close.evaluate('node => node === document.activeElement')
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
                assert iframe.bounding_box()['width'] >= 200 and iframe.bounding_box()['height'] >= 200
                page.wait_for_timeout(5000)
                frame = iframe.element_handle().content_frame()
                text = ''
                error = None
                try:
                    text = frame.locator('body').inner_text(timeout=8000)[:1600]
                except Exception as exc:
                    error = type(exc).__name__
                media = []
                try:
                    media = frame.evaluate('Array.from(document.querySelectorAll("video")).map(v => ({paused:v.paused,currentTime:v.currentTime,readyState:v.readyState,error:v.error?.code || null}))')
                except Exception as exc:
                    error = error or type(exc).__name__
                challenge = 'not a bot' in text.lower() or 'sign in to confirm' in text.lower()
                playing = any(not item['paused'] and item['currentTime'] > 0 and item['readyState'] >= 2 for item in media)
                shot = SHOTS / f'live-homepage-{width}-{mode}.png'
                section.screenshot(path=str(shot), timeout=15000)
                close.focus()
                page.keyboard.press('Space')
                assert section.locator('iframe').count() == 0
                assert play.evaluate('node => node === document.activeElement')
                assert consent_before == page.evaluate("localStorage.getItem('rp_website_consent_v3')")
                assert not optional
                results.append({'width': width, 'theme': mode, 'controlsPassed': True,
                                'noProviderBeforeChoice': True, 'consentUnchanged': True,
                                'closeUnloadsAndRefocuses': True,
                                'style': styles,
                                'provider': {'challenge': challenge, 'playbackObserved': playing,
                                             'bodyExcerpt': text, 'media': media, 'inspectionError': error},
                                'screenshot': str(shot.relative_to(ROOT))})
                print(f'Live homepage {width}/{mode}: controls passed; playback={playing}; challenge={challenge}', flush=True)
                context.close()
    finally:
        browser.close()

OUTPUT.write_text(json.dumps({'checkedAt': datetime.now(timezone.utc).isoformat(),
                             'origin': ORIGIN, 'cases': results,
                             'providerPlaybackIsSeparateFromControls': True,
                             'optionalAnalyticsNeverActivated': True}, indent=2) + '\n')
print(f'Live homepage evidence: {OUTPUT}', flush=True)
