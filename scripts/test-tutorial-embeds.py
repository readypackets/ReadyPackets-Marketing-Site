#!/usr/bin/env python3
"""Development-only tutorial embed regression; build first, then run with Playwright/Chromium.

No provider is contacted. Local dist documents/assets are served unchanged, with
security headers parsed from dist/.htaccess. Only external provider responses are
mocked; iframe HTML deliberately contains no player, SDK, script, or telemetry.
This proves integration behavior, NOT real YouTube playback, availability, caption
availability, or third-party accessibility. No CSP exemption is used by the site.
"""
import argparse
import html
import json
import re
import threading
from datetime import datetime, timezone
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
OUTPUT = ROOT / "docs" / "TUTORIAL_EMBED_BROWSER_VALIDATION_2026-12-27.json"
KEY = "rp_website_consent_v3"
WIDTHS = [320, 390, 640, 768, 1024, 1101, 1280, 1440]
PLAYER_ORIGIN = "https://www.youtube-nocookie.com"
INVENTORY = [
    ("company-overview", "8yhyoRTAix8", "Company Overview"),
    ("packet-01", "Rf2ccqA9Hck", "Packet 1"),
    ("packet-02", "Q2rzpBO6wDo", "Packet 2"),
    ("packet-03", "q25nVYmujYM", "Packet 3"),
    ("packet-04", "neanF-Gpc4w", "Packet 4"),
    ("packet-05", "o0x4x9Ym_3U", "Packet 5"),
    ("packet-06", "HdivkKw4N6I", "Packet 6"),
    ("packet-07", "G4ihEgnN81A", "Packet 7"),
]
EMBED_QUERY = {"autoplay": ["1"], "playsinline": ["1"], "rel": ["0"], "cc_load_policy": ["1"]}
AD_FRAME_ORIGINS = {
    "https://googleads.g.doubleclick.net",
    "https://tpc.googlesyndication.com",
    "https://pagead2.googlesyndication.com",
}


def apache_headers():
    if not (DIST / "tutorials.html").is_file():
        raise RuntimeError("Build missing: run npm run build before this browser suite.")
    text = (DIST / ".htaccess").read_text()
    headers = {}
    # Conditional headers (e.g. staging noindex/HSTS) are not fabricated locally.
    for name, quote, value in re.findall(r'''^\s*Header\s+always\s+set\s+([\w-]+)\s+(['"])(.*?)\2\s*$''', text, re.M):
        assert name.lower() not in {key.lower() for key in headers}, f"Duplicate unconditional header: {name}"
        headers[name] = value.replace(r'\"', '"').replace(r'\\', '\\')
    for required in ["Content-Security-Policy", "Permissions-Policy", "Referrer-Policy"]:
        assert required in headers, f"Missing {required} in built .htaccess"
    return headers


def directives(csp):
    result = {}
    for entry in csp.split(";"):
        parts = entry.split()
        if parts:
            assert parts[0] not in result, f"Duplicate CSP directive: {parts[0]}"
            result[parts[0]] = parts[1:]
    return result


def watch_url(video_id):
    return f"https://www.youtube.com/watch?v={video_id}"


