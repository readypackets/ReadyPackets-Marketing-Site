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
PAGES = ["/", "/process.html", "/solutions.html", "/faq.html", "/about.html", "/contact.html", "/privacy.html", "/accessibility.html", "/terms/", "/refunds/", "/missing/deep/page"]
KEY = "rp_website_consent_v3"
results = []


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

    for width in [320, 390, 768, 1024, 1440]:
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
            print(f"  All 11 pages checked at {width}px", flush=True)
        check(f"11-page responsive reflow at {width}px", reflow)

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

    browser.close()
    server.shutdown()
    output = ROOT / "docs" / "BROWSER_VALIDATION_2026-12-19.json"
    output.write_text(json.dumps({"tests": results, "passed": len(results), "pages": len(PAGES), "widths": [320, 390, 768, 1024, 1440], "external_requests": "All intercepted/mocked; no provider telemetry", "javascript_csp_errors": errors}, indent=2) + "\n")
    print(f"Passed {len(results)} browser scenarios; evidence: {output}", flush=True)
