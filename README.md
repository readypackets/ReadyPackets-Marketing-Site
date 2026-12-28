# ReadyPackets Website

A **fully independent, static** ReadyPackets website for Hostinger, Bluehost, Cloudflare Pages, S3-compatible static hosting, or comparable shared hosting.

> It contains **no portal runtime, database connection, customer data, customer files, portal authentication, portal cookies, server-side API, Manus dependency, or portal secret**.

The public ReadyPackets website links visitors to the separately deployed ReadyPackets portal:

- Primary: `https://my.readypackets.com`
- Alternate: `https://portal.readypackets.com`

All public customer-entry calls to action use the primary portal root (`https://my.readypackets.com/`) rather than a hard-coded registration route. This keeps the public site aligned with the portal’s own login and onboarding flow.

## What ships

- Story-led landing page with an explanation of the ReadyPackets process and the official Company Overview video directly below the hero; click-to-load playback and a direct YouTube fallback
- Public pages for process, solution areas, FAQ, about, contact, privacy/cookies, accessibility, Terms of Use, and Refund Policy
- An accessible, price-free packet explorer for seven approved offerings and all 19 associated tiers; opening a packet expands the full-width responsive comparison with every tier, timeline, outcome, and included offering/expandable source description from Product Matrix v4.0
- Tutorials page with all eight official channel videos verified December 27, 2026: Company Overview and Packet 1–7, mapped to the seven current packet offerings; local previews, user-activated privacy-enhanced embedded playback and retained direct YouTube links
- Semantic HTML, responsive CSS, keyboard-first navigation, reduced-motion support, and WCAG 2.2 AA design/test target
- System-first Light/Dark/System icon control with local-only explicit preference storage
- CSS-only glass-and-gloss surfaces, soft edge highlights and layered shadows in both themes; opaque no-blur fallback, reduced-transparency and forced-color handling; no new image, font, script or hosted dependency
- Indexable server-rendered-in-build HTML—no JavaScript required for core content
- Canonical tags, Open Graph/Twitter metadata, Organization/WebSite/FAQ schema, XML sitemap, `robots.txt`, `llms.txt`, and `ai.txt`
- Consent-first Google Tag Manager (`GTM-KBV88BVM`) on every page including 404, plus Microsoft Clarity; no provider request before fresh Analytics consent, while PostHog remains unconfigured. GA4 reporting requires a published Google Analytics destination in the container
- Consent-gated manual AdSense and direct-sponsorship capability, disabled by default and documented for required CMP/privacy review
- Hostinger/Bluehost Apache/LiteSpeed `.htaccess` security headers and canonical-host redirect baseline
- Only the supplied, approved updated ReadyPackets light/dark PNG logo family; no retired Document-Flow artwork

## Local build

Requires Node.js 22 or later; no package installation is required.

```bash
npm run build
npm run validate
npm run preview
```

Open `http://127.0.0.1:4173` after the preview command starts.

## Prepare a deployable archive

```bash
npm run package
```

This writes `ReadyPackets-Marketing-Static.zip`. Upload the **contents** of `dist/` (or extract the archive directly) to the public web root—not the source tree.

## Tutorial maintenance

`scripts/tutorial-videos.mjs` is a verified build-time channel snapshot, not automatic synchronization. `docs/YOUTUBE_VIDEO_SOURCE_2026-12-27.json` records the official channel and oEmbed verification. Each packet number maps to the same numbered video; Company Overview remains general. The shared packet explorer links back to each tutorial, and tutorial offering links open the corresponding packet disclosure when JavaScript is available. All catalogue content and links also remain available without JavaScript.

Each **Play here** button creates a titled YouTube privacy-enhanced iframe only after a visitor chooses it. A separate **Watch on YouTube** link is always available, including without JavaScript. **Close video** removes the browsing context, and opening another video unloads the previous player. Browser policy may require the viewer to press Play inside the native player. Video activation does not grant website Analytics/Advertising consent. No player SDK, API key, OAuth or runtime library is installed; embedded playback necessarily contacts YouTube after the explicit choice. Read the embedded-video section of the public privacy notice.

