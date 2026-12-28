#!/usr/bin/env python3
"""Development-only homepage overview integration regression. Build first.

Serves actual dist with unconditional Apache security headers; all external
requests are intercepted, mocked or aborted. No real YouTube playback, captions,
provider accessibility, search ranking, or WCAG certification is claimed.
Playwright/Chromium and the trusted local axe scanner are not site dependencies.
Four viewport/theme axe checks each cover initial HTML and active-frame parent
(eight scans total); third-party iframe content is deliberately excluded.
"""
import argparse
import hashlib
import html
import importlib.util
import json
import re
import threading
import time
from datetime import datetime, timezone
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
OUTPUT = ROOT / "docs/HOMEPAGE_OVERVIEW_BROWSER_VALIDATION_2026-12-28.json"
SCREENSHOTS = ROOT / "docs/screenshots/2026-12-28-homepage"
AXE = Path("/home/ubuntu/readypackets-workflow-demo/node_modules/.pnpm/axe-core@4.14.1/node_modules/axe-core/axe.min.js")
WIDTHS = [320, 390, 640, 768, 1024, 1101, 1280, 1440]
THEMES = ["light", "dark"]
KEY = "rp_website_consent_v3"
VIDEO_ID = "8yhyoRTAix8"
WATCH = f"https://www.youtube.com/watch?v={VIDEO_ID}"
EMBED = f"https://www.youtube-nocookie.com/embed/{VIDEO_ID}?autoplay=1&playsinline=1&rel=0&cc_load_policy=1"
# Read-only baseline captured immediately before the homepage-only change.
BASELINE = {
    "dist/tutorials.html": "1e01732cbee30606cb6e9b91d785bab6ba89233cbe2feb74e2599eee7c2eeee4",
    "src/assets/js/site.js": "d7d1b76f114da71d2500aa18e084febd21b72947e5f0f7fb4b5612181dd4a635",
    "src/assets/css/site.css": "ad82b5d5bcc21fdcdcf370079a60b8c5af89eaa742ec500dc971d09d58a9d3ad",
    "src/.htaccess": "8b327a816fe364b88f4feda10c8c6f997fd839c23f191f3151a304e6c1f5831b",
    "scripts/test-tutorial-embeds.py": "af29c949bcea5cf8dde2a58e4fa2effe30739a863bd1d3779084e095476aa036",
}