def embed_url(video_id):
    return f"{PLAYER_ORIGIN}/embed/{video_id}?autoplay=1&playsinline=1&rel=0&cc_load_policy=1"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", default="/usr/bin/chromium")
    args = parser.parse_args()
    headers = apache_headers()
    csp = directives(headers["Content-Security-Policy"])
    results, requests, errors, geometry, mapping = [], [], [], [], []
    contexts = []
    failure = None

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
        try:
            fn()
        except Exception as error:
            results.append({"name": name, "passed": False, "error": str(error)})
            raise
        results.append({"name": name, "passed": True})
        print(f"Tutorial embed PASS: {name}", flush=True)

    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=args.browser, headless=True, args=["--no-sandbox"])

            def session(label, analytics=None, javascript=True, blocked=False, expected_csp=False):
                context = browser.new_context(java_script_enabled=javascript, viewport={"width": 1440, "height": 1000})
                contexts.append(context)
                if analytics is not None:
                    consent = {"version": 3, "analytics": analytics, "advertising": False, "updatedAt": datetime.now(timezone.utc).isoformat()}
                    context.add_init_script(f"if (window === window.top && location.origin === {json.dumps(base)}) {{ localStorage.setItem({json.dumps(KEY)}, {json.dumps(json.dumps(consent))}); }}")
                context.add_init_script("""window.__tutorialCspViolations = [];
                    document.addEventListener('securitypolicyviolation', event => {
                        window.__tutorialCspViolations.push({directive:event.effectiveDirective, blockedURI:event.blockedURI});
                    });""")

                def intercept(route):
                    request = route.request
                    parsed = urlsplit(request.url)
                    if f"{parsed.scheme}://{parsed.netloc}" == base:
                        route.continue_()
                        return
                    entry = {"scenario": label, "url": request.url, "resource_type": request.resource_type,
                             "method": request.method, "headers": request.headers}
                    requests.append(entry)
                    if parsed.hostname == "www.youtube-nocookie.com" and parsed.path.startswith("/embed/"):
                        entry["kind"] = "embed"
                        if blocked:
                            entry["mock"] = "aborted to simulate unavailable embed"
                            route.abort("failed")
                            return
                        video_id = parsed.path.removeprefix("/embed/")
                        entry["mock"] = "labeled HTML, not real playback"
                        route.fulfill(status=200, content_type="text/html; charset=utf-8", headers={"Content-Security-Policy": "default-src 'none'; frame-ancestors *"},
                                      body=f'<!doctype html><html lang="en"><head><title>Mock tutorial {html.escape(video_id)}</title></head><body><main id="mock-tutorial" data-video-id="{html.escape(video_id)}"><h1>Mock tutorial {html.escape(video_id)}</h1><p>Deterministic integration fixture; no actual playback or telemetry.</p></main></body></html>')
                    elif parsed.hostname == "www.youtube.com" and parsed.path == "/watch":
                        entry["kind"] = "watch"
                        entry["mock"] = "direct-link destination HTML"
                        route.fulfill(status=200, content_type="text/html", body="<!doctype html><html lang=en><title>Mock YouTube watch destination</title><p>Direct watch link works without site JavaScript.</p></html>")
                    elif ((parsed.hostname == "www.googletagmanager.com" and parsed.path == "/gtm.js")
                          or (parsed.hostname == "www.clarity.ms" and parsed.path.startswith("/tag/"))):
                        entry["kind"] = "consented-analytics-script"
                        entry["mock"] = "inert JavaScript; no live telemetry"
                        route.fulfill(status=200, content_type="application/javascript", body="/* Mock optional provider; no SDK or telemetry executed. */")
                    else:
                        entry["kind"] = "unexpected-external"
                        entry["mock"] = "aborted; no network access"
                        route.abort("blockedbyclient")

                context.route("**/*", intercept)
                page = context.new_page()
                page.on("pageerror", lambda error: errors.append({"scenario": label, "kind": "javascript", "message": str(error)}))
                page.on("console", lambda message: errors.append({"scenario": label, "kind": "csp", "expected": expected_csp, "message": message.text})
                        if message.type == "error" and re.search(r"Content Security Policy|violates.*directive", message.text, re.I) else None)
                response = page.goto(base + "/tutorials.html", wait_until="networkidle")
                assert response.status == 200
                for name in ["Content-Security-Policy", "Permissions-Policy", "Referrer-Policy"]:
                    assert response.headers.get(name.lower()) == headers[name], (name, response.headers)
                return context, page

            def wrapper(page, anchor):
                node = page.locator("[data-tutorial-video]").filter(has=page.locator(f"#tutorial-player-{anchor}"))
                assert node.count() == 1, f"One wrapper required for {anchor}"
                return node

            def provider_requests(label, kind="embed"):
                return [entry for entry in requests if entry["scenario"] == label and entry["kind"] == kind]

            def dismiss_banner(page):
                if page.locator("#cookie-banner").is_visible():
                    page.locator("[data-consent-essential]").click()

            def inactive(node):
                assert node.locator("[data-video-play]").is_visible()
                assert node.locator("[data-video-player]").get_attribute("hidden") is not None
                assert not node.locator("[data-video-player]").is_visible()
                assert node.locator("[data-video-close]").get_attribute("hidden") is not None
                assert not node.locator("[data-video-close]").is_visible()
                assert node.locator("iframe").count() == 0
                assert node.locator("[data-video-play]").get_attribute("aria-expanded") == "false"

            def fallback(node, active=True, refused=False):
                status = node.locator("[data-video-status]")
                assert status.count() == 1
                assert status.get_attribute("role") == "status"
                assert status.get_attribute("aria-live") == "polite"
                if active:
                    assert status.is_visible() and status.inner_text().strip(), "Active/refused player status must be visible and nonempty"
                    expected = r"unavailable|could not|if playback" if refused else r"if playback|could not load"
                    assert re.search(expected, status.inner_text(), re.I), status.inner_text()
                    assert not re.search(r"\b(?:now playing|playback (?:started|successful)|successfully playing)\b", status.inner_text(), re.I), status.inner_text()
                    assert not re.fullmatch(r"\s*(?:playing|loaded|ready)[.!]?\s*", status.inner_text(), re.I), status.inner_text()
                link = node.locator("[data-watch-link]")
                assert link.is_visible()
                assert re.search(r"Watch on YouTube", link.inner_text(), re.I)

            def activate(page, anchor, video_id, label, keyboard="Enter", loaded=True):
                node = wrapper(page, anchor)
                before = len(provider_requests(label))
                play = node.locator("[data-video-play]")
                play.focus()
                page.keyboard.press(keyboard)
                host = node.locator("[data-video-player]")
                host.wait_for(state="visible")
                frame = host.locator("iframe")
                frame.wait_for(state="attached")
                assert page.locator("iframe").count() == 1
                assert host.get_attribute("hidden") is None
                assert node.locator("[data-video-close]").is_visible()
                assert node.locator("[data-video-close]").get_attribute("hidden") is None
                assert not play.is_visible()
                assert play.get_attribute("aria-expanded") == "true"
                assert frame.get_attribute("src") == embed_url(video_id)
                assert node.get_attribute("data-video-title") in (frame.get_attribute("title") or "")
                assert frame.get_attribute("referrerpolicy") == "strict-origin-when-cross-origin"
                assert frame.get_attribute("allowfullscreen") is not None
                assert set((frame.get_attribute("sandbox") or "").split()) == {"allow-scripts", "allow-same-origin", "allow-presentation"}
                permissions = {part.strip().split()[0] for part in (frame.get_attribute("allow") or "").split(";") if part.strip()}
                assert permissions == {"autoplay", "encrypted-media", "fullscreen", "picture-in-picture"}, permissions
                if loaded:
                    fixture = page.frame_locator(f"#tutorial-player-{anchor} iframe").locator("#mock-tutorial")
                    fixture.wait_for(state="visible")
                    assert fixture.get_attribute("data-video-id") == video_id
                page.wait_for_load_state("networkidle")
                assert len(provider_requests(label)) == before + 1, provider_requests(label)
                request = provider_requests(label)[-1]
                parsed = urlsplit(request["url"])
                assert f"{parsed.scheme}://{parsed.netloc}" == PLAYER_ORIGIN
                assert parsed.path == f"/embed/{video_id}" and parse_qs(parsed.query) == EMBED_QUERY
                assert request["resource_type"] == "document" and request["method"] == "GET"
                assert request["headers"].get("referer") == base + "/", request
                # Cross-origin iframe navigation normally has no Origin header.
                if "origin" in request["headers"]:
                    assert request["headers"]["origin"] == base, request
                fallback(node)  # The fixture load event is intentionally not playback success.
                assert node.locator("[data-watch-link]").get_attribute("href") == watch_url(video_id)
                return node

            def close(page, node):
                button = node.locator("[data-video-close]")
                button.focus()
                page.keyboard.press("Enter")
                node.locator("iframe").wait_for(state="detached")
                inactive(node)
                assert node.locator("[data-video-play]").evaluate("button => button === document.activeElement"), "Close must restore play-button focus"
                fallback(node, active=False)

            def security_policy():
                frames = set(csp.get("frame-src", []))
                assert PLAYER_ORIGIN in frames, "CSP must explicitly permit the privacy-enhanced player origin"
                assert AD_FRAME_ORIGINS <= frames, "Existing advertising frame allowances must not disappear"
                assert frames <= AD_FRAME_ORIGINS | {PLAYER_ORIGIN, "'self'"}, frames
                for directive, values in csp.items():
                    assert not ({"'unsafe-inline'", "'unsafe-eval'", "'unsafe-hashes'"} & set(values)), (directive, values)
                    assert not ({"*", "https:", "http:"} & set(values)), (directive, values)
                    if directive != "frame-src":
                        assert not any(re.search(r"youtube|ytimg", value, re.I) for value in values), (directive, values)
                assert csp.get("object-src") == ["'none'"]
                assert csp.get("frame-ancestors") == ["'none'"]
                assert csp.get("base-uri") == ["'none'"]
                assert csp.get("style-src") == ["'self'"]
                policy = headers["Permissions-Policy"]
                autoplay = re.search(r"(?:^|,)\s*autoplay\s*=\s*\(([^)]*)\)", policy)
                assert autoplay, "Permissions-Policy must explicitly delegate autoplay"
                sources = autoplay[1].split()
                assert f'"{PLAYER_ORIGIN}"' in sources, sources
                assert set(sources) <= {"self", f'"{PLAYER_ORIGIN}"'}, sources
                for feature in ["camera", "geolocation", "microphone", "payment", "usb"]:
                    assert re.search(rf"(?:^|,)\s*{feature}\s*=\s*\(\s*\)", policy), (feature, policy)
                for path in (DIST / "assets" / "js").glob("*.js"):
                    assert not re.search(r"(?:youtube(?:-nocookie)?\.com/(?:iframe_api|player_api)|\bYT\.Player\b)", path.read_text()), path
            check("actual CSP permits only the exact embed origin; no new broad/unsafe exemptions; autoplay narrowly delegated", security_policy)

            def fresh_inventory():
                label = "fresh-inventory"
                context, page = session(label)
                assert not provider_requests(label)
                assert not [request for request in requests if request["scenario"] == label]
                assert page.locator("[data-tutorial-video]").count() == 8
                assert page.locator("iframe, video").count() == 0
                assert page.locator("[data-watch-link]").count() == 8
                assert page.locator("[data-video-play]").count() == 8
                assert page.locator("[data-tutorial-video] img").count() == 7
                for anchor, video_id, title in INVENTORY:
                    node = wrapper(page, anchor)
                    assert node.get_attribute("data-video-id") == video_id
                    assert re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id)
                    descriptive = node.get_attribute("data-video-title") or ""
                    assert title.casefold() in descriptive.casefold(), (anchor, descriptive)
                    host_id = f"tutorial-player-{anchor}"
                    assert node.locator("[data-video-player]").get_attribute("id") == host_id
                    assert node.evaluate("(node, anchor) => !!node.closest('[id=\"' + anchor + '\"]')", anchor), anchor
                    play = node.locator("button.tutorial-thumbnail[data-video-play]")
                    assert play.count() == 1 and play.get_attribute("type") == "button"
                    assert play.get_attribute("aria-controls") == host_id
                    assert re.search(r"play", play.get_attribute("aria-label") or play.inner_text(), re.I)
                    button = node.locator("button[data-video-close]")
                    assert button.count() == 1 and button.get_attribute("type") == "button"
                    assert re.search(r"close|stop", button.get_attribute("aria-label") or button.inner_text(), re.I)
                    link = node.locator("a[data-watch-link]")
                    assert link.get_attribute("href") == watch_url(video_id)
                    assert link.get_attribute("target") == "_blank"
                    assert link.get_attribute("rel") == "noopener noreferrer"
                    inactive(node)
                    fallback(node, active=False)
                    if anchor == "packet-07":
                        assert node.locator("img").count() == 0
                        assert "Packet 07" in node.locator(".tutorial-thumbnail__poster").inner_text()
                    else:
                        image = node.locator("img")
                        assert image.get_attribute("src") == f"/assets/tutorials/{video_id}.jpg"
                        image.scroll_into_view_if_needed()
                        page.wait_for_function("image => image.complete && image.naturalWidth > 0", arg=image.element_handle())
                    mapping.append({"anchor": anchor, "video_id": video_id, "title": descriptive, "watch_url": link.get_attribute("href"), "player_id": host_id})
                page.wait_for_load_state("networkidle")
                assert not [request for request in requests if request["scenario"] == label], "Scrolling/lazy images must stay first-party"
                assert not page.locator('script[src*="youtube"], script[src*="ytimg"]').count()
                context.close()
            check("eight verified DOM mappings, seven local images plus Packet 07 poster, accessible controls and no unsolicited provider loads", fresh_inventory)

            def all_players():
                label = "all-eight-keyboard"
                context, page = session(label)
                dismiss_banner(page)
                previous = None
                for index, (anchor, video_id, unused) in enumerate(INVENTORY):
                    node = activate(page, anchor, video_id, label, keyboard="Space" if index == 7 else "Enter")
                    if previous is not None:
                        inactive(previous)
                    for other_anchor, unused_id, unused_title in INVENTORY:
                        if other_anchor != anchor:
                            inactive(wrapper(page, other_anchor))
                    previous = node
                close(page, previous)
                assert page.locator("iframe").count() == 0
                assert len(provider_requests(label)) == 8
                # Repeated activation must not leave multiple players in the same host.
                anchor, video_id, unused = INVENTORY[0]
                node = activate(page, anchor, video_id, label)
                close(page, node)
                assert len(provider_requests(label)) == 9
                context.close()
            check("all eight explicit keyboard activations map to correct privacy-enhanced iframe; one active player; close/refocus and reopen", all_players)

            def analytics_isolation():
                for granted in [False, True]:
                    label = f"saved-analytics-{granted}"
                    context, page = session(label, analytics=granted)
                    assert page.locator("iframe").count() == 0
                    assert not provider_requests(label)
                    assert not provider_requests(label, "watch")
                    optional = provider_requests(label, "consented-analytics-script")
                    assert len(optional) == (2 if granted else 0), optional
                    for anchor, unused_id, unused_title in INVENTORY:
                        inactive(wrapper(page, anchor))
                    if granted:
                        anchor, video_id, unused = INVENTORY[1]
                        node = activate(page, anchor, video_id, label)
                        close(page, node)
                        page.reload(wait_until="networkidle")
                        assert page.locator("iframe").count() == 0
                        assert len(provider_requests(label)) == 1, "Saved Analytics must not recreate the closed video after reload"
                    context.close()
                label = "new-analytics-choice"
                context, page = session(label)
                page.locator("[data-consent-accept]").click()
                page.locator("#rp-google-tag-manager").wait_for(state="attached")
                page.locator("#rp-clarity").wait_for(state="attached")
                page.wait_for_load_state("networkidle")
                assert len(provider_requests(label, "consented-analytics-script")) == 2
                assert not provider_requests(label) and page.locator("iframe").count() == 0
                context.close()
            check("saved/rejected/new Analytics choices never activate YouTube or recreate a closed player", analytics_isolation)

            def invalid_ids():
                label = "tampered-video-id"
                context, page = session(label)
                dismiss_banner(page)
                anchor, video_id, unused = INVENTORY[0]
                for invalid in ["", "short", "../../video", "https://attacker.example/video", "ZZZZZZZZZZZ", INVENTORY[1][1]]:
                    node = wrapper(page, anchor)
                    node.evaluate("(node, value) => node.dataset.videoId = value", invalid)
                    node.locator("[data-video-play]").click()
                    page.wait_for_load_state("networkidle")
                    assert page.locator("iframe").count() == 0, invalid
                    assert not provider_requests(label), invalid
                    assert node.locator("[data-watch-link]").get_attribute("href") == watch_url(video_id)
                    inactive(node)
                    fallback(node, refused=True)
                node.evaluate("(node, value) => node.dataset.videoId = value", video_id)
                node.locator("[data-watch-link]").evaluate("link => link.href = 'https://attacker.example/watch?v=8yhyoRTAix8'")
                node.locator("[data-video-play]").click()
                page.wait_for_load_state("networkidle")
                assert page.locator("iframe").count() == 0
                assert not provider_requests(label)
                inactive(node)
                node.locator("[data-watch-link]").evaluate("(link, url) => link.href = url", watch_url(video_id))
                node = activate(page, anchor, video_id, label)
                close(page, node)
                context.close()
            check("malformed, URL-shaped, unknown and mismatched verified IDs plus arbitrary watch origin are refused before requests", invalid_ids)

            def unavailable_player():
                label = "unavailable-provider"
                context, page = session(label, blocked=True)
                dismiss_banner(page)
                anchor, video_id, unused = INVENTORY[0]
                node = activate(page, anchor, video_id, label, loaded=False)
                fallback(node)
                close(page, node)
                context.close()
            check("aborted provider load retains visible conditional playback status and direct YouTube fallback; close still works", unavailable_player)

            def responsive():
                label = "activated-responsive"
                context, page = session(label, analytics=False)
                for width in WIDTHS:
                    for theme in ["light", "dark"]:
                        page.set_viewport_size({"width": width, "height": 1000})
                        page.emulate_media(color_scheme=theme)
                        page.goto(base + "/tutorials.html", wait_until="networkidle")
                        page.evaluate("theme => READYPACKETS_WEBSITE_THEME.setPreference(theme)", theme)
                        assert page.locator("iframe").count() == 0
                        for anchor, video_id, unused in INVENTORY:
                            node = activate(page, anchor, video_id, label)
                            host = node.locator("[data-video-player]")
                            frame = host.locator("iframe")
                            host_box, frame_box = host.bounding_box(), frame.bounding_box()
                            assert host_box and frame_box
                            style = frame.evaluate("node => ({aspectRatio:getComputedStyle(node).aspectRatio,minHeight:getComputedStyle(node).minHeight})")
                            ratio = [float(number.strip()) for number in style["aspectRatio"].split("/")]
                            assert len(ratio) == 2 and abs(ratio[0] / ratio[1] - 16 / 9) < .001, style
                            assert float(style["minHeight"].removesuffix("px")) >= 200, style
                            assert host_box["height"] >= 199 and frame_box["height"] >= 199, (width, theme, anchor, host_box, frame_box)
                            assert abs(frame_box["height"] - max(200, frame_box["width"] * 9 / 16)) <= 3, frame_box
                            assert abs(frame_box["width"] - host_box["width"]) <= 3
                            assert abs(frame_box["height"] - host_box["height"]) <= 3
                            assert frame_box["x"] >= -1 and frame_box["x"] + frame_box["width"] <= width + 1, frame_box
                            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), (width, theme, anchor)
                            geometry.append({"width": width, "theme": theme, "anchor": anchor, "host": host_box, "iframe": frame_box, "computed": style})
                            close(page, node)
                        print(f"  All eight activated players: {width}px {theme}", flush=True)
                context.close()
            check("all eight activated players remain 16:9/minimum 200px, contained and overflow-free at eight widths in Light/Dark", responsive)

            def no_javascript():
                label = "no-javascript"
                context, page = session(label, javascript=False)
                assert page.locator("[data-tutorial-video]").count() == 8
                assert page.locator("iframe").count() == 0
                assert not [request for request in requests if request["scenario"] == label]
                for anchor, video_id, unused in INVENTORY:
                    node = wrapper(page, anchor)
                    assert node.locator("[data-video-play]").get_attribute("hidden") is not None
                    assert not node.locator("[data-video-play]").is_visible()
                    assert node.locator("[data-video-player]").get_attribute("hidden") is not None
                    assert node.locator("[data-video-close]").get_attribute("hidden") is not None
                    assert not node.locator("[data-video-close]").is_visible()
                    link = node.locator("[data-watch-link]")
                    assert link.is_visible() and link.get_attribute("href") == watch_url(video_id)
                    assert link.get_attribute("target") == "_blank"
                    assert link.get_attribute("rel") == "noopener noreferrer"
                    with page.expect_popup() as opened:
                        link.click()
                    popup = opened.value
                    popup.wait_for_load_state("networkidle")
                    assert popup.url == watch_url(video_id)
                    popup.close()
                    assert page.locator("iframe").count() == 0
                assert not provider_requests(label)
                assert len(provider_requests(label, "watch")) == 8
                context.close()
            check("static HTML hides unusable play/close controls; all eight retained direct YouTube links work without JavaScript", no_javascript)

            def csp_origin_rejection():
                label = "negative-csp-probes"
                context, page = session(label, expected_csp=True)
                dismiss_banner(page)
                anchor, video_id, unused = INVENTORY[0]
                node = activate(page, anchor, video_id, label)
                forbidden = ["https://www.youtube.com/embed/8yhyoRTAix8", "https://player.example.test/embed/8yhyoRTAix8", "https://www.youtube-nocookie.com.attacker.test/embed/8yhyoRTAix8"]
                page.evaluate("urls => { for (const url of urls) {const frame = document.createElement('iframe'); frame.src = url; frame.dataset.cspProbe = 'true'; document.body.append(frame);} }", forbidden)
                page.wait_for_function("window.__tutorialCspViolations.filter(item => item.directive === 'frame-src').length >= 3")
                violations = page.evaluate("window.__tutorialCspViolations")
                blocked_hosts = {urlsplit(item["blockedURI"]).hostname for item in violations if item["directive"] == "frame-src"}
                assert {urlsplit(url).hostname for url in forbidden} <= blocked_hosts, violations
                assert not provider_requests(label, "unexpected-external"), "Bad origins must be blocked by CSP before routing/network"
                assert len(provider_requests(label)) == 1
                page.locator("[data-csp-probe]").evaluate_all("nodes => nodes.forEach(node => node.remove())")
                close(page, node)
                context.close()
            check("browser enforces exact frame-src against ordinary YouTube, unrelated hosts and deceptive provider lookalike", csp_origin_rejection)

            def final_safety():
                assert not [request for request in requests if request["kind"] == "unexpected-external"], requests
                assert not [error for error in errors if error["kind"] == "javascript" or not error.get("expected", False)], errors
                for entry in requests:
                    assert entry["mock"], entry
            check("no SDK, unexpected external requests, live telemetry, JavaScript errors or unplanned CSP violations", final_safety)
            for context in contexts:
                context.close()
            browser.close()
    except Exception as error:
        failure = f"{type(error).__name__}: {error}"
        raise
    finally:
        server.shutdown()
        server.server_close()
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT.write_text(json.dumps({
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "scope": "Actual dist documents, CSS, JS, Apache CSP/Permissions-Policy; mocked provider-only responses; all eight official videos; activation, fallback, consent, no-JS and eight-width Light/Dark reflow.",
            "real_playback_verified": False,
            "limitations": "Mock iframe HTML validates integration only. Native iframe load does not prove real playback; embedding availability, real controls/captions and third-party accessibility require separate manual verification.",
            "passed": sum(item["passed"] for item in results), "tests": results, "failure": failure,
            "widths": WIDTHS, "themes": ["light", "dark"], "headers": headers,
            "mappings": mapping, "activated_geometry": geometry,
            "external_requests": requests, "javascript_csp_errors": errors,
            "telemetry": "All external requests intercepted and mocked or aborted; no live provider telemetry.",
        }, indent=2) + "\n")
        print(f"Tutorial embed evidence: {OUTPUT}", flush=True)


if __name__ == "__main__":
    main()
