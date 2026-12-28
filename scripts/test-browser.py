#!/usr/bin/env python3
"""Optional development regression runner; requires Playwright + Chromium, not site dependencies."""
import json
import re
import threading
from datetime import datetime, timezone
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
CSP = re.search(r'Header always set Content-Security-Policy "([^"]+)"', (DIST / ".htaccess").read_text())[1]
PAGES = ["/", "/process.html", "/solutions.html", "/tutorials.html", "/faq.html", "/about.html", "/contact.html", "/privacy.html", "/accessibility.html", "/terms/", "/refunds/", "/missing/deep/page"]
KEY = "rp_website_consent_v3"
results = []
WIDTHS = [320, 390, 640, 768, 1024, 1101, 1280, 1440]
SCREENSHOTS = ROOT / "docs" / "screenshots" / "2026-12-27-embedded"
SCREENSHOTS.mkdir(parents=True, exist_ok=True)


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def end_headers(self):
        self.send_header("Content-Security-Policy", CSP)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        super().end_headers()

    def send_error(self, code, message=None, explain=None):
        if code == 404:
            body = (DIST / "404.html").read_bytes()
            self.send_response(404)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            super().send_error(code, message, explain)


server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=str(DIST)))
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}"


def check(name, fn):
    fn()
    results.append(name)
    print(f"Browser PASS: {name}", flush=True)


