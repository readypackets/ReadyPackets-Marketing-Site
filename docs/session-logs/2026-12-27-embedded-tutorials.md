# December 27, 2026 — Embedded tutorial playback

## Request and responses

User request, verbatim:

> can you fix the videos so that they can play embedded inside website as well as link to the Youtube page

Initial assistant response, verbatim:

> I’ll add embedded playback to each tutorial while keeping the YouTube links. I’ll make the players load only when someone chooses to play, then test the mobile layout and publish the changes and session records to GitHub.

Continuation response, verbatim:

> I’m continuing the embedded-player update. I’ve confirmed YouTube’s privacy-enhanced embed requirements and will keep the direct YouTube links as a fallback.

Implementation progress response, verbatim:

> Each tutorial now has a “Play here” control and a separate “Watch on YouTube” link. I’m testing keyboard controls, mobile layouts, and player unloading, including that no YouTube player loads before a visitor chooses one.

## Authorization and preserved scope

This follow-up supersedes the preceding link-only Tutorials implementation. It authorizes marketing-page source, narrow child-frame security permissions, testing and ordinary GitHub/live publication through the existing static-hosting workflow. The marketing checkout started clean at `e3af1b2441ebb80e4bcca92a584d5a967b7d291a` on `main`. The customer portal, production VPS, authentication/MFA, customer data, separately bound interactive demos and HTML screenshot galleries remain outside this task and unchanged. No Manus integration/runtime, new package, OAuth, provider management credential or backend is added.

## Source changes

Each of Company Overview and Packet 1–7 retains its verified official YouTube watch URL and packet mapping. Local preview buttons load one titled privacy-enhanced iframe only when explicitly chosen. Close video removes the browsing context and returns keyboard focus; choosing another video unloads the previous one. Without JavaScript, direct watch links remain available and inactive play buttons remain hidden.

The browser uses a fixed eight-ID allowlist and checks the original matching watch link before activation. It constructs only `https://www.youtube-nocookie.com/embed/<ID>` with native controls, inline playback, caption request, same-channel related-video preference and playback requested after explicit activation. Browser policy may require pressing Play inside the native player. A cross-origin iframe load event is not treated as proof of playing video. The external fallback remains visible throughout.

CSP adds only the exact privacy-enhanced child-frame origin. Autoplay is delegated only to that origin; camera, microphone, geolocation and existing denials stay intact. The frame has narrowly delegated media permissions and a sandbox without parent navigation, forms or popups. Parent `X-Frame-Options: DENY`, `frame-ancestors 'none'`, strict script/style rules, no inline/eval exemptions and origin-only referrer policy are preserved. The required origin referrer avoids YouTube's documented missing-identity error 153.

The tutorial introduction and privacy notice disclose provider connection/viewing processing after activation. Explicit playback does not grant website Analytics or Advertising preferences. Privacy-enhanced mode is not anonymous or processing-free playback. README, machine-readable discovery, security/privacy documentation and the separate application context record are updated. Packet 7 retains its price-free first-party poster; the approved logo repair and all reciprocal packet links remain intact.

## Official source checks

Read on December 27, 2026:

- https://support.google.com/youtube/answer/171780?hl=en — privacy-enhanced host, embedding restrictions, autoplay and mandatory HTTP Referer.
- https://developers.google.com/youtube/player_parameters — 200×200 minimum viewport, inline playback, captions, autoplay and `rel=0` semantics.
- https://developers.google.com/youtube/iframe_api_reference — embedding errors 101/150 and missing-identity error 153. No API SDK is installed.

The earlier eight-video source inventory remains `docs/YOUTUBE_VIDEO_SOURCE_2026-12-27.json`. Unknown upload dates are not invented for video-rich-result schema.

## Validation and publication

