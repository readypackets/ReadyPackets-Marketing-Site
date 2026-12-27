#!/usr/bin/env python3
"""Development-only WCAG checks. Playwright/Chromium/axe are not site dependencies."""
import argparse
import json
import re
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--axe-script", type=Path, required=True, help="Path to a trusted local axe.min.js")
parser.add_argument("--browser", default="/usr/bin/chromium")
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
dist = root / "dist"
csp = re.search(r'Header always set Content-Security-Policy "([^"]+)"', (dist / ".htaccess").read_text())[1]
axe_script = args.axe_script.read_text()


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *unused):
        pass

    def end_headers(self):
        self.send_header("Content-Security-Policy", csp)
        self.send_header("X-Content-Type-Options", "nosniff")
        super().end_headers()


server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=str(dist)))
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}"
results = []
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=args.browser, headless=True, args=["--no-sandbox"])
    context = browser.new_context()
    context.route("**/*", lambda route: route.continue_() if route.request.url.startswith(base) else route.abort())
    page = context.new_page()
    for route in ["/about.html", "/tutorials.html"]:
        for width in [390, 1440]:
            for theme in ["light", "dark"]:
                page.set_viewport_size({"width": width, "height": 1000})
                page.goto(base + route, wait_until="networkidle")
                page.evaluate("theme => READYPACKETS_WEBSITE_THEME.setPreference(theme)", theme)
                page.wait_for_timeout(250)  # Existing theme/button transitions last 150ms.
                for image in page.locator("img[loading=lazy]").all():
                    image.scroll_into_view_if_needed()
                    page.wait_for_function("image => image.complete && image.naturalWidth > 0", arg=image.element_handle())
                page.evaluate("window.scrollTo(0, 0)")
                # DevTools evaluation supplies the local scanner without weakening the site CSP.
                page.evaluate(axe_script)
                scan = page.evaluate("""async () => {
                    const result = await axe.run(document, {runOnly:{type:'tag', values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}});
                    return {version:axe.version, violations:result.violations, incomplete:result.incomplete, passes:result.passes.length};
                }""")
                item = {"route": route, "width": width, "theme": theme, **scan}
                results.append(item)
                print(f"Accessibility {route} {width}px {theme}: {len(scan['violations'])} violations; {len(scan['incomplete'])} manual checks", flush=True)
    browser.close()
server.shutdown()
output = root / "docs/ACCESSIBILITY_VALIDATION_2026-12-27.json"
output.write_text(json.dumps({"scope": "About/Tutorials desktop/mobile light/dark; actual CSP; no external provider requests", "certification": False, "results": results}, indent=2) + "\n")
assert all(not item["violations"] for item in results), f"Accessibility violations; inspect {output}"
print(f"All {len(results)} accessibility scans passed; evidence: {output}", flush=True)