def saved(analytics, advertising=False):
    return {"version": 3, "analytics": analytics, "advertising": advertising, "updatedAt": datetime.now(timezone.utc).isoformat()}


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path="/usr/bin/chromium", headless=True, args=["--no-sandbox"])
    context = browser.new_context(viewport={"width": 1440, "height": 1000})
    external = []
    errors = []

    def intercept(route):
        if route.request.url.startswith(base):
            route.continue_()
        else:
            external.append(route.request.url)
            route.fulfill(status=200, content_type="application/javascript", body="/* Mock provider: no telemetry sent. */")

    context.route("**/*", intercept)
    page = context.new_page()
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("console", lambda message: errors.append(message.text) if message.type == "error" and "Content Security Policy" in message.text else None)

    def fresh():
        page.goto(base + "/", wait_until="networkidle")
        assert not external, external
        assert page.locator("#cookie-banner").is_visible()
        assert page.locator('script[data-google-container="GTM-KBV88BVM"]').count() == 1
        assert page.evaluate("Object.values(window.dataLayer[0][2]).every(x => x === 'denied')")
    check("fresh visitor has no provider requests", fresh)

    def essential():
        page.locator("[data-consent-essential]").click()
        page.reload(wait_until="networkidle")
        assert not external, external
        assert not page.locator("#cookie-banner").is_visible()
    check("essential-only persists without analytics", essential)

    def advertising_only():
        page.locator(".footer [data-consent-open]").click()
        page.locator("#advertising-preference").check()
        page.locator('#cookie-preferences button[type="submit"]').click()
        page.reload(wait_until="networkidle")
        assert not external, external
    check("advertising-only does not load Google or Clarity", advertising_only)

    def accept():
        page.locator(".footer [data-consent-open]").click()
        page.locator("#analytics-preference").check()
        page.locator("#advertising-preference").uncheck()
        page.locator('#cookie-preferences button[type="submit"]').click()
        page.wait_for_load_state("networkidle")
        assert sum("googletagmanager.com/gtm.js?id=GTM-KBV88BVM" in url for url in external) == 1, external
        assert sum("clarity.ms/tag/z1tfowyskv" in url for url in external) == 1, external
        assert page.evaluate("window.dataLayer.filter(x => x[0] === 'js').length") == 1
        page.evaluate("READYPACKETS_PRIVACY.applyGoogleConsent(READYPACKETS_PRIVACY.readConsent())")
        assert page.locator("#rp-google-tag-manager").count() == 1
        assert page.evaluate("Array.from(dataLayer).filter(x => x[0] === 'consent' && x[1] === 'update').every(x => x[2].ad_storage === 'denied')")
    check("Analytics choice loads each configured provider once", accept)

    def revoke():
        before = len(external)
        page.locator(".footer [data-consent-open]").click()
        page.locator("#analytics-preference").uncheck()
        with page.expect_navigation(wait_until="networkidle"):
            page.locator('#cookie-preferences button[type="submit"]').click()
        assert len(external) == before, external
        assert page.locator("#rp-google-tag-manager").count() == 0
        assert page.locator("#rp-clarity").count() == 0
        assert not page.evaluate(f"JSON.parse(localStorage.getItem('{KEY}')).analytics")
    check("withdrawal reloads and blocks subsequent provider loads", revoke)

    def stale_grant_withdrawal():
        for deletion_fails in [False, True]:
            page.evaluate("READYPACKETS_PRIVACY.applyGoogleConsent(READYPACKETS_PRIVACY.writeConsent({analytics:true,advertising:false}))")
            page.wait_for_load_state("networkidle")
            assert page.locator("#rp-google-tag-manager").count() == 1
            page.evaluate("fail => {Storage.prototype.setItem = () => {throw new Error('QuotaExceededError')}; if (fail) Storage.prototype.removeItem = () => {throw new Error('Blocked deletion')};}", deletion_fails)
            page.locator(".footer [data-consent-open]").click()
            page.locator("#analytics-preference").uncheck()
            before = len(external)
            with page.expect_navigation(wait_until="networkidle"):
                page.locator('#cookie-preferences button[type="submit"]').click()
            assert len(external) == before
            assert page.locator("#rp-google-tag-manager").count() == 0
            assert page.locator("#rp-clarity").count() == 0
            assert page.evaluate("READYPACKETS_PRIVACY.readConsent() === null")
    check("readable stale grants stay blocked when writes/deletions fail", stale_grant_withdrawal)

    def old_consent():
        page.evaluate(f"localStorage.removeItem('{KEY}'); localStorage.setItem('rp_website_consent_v2', JSON.stringify({{version:2,analytics:true,advertising:true}}))")
        before = len(external)
        page.reload(wait_until="networkidle")
        assert len(external) == before
        assert page.locator("#cookie-banner").is_visible()
        page.locator("[data-consent-essential]").click()
    check("returning v2 visitor must consent again", old_consent)

    def packet_disclosures():
        page.goto(base + "/solutions.html", wait_until="networkidle")
        outer = page.locator(".packet-card__details")
        outer.nth(0).locator(":scope > summary").focus()
        page.keyboard.press("Enter")
        page.wait_for_timeout(100)
        assert outer.nth(0).get_attribute("open") is not None
        offering = outer.nth(0).locator(".packet-offering").first
        offering.locator("summary").focus()
        page.keyboard.press("Enter")
        page.wait_for_timeout(100)
        assert offering.get_attribute("open") is not None
        assert outer.nth(0).get_attribute("open") is not None
        assert offering.locator("p").is_visible()
        outer.nth(3).locator(":scope > summary").click()
        page.wait_for_timeout(100)
        assert page.locator(".packet-card__details[open]").count() == 1
        assert outer.nth(0).get_attribute("open") is None
        assert outer.nth(3).get_attribute("open") is not None
        assert page.get_by_text("Operational Ownership & Handoff Matrix", exact=True).count() == 1
        assert page.get_by_text("Operational Resilience & Exception-Response Playbook", exact=True).count() == 1
    check("keyboard offering details do not close their parent; packet exclusivity remains", packet_disclosures)

    def tutorials():
        before = len(external)
        page.goto(base + "/tutorials.html", wait_until="networkidle")
        assert len(external) == before, external[before:]
        assert page.locator(".tutorial-thumbnail").count() == 8
        assert page.locator("[data-tutorial-packet]").count() == 7
        assert page.locator("iframe, video").count() == 0
        for image in page.locator(".tutorial-thumbnail img").all():
            image.scroll_into_view_if_needed()
            page.wait_for_function("img => img.complete && img.naturalWidth > 0", arg=image.element_handle())
            assert image.get_attribute("src").startswith("/assets/tutorials/")
        assert len(external) == before, external[before:]
        for number in range(1, 8):
            page.goto(base + f"/tutorials.html#packet-{number:02d}", wait_until="networkidle")
            card = page.locator(f'[data-tutorial-packet="{number:02d}"]')
            href = card.locator("[data-watch-link]").get_attribute("href")
            assert href.startswith("https://www.youtube.com/watch?v=")
            assert card.locator("[data-watch-link]").get_attribute("rel") == "noopener noreferrer"
            link = card.locator(".tutorial-packet-link")
            destination = link.get_attribute("href")
            link.focus()
            page.keyboard.press("Enter")
            page.wait_for_url(base + destination)
            assert page.locator(f"#{destination.split('#')[1]} > details").get_attribute("open") is not None
            assert page.locator(".packet-card__details[open]").count() == 1
            reverse = page.locator(".packet-card__details[open]").locator("..").locator(".packet-card__tutorial")
            reverse.click()
            page.wait_for_url(base + f"/tutorials.html#packet-{number:02d}")
        assert len(external) == before, external[before:]
    check("eight local previews and seven keyboard-operated reciprocal packet links; no YouTube request", tutorials)

    def navigation():
        for width in [390, 1440]:
            page.set_viewport_size({"width": width, "height": 900})
            page.goto(base + "/about.html", wait_until="networkidle")
            if width == 390:
                page.locator("[data-menu-toggle]").focus()
                page.keyboard.press("Enter")
                assert page.locator("[data-menu-toggle]").get_attribute("aria-expanded") == "true"
            page.locator('#site-navigation a[href="/tutorials.html"]').focus()
            page.keyboard.press("Enter")
            page.wait_for_url(base + "/tutorials.html")
            assert page.locator('#site-navigation a[aria-current="page"]').inner_text() == "Tutorials"
            assert page.locator('.footer a[href="/tutorials.html"]').is_visible()
    check("desktop/mobile Tutorials navigation, current-page state and footer", navigation)

    def logo_geometry():
        for width in [320, 640, 1280, 1440]:
            page.set_viewport_size({"width": width, "height": 900})
            page.goto(base + "/about.html", wait_until="networkidle")
            for os_mode in ["light", "dark"]:
                page.emulate_media(color_scheme=os_mode)
                page.wait_for_timeout(50)
                for mode in ["system", "light", "dark"]:
                    page.evaluate("mode => READYPACKETS_WEBSITE_THEME.setPreference(mode)", mode)
                    expected = os_mode if mode == "system" else mode
                    assert page.locator(f".brand-showcase .brand-mark--{expected}").is_visible()
                    other = "dark" if expected == "light" else "light"
                    assert not page.locator(f".brand-showcase .brand-mark--{other}").is_visible()
                    assert page.locator(".hero .brand-mark--dark").is_visible()
                    geometry = page.locator(".brand-header-lockup img:visible").evaluate_all("images => images.map(img => ({src:img.src,w:img.getBoundingClientRect().width,h:img.getBoundingClientRect().height,nw:img.naturalWidth,nh:img.naturalHeight}))")
                    for image in geometry:
                        assert image["w"] > 0 and image["h"] > 0 and image["nw"] > 0, image
                        assert abs((image["w"] / image["h"]) / (image["nw"] / image["nh"]) - 1) < .02, image
                    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")
        page.emulate_media(color_scheme="light")
    check("About/header/footer/hero native logo proportions in Light/Dark/System at 320–1440px (200%/400% equivalent reflow)", logo_geometry)

    def screenshots():
        for path, name in [("/about.html", "about"), ("/tutorials.html", "tutorials")]:
            for width, mode in [(1440, "light"), (1440, "dark"), (390, "light"), (390, "dark")]:
                page.set_viewport_size({"width": width, "height": 1000})
                page.goto(base + path, wait_until="networkidle")
                page.evaluate("mode => READYPACKETS_WEBSITE_THEME.setPreference(mode)", mode)
                page.wait_for_timeout(200)
                for image in page.locator("img[loading=lazy]").all():
                    image.scroll_into_view_if_needed()
                    page.wait_for_function("img => img.complete && img.naturalWidth > 0", arg=image.element_handle())
                page.evaluate("window.scrollTo(0, 0)")
                page.screenshot(path=str(SCREENSHOTS / f"{name}-{width}-{mode}.png"), full_page=True)
    check("desktop/mobile About and Tutorials screenshots in both themes", screenshots)

    for width in WIDTHS:
        def reflow(width=width):
            page.set_viewport_size({"width": width, "height": 900})
            for path in PAGES:
                page.goto(base + path, wait_until="domcontentloaded")
                page.wait_for_timeout(60)
                if page.locator(".packet-card__details").count():
                    page.locator(".packet-card__details").nth(3).evaluate("node => node.open = true")
                    page.wait_for_timeout(60)
                    page.locator(".packet-card__details").nth(3).locator(".packet-offering").nth(12).evaluate("node => node.open = true")
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), (width, path)
                assert page.locator('script[data-google-container="GTM-KBV88BVM"]').count() == 1
                assert page.locator("#analytics-preference").count() == 1
                assert page.locator("#rp-google-tag-manager").count() == 0
            print(f"  All {len(PAGES)} routes checked at {width}px", flush=True)
        check(f"{len(PAGES)}-route responsive reflow at {width}px", reflow)

    def themes():
        page.goto(base + "/solutions.html", wait_until="networkidle")
        for mode in ["light", "dark"]:
            page.evaluate("mode => document.documentElement.dataset.theme = mode", mode)
            page.locator(".packet-card__details").nth(3).evaluate("node => node.open = true")
            page.wait_for_timeout(80)
            assert page.locator(".packet-card__details").nth(3).locator(".packet-tier").first.is_visible()
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")
        assert not errors, errors
    check("light/dark presentation and no JavaScript/CSP errors", themes)

    def not_found():
        response = page.goto(base + "/deep/missing/page", wait_until="networkidle")
        assert response.status == 404
        assert page.locator("h1").inner_text() == "That page is not available."
        assert page.locator('script[data-google-container="GTM-KBV88BVM"]').count() == 1
        page.locator(".button-row [data-consent-open]").click()
        page.locator("#analytics-preference").check()
        before = len(external)
        with page.expect_request("https://www.clarity.ms/tag/*", timeout=10000):
            with page.expect_request("https://www.googletagmanager.com/gtm.js*", timeout=10000):
                page.locator('#cookie-preferences button[type="submit"]').click()
        page.wait_for_load_state("networkidle")
        assert len(external) == before + 2, external
    check("nested custom 404 has working root assets, preferences and Google coverage", not_found)

    def consented_all_pages():
        for path in PAGES:
            before = len(external)
            page.goto(base + path, wait_until="networkidle")
            assert page.locator("#rp-google-tag-manager").count() == 1, path
            assert page.evaluate("dataLayer.filter(x => x[0] === 'js').length") == 1, path
            assert len(external) == before + 2, (path, external[before:])
        assert not errors, errors
    check("returning Analytics visitor loads Google once on every page including 404", consented_all_pages)

    def no_javascript():
        static = browser.new_context(java_script_enabled=False, viewport={"width": 390, "height": 900})
        static.route("**/*", lambda route: route.continue_() if route.request.url.startswith(base) else route.abort())
        view = static.new_page()
        view.goto(base + "/tutorials.html", wait_until="networkidle")
        assert view.locator(".tutorial-thumbnail").count() == 8
        assert view.locator(".tutorial-packet-link").count() == 7
        assert view.locator("h1").is_visible()
        view.goto(base + "/solutions.html", wait_until="networkidle")
        view.locator(".packet-card__details > summary").first.click()
        assert view.locator(".packet-card__details[open]").count() == 1
        assert view.locator(".packet-card__tutorial").count() == 7
        static.close()
    check("all tutorial content and native packet disclosures work without JavaScript", no_javascript)

    browser.close()
    server.shutdown()
    output = ROOT / "docs" / "BROWSER_EMBEDDED_VALIDATION_2026-12-27.json"
    output.write_text(json.dumps({"tests": results, "passed": len(results), "pages": len(PAGES), "widths": WIDTHS, "external_requests": "All intercepted/mocked; no provider telemetry. No YouTube/thumbnail provider request before explicit navigation.", "javascript_csp_errors": errors, "screenshots": str(SCREENSHOTS.relative_to(ROOT))}, indent=2) + "\n")
    print(f"Passed {len(results)} browser scenarios; evidence: {output}", flush=True)