Initial `npm run package` passed: 11 normal pages, 36 required artifacts and 12 dependency-free Google consent regression scenarios. JavaScript syntax and Git whitespace checks passed. Independent source review, full browser regressions, dedicated activation tests, automated accessibility scans, exact-commit GitHub workflows, deployment marker and real live-site/player observations are recorded below only after completion. Mocked frames and HTTP 200 responses must not be reported as proof of actual YouTube playback.

### Completed local acceptance

The focused independent source review found no implementation blocker. Header escaping/selection, syntax, fixed IDs, origin referrer, privacy separation, parent framing protections and teardown/focus behavior were reviewed without changing source.

The updated historical browser suite passed **24/24 scenarios**, preserving consent withdrawal, responsive packet disclosures, reciprocal links, approved logo geometry, navigation, no-JS content and all twelve routes at eight widths. No JavaScript or unintended CSP errors occurred. The dedicated embedded-player suite passed **10/10 scenarios**, including **128 activated geometry cases** (all eight videos × eight widths × Light/Dark), 141 mocked embed requests and eight mocked direct-watch navigations. Exact player URLs, origin-only Referer, frame attributes, one-at-a-time unloading, keyboard play/close/refocus, reload, invalid-ID/watch-origin refusal, fallback, Analytics isolation and no-JS links passed. The three deliberate forbidden-origin CSP probes produced the expected blocked-request errors; no unexpected provider calls occurred.

Eight automated About/Tutorials desktop/mobile Light/Dark WCAG scans had **zero automated violations**. Each retains manual review items; these are not ADA or legal certification and do not certify the third-party player. Original dated browser/accessibility evidence and screenshots remain unchanged. New evidence files are `docs/BROWSER_EMBEDDED_VALIDATION_2026-12-27.json`, `docs/TUTORIAL_EMBED_BROWSER_VALIDATION_2026-12-27.json`, `docs/ACCESSIBILITY_EMBEDDED_VALIDATION_2026-12-27.json` and `docs/screenshots/2026-12-27-embedded/`.

Eight live provider embed HTML endpoints returned HTTP 200 with an origin Referer. Player-response metadata was not extracted, so this is not proof of embedding availability or playback. A real local-browser, exact-CSP probe loaded the Company Overview player, but YouTube displayed **“Sign in to confirm you’re not a bot”**. No sign-in or bot-protection bypass was attempted. Live release verification must retain that limitation and distinguish controls from real media playback.

The static archive passed ZIP integrity. SHA-256 of the tested archive: `7c9b1a0bf5af02ba1c7f0662791a3b9ff942cd1bc4495d6a62e36df3da5996e5`. Fresh `git fetch origin main` found no divergence before publication. No portal or provider-account settings were changed.

Publication progress response, verbatim:

> The browser tests and eight automated accessibility scans passed. I’m publishing the update now, then checking the live page and security headers. YouTube showed a bot-check screen during the automated playback probe, so I can verify the website controls but not claim every video played successfully from this environment.

### Additional user guidance — 13:46 US Eastern

User, verbatim:

> please make sure that the site remains 100% responsive for all devices as well as ada compliant and maximized for SEO, AEO, GEO so all search engines, as well AI chat and AI agents can find the site

Assistant acknowledgement, verbatim:

> Got it. I’ll preserve the responsive layouts and WCAG 2.2 AA accessibility target, and verify the live SEO/AEO/GEO discovery files and crawlable content. I can test these controls, but cannot guarantee legal ADA compliance or inclusion by every search engine and AI service.

Existing regression coverage already exercises all 12 routes at 320, 390, 640, 768, 1024, 1101, 1280 and 1440 pixels, plus all eight activated players across those widths in Light/Dark. The eight automated accessibility scans passed; human assistive-technology and third-party player/caption review remain appropriate. Static HTML, distinct canonical titles/descriptions, semantic headings, structured data, Open Graph/Twitter previews, unrestricted public robots, eleven-page sitemap, `llms.txt` and `ai.txt` are retained. Live raw-HTML/search-and-AI-crawler checks follow.

### First publication and live-host findings