def tutorial_helpers():
    # Import only definitions. The existing suite has an explicit __main__ guard.
    spec = importlib.util.spec_from_file_location("tutorial_embed_helpers", ROOT / "scripts/test-tutorial-embeds.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", default="/usr/bin/chromium")
    parser.add_argument("--axe-script", type=Path, default=AXE)
    parser.add_argument("--wait-for-build", type=int, default=0, help="Wait up to this many seconds for the parent's homepage build (maximum 120).")
    args = parser.parse_args()
    started = time.monotonic()
    deadline = started + min(max(args.wait_for_build, 0), 120)
    while True:
        ready = (DIST / "index.html").is_file() and 'id="home-overview-title"' in (DIST / "index.html").read_text()
        if ready:
            break
        if time.monotonic() >= deadline:
            raise RuntimeError("Homepage overview build not present. Parent must build before running this suite.")
        time.sleep(1)
    helpers = tutorial_helpers()
    headers = helpers.apache_headers()
    csp = helpers.directives(headers["Content-Security-Policy"])
    axe_script = args.axe_script.read_text()
    checks, requests, errors, geometry, scans, screenshots, mappings = [], [], [], [], [], [], []
    contexts = []
    metadata, hashes = {}, {}
    suite_error = None

    class Handler(SimpleHTTPRequestHandler):
        def log_message(self, *unused):
            pass

        def end_headers(self):
            for name, value in headers.items():
                self.send_header(name, value)
            super().end_headers()

    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=str(DIST)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"

    def check(name, fn):
        if time.monotonic() - started > 240:
            raise RuntimeError("Bounded suite exceeded four-minute time budget.")
        try:
            fn()
            checks.append({"name": name, "passed": True})
            print(f"Homepage PASS: {name}", flush=True)
        except Exception as error:
            checks.append({"name": name, "passed": False, "error": f"{type(error).__name__}: {error}"})
            print(f"Homepage FAIL: {name}: {error}", flush=True)

    def external(label, kind=None):
        return [item for item in requests if item["scenario"] == label and (kind is None or item["kind"] == kind)]

    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=args.browser, headless=True, args=["--no-sandbox"])

            def session(label, route="/", analytics=None, javascript=True, blocked=False):
                context = browser.new_context(java_script_enabled=javascript, viewport={"width": 1440, "height": 1000}, service_workers="block")
                context.set_default_timeout(6000)
                context.set_default_navigation_timeout(15000)
                contexts.append(context)
                if analytics is not None:
                    consent = json.dumps({"version": 3, "analytics": analytics, "advertising": False, "updatedAt": datetime.now(timezone.utc).isoformat()})
                    context.add_init_script(f"if (window === window.top && location.origin === {json.dumps(base)}) localStorage.setItem({json.dumps(KEY)}, {json.dumps(consent)});")
                context.add_init_script("""window.__homeCspViolations=[];
                    document.addEventListener('securitypolicyviolation', e => window.__homeCspViolations.push({directive:e.effectiveDirective,blockedURI:e.blockedURI}));""")

                def intercept(route):
                    request = route.request
                    parsed = urlsplit(request.url)
                    if f"{parsed.scheme}://{parsed.netloc}" == base:
                        route.continue_()
                        return
                    item = {"scenario": label, "url": request.url, "resource_type": request.resource_type,
                            "method": request.method, "headers": request.headers}
                    requests.append(item)
                    if parsed.hostname == "www.youtube-nocookie.com" and parsed.path.startswith("/embed/"):
                        item.update(kind="embed", mock="aborted unavailable provider" if blocked else "inert labeled HTML; NOT real playback")
                        if blocked:
                            route.abort("failed")
                        else:
                            video_id = html.escape(parsed.path.removeprefix("/embed/"))
                            route.fulfill(status=200, content_type="text/html; charset=utf-8", headers={"Content-Security-Policy": "default-src 'none'; frame-ancestors *"},
                                          body=f'<!doctype html><html lang="en"><head><title>Mock video {video_id}</title></head><body><main id="mock-tutorial" data-video-id="{video_id}"><h1>Mock integration fixture</h1><p>No playback, scripts or telemetry.</p></main></body></html>')
                    elif parsed.hostname == "www.youtube.com" and parsed.path == "/watch":
                        item.update(kind="watch", mock="native direct-link destination fixture")
                        route.fulfill(status=200, content_type="text/html", body="<!doctype html><html lang=en><title>Mock watch destination</title><p>Native link navigation, not real playback.</p></html>")
                    elif ((parsed.hostname == "www.googletagmanager.com" and parsed.path == "/gtm.js") or (parsed.hostname == "www.clarity.ms" and parsed.path.startswith("/tag/"))):
                        item.update(kind="analytics", mock="inert consented provider JavaScript; no live telemetry")
                        route.fulfill(status=200, content_type="application/javascript", body="/* Inert development fixture. */")
                    else:
                        item.update(kind="unexpected-external", mock="aborted; no network access")
                        route.abort("blockedbyclient")

                context.route("**/*", intercept)
                page = context.new_page()
                page.on("pageerror", lambda error: errors.append({"scenario": label, "kind": "javascript", "message": str(error)}))
                page.on("console", lambda message: errors.append({"scenario": label, "kind": "csp", "message": message.text}) if message.type == "error" and re.search(r"Content Security Policy|violates.*directive", message.text, re.I) else None)
                response = page.goto(base + route, wait_until="networkidle")
                assert response.status == 200
                for name in ["Content-Security-Policy", "Permissions-Policy", "Referrer-Policy"]:
                    assert response.headers.get(name.lower()) == headers[name], name
                return context, page

            def node(page):
                wrapper = page.locator("#company-overview [data-tutorial-video]")
                assert wrapper.count() == 1
                return wrapper

            def inactive(wrapper):
                assert wrapper.locator("[data-video-play]").is_visible()
                assert wrapper.locator("[data-video-play]").get_attribute("aria-expanded") == "false"
                for selector in ["[data-video-player]", "[data-video-close]"]:
                    assert wrapper.locator(selector).get_attribute("hidden") is not None
                    assert not wrapper.locator(selector).is_visible()
                assert wrapper.locator("iframe").count() == 0

            def fallback(wrapper, active=True):
                link = wrapper.locator("a[data-watch-link]")
                assert link.is_visible() and link.get_attribute("href") == WATCH
                assert link.get_attribute("target") == "_blank" and link.get_attribute("rel") == "noopener noreferrer"
                assert "Watch on YouTube" in link.inner_text()
                status = wrapper.locator("[data-video-status]")
                assert status.get_attribute("role") == "status" and status.get_attribute("aria-live") == "polite"
                if active:
                    assert status.is_visible()
                    assert re.search(r"if playback|could not load|unavailable", status.inner_text(), re.I), status.inner_text()
                    assert not re.search(r"now playing|playback started|successfully playing", status.inner_text(), re.I)

            def activate(page, label, keyboard="Enter", loaded=True):
                wrapper = node(page)
                before = len(external(label, "embed"))
                wrapper.locator("[data-video-play]").focus()
                page.keyboard.press(keyboard)
                frame = wrapper.locator("iframe")
                frame.wait_for(state="attached")
                assert page.locator("iframe").count() == 1
                assert frame.get_attribute("src") == EMBED
                assert frame.get_attribute("title") == "Company Overview — YouTube video player"
                assert frame.get_attribute("referrerpolicy") == "strict-origin-when-cross-origin"
                assert frame.get_attribute("allowfullscreen") is not None
                assert set((frame.get_attribute("sandbox") or "").split()) == {"allow-scripts", "allow-same-origin", "allow-presentation"}
                assert {part.strip() for part in frame.get_attribute("allow").split(";")} == {"autoplay", "encrypted-media", "fullscreen", "picture-in-picture"}
                assert wrapper.locator("[data-video-play]").get_attribute("aria-expanded") == "true"
                assert not wrapper.locator("[data-video-play]").is_visible()
                assert wrapper.locator("[data-video-player]").is_visible()
                assert wrapper.locator("[data-video-close]").is_visible()
                assert wrapper.locator("[data-video-close]").evaluate("el => el === document.activeElement")
                if loaded:
                    fixture = page.frame_locator("#tutorial-player-company-overview iframe").locator("#mock-tutorial")
                    fixture.wait_for(state="visible")
                    assert fixture.get_attribute("data-video-id") == VIDEO_ID
                page.wait_for_load_state("networkidle")
                assert len(external(label, "embed")) == before + 1
                request = external(label, "embed")[-1]
                assert request["url"] == EMBED and request["method"] == "GET" and request["resource_type"] == "document"
                assert request["headers"].get("referer") == base + "/"
                assert parse_qs(urlsplit(request["url"]).query) == helpers.EMBED_QUERY
                fallback(wrapper)
                return wrapper

            def close(page, wrapper):
                wrapper.locator("[data-video-close]").focus()
                page.keyboard.press("Enter")
                wrapper.locator("iframe").wait_for(state="detached")
                inactive(wrapper)
                assert wrapper.locator("[data-video-play]").evaluate("el => el === document.activeElement"), "Close must restore play focus"
                fallback(wrapper, active=False)

            def security():
                assert set(csp["frame-src"]) == helpers.AD_FRAME_ORIGINS | {helpers.PLAYER_ORIGIN}
                for directive, values in csp.items():
                    assert not ({"'unsafe-inline'", "'unsafe-eval'", "'unsafe-hashes'", "*", "https:", "http:"} & set(values)), (directive, values)
                    if directive != "frame-src":
                        assert not any(re.search(r"youtube|ytimg", value, re.I) for value in values)
                assert csp["style-src"] == ["'self'"] and csp["object-src"] == ["'none'"]
                assert csp["frame-ancestors"] == ["'none'"] and csp["base-uri"] == ["'none'"]
                assert re.search(r'autoplay=\("https://www.youtube-nocookie.com"\)', headers["Permissions-Policy"])
                for feature in ["camera", "geolocation", "microphone", "payment", "usb"]:
                    assert re.search(rf"(?:^|,)\s*{feature}=\(\)", headers["Permissions-Policy"])
                for relative, expected in BASELINE.items():
                    hashes[relative] = hashlib.sha256((ROOT / relative).read_bytes()).hexdigest()
                    assert hashes[relative] == expected, f"Unexpected homepage-only baseline change: {relative}"
            check("actual strict CSP/Permissions-Policy and unchanged Tutorials/browser assets/header baselines", security)

            def initial():
                context, page = session("initial")
                section = page.locator("section#company-overview")
                assert section.count() == 1 and section.get_attribute("aria-labelledby") == "home-overview-title"
                assert section.evaluate("el => el.previousElementSibling.matches('section.hero')"), "Overview must be immediately after hero"
                assert section.locator(".wrap.tutorial-overview").count() == 1
                assert section.locator("h2#home-overview-title").inner_text() == "Company Overview"
                wrapper = node(page)
                assert page.locator("[data-tutorial-video]").count() == 1
                assert wrapper.get_attribute("data-video-id") == VIDEO_ID and wrapper.get_attribute("data-video-title") == "Company Overview"
                assert wrapper.locator("[data-video-player]").get_attribute("id") == "tutorial-player-company-overview"
                play = wrapper.locator("button[data-video-play]")
                assert play.get_attribute("type") == "button" and play.get_attribute("aria-controls") == "tutorial-player-company-overview"
                assert "Company Overview" in play.inner_text() and "Play here" in play.inner_text()
                assert re.search(r"\b3:23\b", section.inner_text())
                text = section.inner_text()
                assert re.search(r"privacy.enhanced", text, re.I)
                assert re.search(r"after|choose|activate|activation|click|play here", text, re.I)
                assert "Analytics" in text and re.search(r"does not|doesn.t|independent|separate|without", text, re.I)
                for href in ["/tutorials.html", "/privacy.html#embedded-videos"]:
                    assert section.locator(f'a[href="{href}"]').count() == 1
                anchor = page.locator('.hero a[href="#company-overview"]')
                assert anchor.count() == 1 and anchor.inner_text().strip() == "Watch Company Overview"
                inactive(wrapper)
                fallback(wrapper, active=False)
                assert page.locator("iframe, video").count() == 0 and not external("initial")
                assert page.evaluate("localStorage.getItem('rp_website_consent_v3')") is None
                anchor.focus()
                page.keyboard.press("Enter")
                assert urlsplit(page.url).fragment == "company-overview"
                wrapper.scroll_into_view_if_needed()
                image = wrapper.locator("img")
                assert image.count() == 1 and image.get_attribute("src") == f"/assets/tutorials/{VIDEO_ID}.jpg"
                page.wait_for_function("el => el.complete && el.naturalWidth > 0", arg=image.element_handle())
                assert not external("initial") and page.locator("iframe").count() == 0, "Anchor/scroll must not contact provider"
                context.close()
            check("static overview semantics, hero anchor, local thumbnail, duration, privacy copy and zero pre-intent external requests", initial)

            def metadata_check():
                context, page = session("metadata", javascript=False)
                canonical = page.locator('link[rel="canonical"]').get_attribute("href")
                assert canonical == "https://www.readypackets.com/"
                assert page.locator("html").get_attribute("lang") == "en-US"
                title = page.title()
                description = page.locator('meta[name="description"]').get_attribute("content")
                assert title and description and page.locator("h1").count() == 1
                values = {}
                for selector in ["og:type", "og:site_name", "og:title", "og:description", "og:url", "og:image", "og:image:alt"]:
                    tag = page.locator(f'meta[property="{selector}"]')
                    assert tag.count() == 1 and tag.get_attribute("content")
                    values[selector] = tag.get_attribute("content")
                for selector in ["twitter:card", "twitter:title", "twitter:description", "twitter:image", "twitter:image:alt"]:
                    tag = page.locator(f'meta[name="{selector}"]')
                    assert tag.count() == 1 and tag.get_attribute("content")
                    values[selector] = tag.get_attribute("content")
                assert values["og:url"] == canonical and values["og:title"] == values["twitter:title"] == title
                assert values["og:description"] == values["twitter:description"] == description
                schemas = [json.loads(text) for text in page.locator('script[type="application/ld+json"]').all_text_contents()]
                assert {item["@type"] for item in schemas} >= {"Organization", "WebSite", "WebPage"}
                assert all(item["@context"] == "https://schema.org" for item in schemas)
                assert not any(item["@type"] == "VideoObject" for item in schemas), "No invented VideoObject metadata"
                webpage = next(item for item in schemas if item["@type"] == "WebPage")
                assert webpage["@id"] == canonical + "#webpage" and webpage["url"] == canonical
                assert webpage["name"] == title and webpage["description"] == description
                part = webpage["hasPart"]
                assert part["@type"] == "WebPageElement" and part["@id"] == canonical + "#company-overview"
                assert part["name"] == "Company Overview" and part["description"]
                assert part["about"]["@type"] == "CreativeWork" and part["about"]["url"] == WATCH
                assert part["about"]["name"] == "Company Overview"
                assert not re.search(r'"(?:uploadDate|datePublished|dateModified)"', json.dumps(schemas)), "No invented video publication dates"
                assert page.locator("#home-overview-title").inner_text() == "Company Overview"
                assert re.search(r"privacy.enhanced", page.locator("#company-overview").inner_text(), re.I)
                assert not external("metadata")
                metadata.update(canonical=canonical, title=title, description=description, social=values, json_ld=schemas, static_overview=True)
                context.close()
            check("initial no-JS HTML preserves canonical, OG/Twitter, valid JSON-LD and crawlable answer/privacy content", metadata_check)

            def keyboard():
                context, page = session("keyboard")
                before = page.evaluate("localStorage.getItem('rp_website_consent_v3')")
                for key in ["Enter", "Space"]:
                    wrapper = activate(page, "keyboard", keyboard=key)
                    assert page.evaluate("localStorage.getItem('rp_website_consent_v3')") == before
                    assert not external("keyboard", "analytics")
                    close(page, wrapper)
                    assert page.locator("iframe").count() == 0
                    assert page.evaluate("localStorage.getItem('rp_website_consent_v3')") == before
                assert len(external("keyboard", "embed")) == 2
                context.close()
            check("Enter and Space create exactly one correct iframe; close unloads/refocuses; fresh consent is unchanged", keyboard)

            def consent():
                for granted in [False, True]:
                    label = f"analytics-{granted}"
                    context, page = session(label, analytics=granted)
                    before = page.evaluate("localStorage.getItem('rp_website_consent_v3')")
                    assert not external(label, "embed") and page.locator("iframe").count() == 0
                    assert len(external(label, "analytics")) == (2 if granted else 0)
                    wrapper = activate(page, label)
                    assert page.evaluate("localStorage.getItem('rp_website_consent_v3')") == before
                    close(page, wrapper)
                    assert page.evaluate("localStorage.getItem('rp_website_consent_v3')") == before
                    page.reload(wait_until="networkidle")
                    assert page.locator("iframe").count() == 0 and len(external(label, "embed")) == 1
                    assert page.evaluate("localStorage.getItem('rp_website_consent_v3')") == before
                    context.close()
            check("saved Analytics granted/rejected never autoloads player; intent/close/reload preserve consent exactly", consent)

            def unavailable():
                context, page = session("blocked-provider", blocked=True)
                before = page.evaluate("localStorage.getItem('rp_website_consent_v3')")
                wrapper = activate(page, "blocked-provider", loaded=False)
                fallback(wrapper)
                close(page, wrapper)
                assert page.evaluate("localStorage.getItem('rp_website_consent_v3')") == before
                context.close()
            check("blocked provider retains conditional live status, native fallback and working close", unavailable)

            def no_javascript():
                context, page = session("no-javascript", javascript=False)
                wrapper = node(page)
                for selector in ["[data-video-play]", "[data-video-close]", "[data-video-player]"]:
                    assert wrapper.locator(selector).get_attribute("hidden") is not None
                    assert not wrapper.locator(selector).is_visible()
                assert page.locator("iframe").count() == 0 and not external("no-javascript")
                fallback(wrapper, active=False)
                with page.expect_popup() as opened:
                    wrapper.locator("a[data-watch-link]").click()
                popup = opened.value
                popup.wait_for_load_state("networkidle")
                assert popup.url == WATCH
                popup.close()
                assert len(external("no-javascript", "watch")) == 1 and not external("no-javascript", "embed")
                context.close()
            check("native watch link navigates without JavaScript; unusable controls stay hidden and no embed loads", no_javascript)

            def responsive():
                context, page = session("responsive", analytics=False)
                for width in WIDTHS:
                    for theme in THEMES:
                        page.set_viewport_size({"width": width, "height": 1000})
                        page.emulate_media(color_scheme=theme)
                        page.goto(base + "/", wait_until="networkidle")
                        page.evaluate("theme => READYPACKETS_WEBSITE_THEME.setPreference(theme)", theme)
                        assert page.locator("iframe").count() == 0
                        wrapper = activate(page, "responsive")
                        host = wrapper.locator("[data-video-player]")
                        frame = wrapper.locator("iframe")
                        host_box, frame_box = host.bounding_box(), frame.bounding_box()
                        assert host_box and frame_box
                        style = frame.evaluate("el => ({aspectRatio:getComputedStyle(el).aspectRatio,minHeight:getComputedStyle(el).minHeight})")
                        ratio = [float(value.strip()) for value in style["aspectRatio"].split("/")]
                        assert len(ratio) == 2 and abs(ratio[0] / ratio[1] - 16 / 9) < .001
                        assert float(style["minHeight"].removesuffix("px")) >= 200
                        geometry.append({"width": width, "theme": theme, "host": host_box, "iframe": frame_box, "computed": style})
                        assert host_box["height"] >= 199 and frame_box["height"] >= 199
                        assert abs(frame_box["height"] - max(200, frame_box["width"] * 9 / 16)) <= 3
                        assert abs(frame_box["width"] - host_box["width"]) <= 3 and abs(frame_box["height"] - host_box["height"]) <= 3
                        assert frame_box["x"] >= -1 and frame_box["x"] + frame_box["width"] <= width + 1
                        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), (width, theme)
                        close(page, wrapper)
                        print(f"  Responsive active homepage: {width}px {theme}", flush=True)
                context.close()
            check("16 active geometries: eight widths in Light/Dark, 16:9/minimum 200px, contained and no horizontal overflow", responsive)

            def accessibility(width, theme):
                label = f"axe-{width}-{theme}"
                context, page = session(label, analytics=False)
                page.set_viewport_size({"width": width, "height": 1000})
                page.emulate_media(color_scheme=theme)
                page.goto(base + "/", wait_until="networkidle")
                page.evaluate("theme => READYPACKETS_WEBSITE_THEME.setPreference(theme)", theme)
                for image in page.locator("img[loading=lazy]").all():
                    image.scroll_into_view_if_needed()
                    page.wait_for_function("el => el.complete && el.naturalWidth > 0", arg=image.element_handle())
                page.wait_for_timeout(200)  # Existing 150ms theme transitions only.
                page.evaluate("window.scrollTo(0,0)")
                assert not external(label), "Axe/screenshot preparation must not trigger provider loads"
                SCREENSHOTS.mkdir(parents=True, exist_ok=True)
                path = SCREENSHOTS / f"homepage-{width}-{theme}.png"
                page.screenshot(path=str(path), full_page=True, animations="disabled")
                screenshots.append({"width": width, "theme": theme, "state": "initial full homepage", "path": str(path)})
                # DevTools evaluation, NOT injected <script>, unsafe-eval or bypass_csp.
                page.evaluate(axe_script)
                pair = {"width": width, "theme": theme, "states": []}
                scans.append(pair)
                for state in ["initial", "active-frame-parent"]:
                    if state != "initial":
                        activate(page, label)
                    scan = page.evaluate("""async () => {
                        const result = await axe.run(document, {
                            iframes:false,
                            runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}
                        });
                        return {version:axe.version,violations:result.violations,incomplete:result.incomplete,passes:result.passes.length};
                    }""")
                    pair["states"].append({"state": state, **scan})
                    print(f"  Axe {width}px {theme} {state}: {len(scan['violations'])} violations; {len(scan['incomplete'])} manual checks", flush=True)
                assert all(not state["violations"] for state in pair["states"]), f"Axe violations at {width}px {theme}; inspect JSON"
                close(page, node(page))
                context.close()

            for width in [390, 1440]:
                for theme in THEMES:
                    check(f"homepage axe/screenshot {width}px {theme}: initial and active parent", lambda w=width, t=theme: accessibility(w, t))

            def tutorials():
                context, page = session("tutorials-regression", route="/tutorials.html", analytics=False)
                assert page.locator("[data-tutorial-video]").count() == 8 and page.locator("iframe").count() == 0
                assert not external("tutorials-regression")
                previous = None
                for index, (anchor, video_id, title) in enumerate(helpers.INVENTORY):
                    wrapper = page.locator(f"#{anchor} [data-tutorial-video]")
                    assert wrapper.count() == 1 and wrapper.get_attribute("data-video-id") == video_id
                    assert title in wrapper.get_attribute("data-video-title")
                    assert wrapper.locator("[data-video-player]").get_attribute("id") == f"tutorial-player-{anchor}"
                    assert wrapper.locator("[data-watch-link]").get_attribute("href") == helpers.watch_url(video_id)
                    inactive(wrapper)
                    wrapper.locator("[data-video-play]").focus()
                    page.keyboard.press("Space" if index == 7 else "Enter")
                    frame = wrapper.locator("iframe")
                    frame.wait_for(state="attached")
                    assert frame.get_attribute("src") == helpers.embed_url(video_id)
                    page.frame_locator(f"#tutorial-player-{anchor} iframe").locator("#mock-tutorial").wait_for(state="visible")
                    assert page.locator("iframe").count() == 1
                    if previous is not None:
                        inactive(previous)
                    mappings.append({"anchor": anchor, "video_id": video_id, "title": wrapper.get_attribute("data-video-title"), "watch_url": helpers.watch_url(video_id), "player_id": f"tutorial-player-{anchor}"})
                    previous = wrapper
                previous.locator("[data-video-close]").focus()
                page.keyboard.press("Enter")
                inactive(previous)
                assert previous.locator("[data-video-play]").evaluate("el => el === document.activeElement")
                assert len(external("tutorials-regression", "embed")) == 8
                context.close()
            check("unchanged Tutorials: all eight inventory mappings/keyboard players, one active player and final close/refocus (no 128-case repeat)", tutorials)

            def safety():
                assert len(geometry) == 16 and len(screenshots) == 4 and len(scans) == 4
                assert sum(len(item["states"]) for item in scans) == 8
                assert len(mappings) == 8
                assert not [item for item in requests if item["kind"] == "unexpected-external"]
                assert not errors, errors
                assert all(item.get("mock") for item in requests)
            check("complete bounded evidence; no live provider request, unexpected external, JavaScript error or CSP violation", safety)
            for context in contexts:
                context.close()
            browser.close()
    except Exception as error:
        suite_error = f"{type(error).__name__}: {error}"
    finally:
        server.shutdown()
        server.server_close()
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        failed = [item for item in checks if not item["passed"]]
        OUTPUT.write_text(json.dumps({
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "elapsed_seconds": round(time.monotonic() - started, 2),
            "scope": "Actual dist homepage and unchanged Tutorials, actual unconditional Apache CSP/Permissions-Policy; all external responses mocked/aborted; no site code/header/dependency changes.",
            "passed": len(checks) - len(failed), "failed": len(failed), "tests": checks, "suite_error": suite_error,
            "real_playback_verified": False, "wcag_certification": False,
            "limitations": "Mock iframe fixture proves integration only, not real video playback/availability, captions or third-party accessibility. Four axe checks have eight initial/active-parent scans; iframes:false excludes provider documents. Automated checks do not certify ADA/WCAG conformance or SEO/AEO/GEO rankings. Conditional Apache staging/HSTS headers and redirects are not fabricated locally.",
            "widths": WIDTHS, "themes": THEMES, "headers": headers,
            "baseline_sha256": hashes, "static_metadata": metadata,
            "tutorials_mappings": mappings, "activated_geometry": geometry,
            "screenshots": screenshots, "axe_checks": scans,
            "axe_scan_count": sum(len(item["states"]) for item in scans),
            "axe_violation_count": sum(len(state["violations"]) for item in scans for state in item["states"]),
            "axe_incomplete_count": sum(len(state["incomplete"]) for item in scans for state in item["states"]),
            "external_requests": requests, "javascript_csp_errors": errors,
            "telemetry": "All external requests intercepted and mocked or aborted; no live provider telemetry.",
            "defects": failed,
        }, indent=2) + "\n")
        print(f"Homepage evidence: {OUTPUT}", flush=True)
        print(f"Homepage result: {len(checks) - len(failed)} passed; {len(failed)} failed; {len(geometry)} geometries; {len(screenshots)} screenshots; {len(scans)} axe configuration checks", flush=True)
    if suite_error or failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