To add a future upload, verify it belongs to `@ReadyPackets` and permits embedding, update the inventory/source record and the fixed ID allowlist in `src/assets/js/site.js`, save its preview under `src/assets/tutorials/`, and update the dated page copy and tests. Keep previews local and watch links explicit. The CSP permits only `https://www.youtube-nocookie.com` for YouTube child frames; its autoplay permission is scoped to that exact origin. Preserve the origin-only referrer required by YouTube, parent anti-framing controls and strict script/style policy. The Tutorials page uses CollectionPage/ItemList schema; unknown upload dates are not invented for video-rich-result markup.

The optional development browser regression runner is `python3 scripts/test-browser.py` and requires Playwright plus Chromium on the testing machine only. Neither is a deployed site dependency.

Packet 7 uses a neutral first-party HTML/CSS preview because its official thumbnail contains a discount claim. The public site remains price-free, and the official video link is unchanged. The other seven previews are locally hosted official JPEG thumbnails. Automated About/Tutorials accessibility checks run with `python3 scripts/test-accessibility.py --axe-script /path/to/trusted/axe.min.js`; the scanner is development-only and never copied to `dist/`.

`python3 scripts/test-tutorial-embeds.py` adds deterministic mocked-provider playback-control/privacy checks. Those tests prove website activation, unloading and URL/permission behavior, not actual YouTube playback or future provider availability. Release evidence distinguishes mocked controls from real live-player observations.

The homepage reuses the same reviewed Company Overview video/helper and player behavior. Its hero link targets `/#company-overview`; the responsive section includes company context, the 3:23 duration, all-tutorials link and embedded-video privacy disclosure. Homepage WebPage/WebPageElement schema references the verified overview without invented upload dates or video-rich-result promises. `python3 scripts/test-homepage-overview.py` checks homepage playback controls, eight-width Light/Dark reflow and trusted development-only accessibility scans. No new website runtime dependency or security-header change is needed.

## Configuration

Edit `scripts/site-data.mjs` before a production build only to:

1. Confirm `siteUrl` is the exact canonical public hostname.
2. Confirm the primary/alternate portal URLs.
3. Review public copy, service boundaries, and legal/contact addresses.

The shared page head and 404 template set public Google container `GTM-KBV88BVM`; `src/assets/js/google-analytics.js` initializes its consent-first loader. `src/assets/js/site-config.js` contains the public Microsoft Clarity project identifier for the ReadyPackets website. Add a PostHog project key only after the equivalent privacy review. Provider identifiers are public browser configuration—not secrets.

Analytics and advertising are still not loaded until a visitor affirmatively opts in through the matching privacy preference. Never place a password, private key, API secret, database credential, portal key, or any non-public value in `site-config.js`. Before configuring an ad identifier, follow [Advertising, Sponsorship, and Consent Operations](docs/ADVERTISING_AND_CONSENT_OPERATIONS.md); a browser preference gate is not a substitute for a certified CMP/TCF implementation where that is required.

## Deployment

For Hostinger, the recommended path is Git deployment of the generated **`hostinger-static`** branch—not the source branch `main` and not a Node.js app. GitHub Actions builds and validates `main`, then publishes only the static `dist/` contents plus a minimal no-dependency build-preflight manifest to that deployment branch. The ZIP remains a rollback fallback. If `go.readypackets.com` is used for staging, attach it to the Hostinger marketing website, point only that Cloudflare record to the exact Hostinger target, and wait for direct Hostinger TLS to work before enabling Cloudflare proxying; it is a staging host, not a portal alias. Read the [Hostinger production runbook](docs/HOSTINGER_PRODUCTION_DEPLOYMENT_RUNBOOK.md), [Hostinger & Bluehost deployment guide](docs/HOSTINGER_BLUEHOST_DEPLOYMENT.md), and [Security headers](docs/SECURITY_HEADERS.md) before going live. The reusable privacy process and operational requirements are in [Analytics & privacy](docs/ANALYTICS_AND_PRIVACY.md). Discoverability controls are documented in [SEO, AEO & GEO](docs/SEO_AEO_GEO.md).

## Compliance scope

The site is built with **WCAG 2.2 AA** accessibility and consent-first privacy controls as operational targets. No source code can itself guarantee ADA, GDPR, ePrivacy, CCPA/CPRA, or other legal compliance in every jurisdiction. Before public launch, have qualified accessibility and privacy/legal professionals review the deployed configuration, policies, provider terms, retention, notices, and business practices.

## Repository hygiene

Meaningful work is recorded in `SESSION_LOG.md`. The artifact is versioned in this repository; the original portal/split repository remains untouched for rollback safety.