Initial implementation `a6636b9084b08da5326ed964d4ea701b22562a1e` passed both exact-commit GitHub workflows and its generated deployment marker. Live HTML served revision `d59c509c1647`; four clean desktop/mobile Light/Dark browser cases passed native keyboard activation/close/unload and preserved privacy preferences. All eight real desktop player probes encountered YouTube's sign-in/bot challenge, so **none are recorded as proven actual playback**. These observations are in `docs/LIVE_EMBEDDED_BROWSER_CHECK_2026-12-27.json`.

The live header check correctly stopped acceptance: LiteSpeed preserved literal backslashes around the quoted autoplay origin in the emitted Permissions-Policy. The original local test normalized Apache escape syntax and could not reveal this host-specific serialization difference. The correction uses a single-quoted directive value containing unescaped double-quoted origin text; the test parser now supports both outer quoting forms, and a static guard prevents regression. Camera/microphone/etc denials, exact frame host and parent anti-framing controls are unchanged. Fresh public-header validation is required before claiming the correction live.

The first raw robots check also stopped: Cloudflare prepends managed training-crawler Disallow groups, despite the first-party wildcard Allow rule. It would be false to call every bot permitted. Updated source explicitly allows public search/user-retrieval crawler names and adds `search=yes,ai-input=yes,ai-train=no` intent, keeping training opt-out and the portal's separate authenticated boundary. Verified official Cloudflare and OpenAI guidance distinguishes Search/Agent access from Training. Account-side edge policy remains separate; simple User-Agent probes are not genuine crawler/IP or index-inclusion proof.

The metadata follow-up also adds the existing approved PNG as explicit Twitter image/alternative text, Open Graph image alternative text, and the verified official YouTube channel as Organization `sameAs`. No new logo, fabricated claim or runtime dependency is introduced. Updated SEO guidance documents static content, tutorial schema, responsiveness evidence, raster previews, search/training distinctions and operator Search Console/Bing submission recommendations.

Live-check progress response, verbatim:

> The live check found a hosting issue: LiteSpeed is preserving backslashes in the new media-permissions header. I’m correcting that before final acceptance. I also confirmed Cloudflare adds rules that block AI-training crawlers; I’ll distinguish those from search and answer-engine discovery rather than claim all bots have access.

A temporary release-verifier bug initially counted `data-video-player` together with `data-video-play`; it was corrected to match the complete play-button attribute. This was a verification-script defect, not a website defect. No source retry or host-security weakening was performed for that counting issue.

### Corrected-source acceptance

The header/metadata/discovery follow-up passed a fresh `npm run package`, all **10 dedicated embedded scenarios / 128 active geometry combinations**, and **eight accessibility scans with zero automated violations**. A separate read-only source reviewer found no blocker and confirmed no training opt-in, broadened CSP, runtime dependency or portal exposure. Previous 24-scenario all-route/browser results remain applicable to the unchanged visual/browser code; the modified header parser was tested afresh. Archive SHA-256: `3c520f0ce7f8c06bc296146146e8e110df560585f35559a119c7b47453bbb88d`.

The corrected public header, metadata, robots rules and real desktop/mobile controls must be checked after this source publication. No Cloudflare settings, bot-training permission, provider account or portal data is changed. The existing real-player bot-challenge limitation remains explicit.

## Final live acceptance

Corrected implementation source: **`ee616a83a31b0333a6676b045ff12103b9b07114`**. Both exact-commit GitHub workflows passed: [Static marketing site validation — 52155812036](https://github.com/readypackets/ReadyPackets-Marketing-Site/actions/runs/52155812036) and [Publish Hostinger static branch — 52155812023](https://github.com/readypackets/ReadyPackets-Marketing-Site/actions/runs/52155812023). The generated `hostinger-static` source marker matched that exact commit.

All **12 live routes** passed expected HTTP status, tutorial navigation, current asset revision `d59c509c1647`, parent anti-framing, strict CSP, origin referrer and the corrected unescaped exact-origin Permissions-Policy. **11 live first-party assets** byte-match the tested artifact. Eight direct watch links/play buttons, seven packet mappings, neutral Packet 7 preview and approved logo repair remain intact. The core browser/CSS bytes are unchanged by the subsequent header/metadata/discovery correction.

Live raw-HTML checks passed on **11 indexable pages**, including distinct titles/descriptions, canonical links, meaningful semantic content, Organization/WebSite/FAQ/Tutorials schema and complete approved PNG social-preview metadata. The **11 sitemap URLs**, `robots.txt`, `llms.txt`, `ai.txt`, and a real noindex HTTP404 were verified. Public robots permits the selected search/AI-retrieval names and preserves training opt-out. Of **24 sample search/retrieval User-Agent requests**, **three returned HTTP403**. These probes do not originate from genuine verified crawler IPs, so they cannot establish a genuine Google/Bing/AI crawl failure or universal access. Cloudflare security was not weakened or changed to accept spoofed bots. Search Console/Bing ownership, sitemap submission and verified crawler monitoring remain operator recommendations. An independent external AI-readable fetch successfully extracted all eight live tutorial titles/watch links and packet descriptions.

Four clean **1440/390px × Light/Dark** live browser cases passed first-party controls, no initial YouTube request, keyboard play/close/refocus, minimum player geometry, unload and unchanged preference storage. All eight real desktop video probes again showed YouTube's **sign-in/bot challenge**. **Actual tutorial media playback is not claimed as verified**. The site has the embedded players and persistent external fallback; provider restrictions, browser playback policy and captions remain separate from the first-party acceptance.

Final evidence: `docs/GITHUB_EMBEDDED_IMPLEMENTATION_VALIDATION_2026-12-27.json`, `docs/LIVE_EMBEDDED_MARKETING_CHECK_2026-12-27.json`, `docs/LIVE_DISCOVERABILITY_EMBEDDED_CHECK_2026-12-27.json`, `docs/LIVE_EMBEDDED_BROWSER_CHECK_2026-12-27.json`, the browser/accessibility files listed above and separate embedded screenshots. No portal/VPS, customer data, authentication/MFA, demo/gallery, provider-account or DNS/TLS change occurred. The following documentation-only publication saves acceptance without modifying runtime behavior; its workflows/marker are checked separately without another evidence-commit loop.

Closing progress response, verbatim:

> The corrected update is live, and the public security headers now pass. Responsive, accessibility, metadata, sitemap and AI-readable content checks also passed. I’m saving the final evidence to GitHub, including the limits: YouTube blocked automated playback with a bot challenge, and Cloudflare rejected three unverified crawler probes.

## Final user-facing response

The update is live on the [Tutorials page](https://www.readypackets.com/tutorials.html). All eight tutorials now have **Play here**, **Close video**, and retained **Watch on YouTube** links.

- **Responsive:** All 12 routes tested at eight widths from 320–1440px, plus 128 active-player layouts across Light/Dark modes.
- **Accessibility:** Keyboard play/close/focus controls passed; eight WCAG scans returned zero automated violations. This is not legal ADA certification.
- **SEO/AEO/GEO:** Verified crawlable HTML, canonical metadata, structured data, social previews, sitemap, search/AI-retrieval robots rules, `llms.txt` and `ai.txt`.

Code, application context and session records are published to [GitHub](https://github.com/readypackets/ReadyPackets-Marketing-Site). The [full change and validation record](/home/ubuntu/readypackets-marketing-update-20261219/docs/session-logs/2026-12-27-embedded-tutorials.md) includes the tests and deployment evidence.

**Verification limits:** YouTube’s bot challenge prevented automated proof of actual video playback. Cloudflare also rejected some unverified crawler probes; genuine crawler access should be confirmed in Search Console/Bing Webmaster Tools. Neither indexing by every engine nor universal device/legal compliance can be guaranteed. The portal, demos and screenshot galleries remain unchanged.
