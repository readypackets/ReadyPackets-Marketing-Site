# Consent-first website analytics and optional providers

## Current configuration

The independent ReadyPackets website uses Google Tag Manager container **`GTM-KBV88BVM`** and Microsoft Clarity project **`z1tfowyskv`**. PostHog and advertising identifiers remain empty. There is no analytics package, authentication integration, hosted application dependency, or external build dependency.

Every generated page, including the custom 404 page, includes one first-party `google-analytics.js` script immediately after the charset declaration at the top of `<head>`. Its `data-google-container` attribute contains the supplied public container ID. This locally hosted script initializes `window.dataLayer` and the supplied `gtag` function, sets consent defaults to denied, and creates the supplied async `https://www.googletagmanager.com/gtm.js?id=GTM-KBV88BVM` script only after affirmative **Analytics** consent. `gtag('js', new Date())` is queued before that asynchronous load. There is no unconditional external script, inline executable snippet, duplicate direct Google tag, or consent-bypassing noscript iframe.

This is the consent-gated equivalent of the owner's snippet, not a byte-for-byte unconditional insertion. Google’s current installation guide contains the supplied two-script form; adding the older two-part installation on top would create a duplicate.

## Consent and withdrawal

The shared first-party preference module is `window.READYPACKETS_PRIVACY`. Both the early Google bootstrap and deferred website behavior use the same reader/writer. Consent version **3** uses `rp_website_consent_v3`; versions 1 and 2 are not accepted and are removed where browser storage permits. Adding Google is a material provider change, so prior Analytics consent is not reused. A valid saved record needs Boolean Analytics/Advertising choices and a nonfuture update timestamp within one year.

Fresh visits, essential-only choices, advertising-only choices, expired records, malformed records, old records, and unavailable storage produce no Google or Clarity loader request. A browser-storage failure does not crash the preference dialog: the immediate choice is applied to the current page, while later visits ask again. Failed writes invalidate an old stored grant and set a denial-only cookie (`rp_website_consent_denied_v3`) so a readable stale grant cannot resume tracking after withdrawal/reload. A cookie is never used as a fallback permission to grant consent.

Google `analytics_storage` is granted only for Analytics. **`ad_storage`, `ad_user_data`, and `ad_personalization` always remain denied** for this Analytics integration, including when the separate Advertising category is selected. `ads_data_redaction` is enabled, URL passthrough is disabled, and the website does not enable Google signals or ad personalization signals.

Withdrawal first opts out other configured providers and updates Google to denied. If Google code has already loaded, the external script element is removed and the current document reloads, ending the existing provider runtime. Removing a script alone would not unload JavaScript that already executed. Cross-tab withdrawal/removal also reloads an already-consented tab. A request already in flight may finish; consent is not retrospective deletion of provider-held data.

Clarity receives ConsentV2 with analytics granted/denied as appropriate and advertising denied. Optional PostHog retains disabled autocapture/session replay, `person_profiles: 'never'`, opt-out-by-default, and the reviewed path-only website event. Its delayed loader checks consent again before initialization. Advertising retains its separate configured-placement gate.

## Google Analytics versus Tag Manager

`GTM-KBV88BVM` is a **Tag Manager container ID**, not a GA4 measurement ID. The site installs the supplied container; GA4 reports depend on a Google Analytics destination/Google tag being configured and published inside it. Do not invent a `G-...` measurement ID or also paste a standalone GA4 tag into the website.

The application source cannot prove correct property ownership, destination settings, tag firing, reporting, access roles, retention, or data processing. These are separate provider-side acceptance checks. No Google account settings are changed by this repository update.

The public container endpoint returned HTTP 200 on December 19, 2026. Its downloaded code, inspected as text only, contains destination identifier **`G-PS9J90TF19`**, enhanced event-detection flags, and an automatic user-provided-data capability with email/phone/address detection enabled. This is evidence of a published configuration, not proof of data collection or reporting. The site keeps advertising-user-data consent denied and never explicitly supplies user data, but automatic detection should also be disabled in Google’s own settings for this public marketing integration. That account setting is not controlled by a static source deployment. The scoped check is recorded in `GOOGLE_CONTAINER_PUBLIC_CHECK_2026-12-19.json`; the container was not executed during development tests.

For the owner’s Google workspace:

1. Open the supplied container in Google Tag Manager and verify that its published Google Analytics destination belongs to the intended ReadyPackets GA4 web stream for `https://www.readypackets.com/`. If no destination exists, configure the Google tag with the actual Tag ID from that property.
2. Use the Google-recommended Initialization trigger for the destination, with **additional consent required for `analytics_storage`**. Review every other container tag; remove or block tags that lack consent checks, especially custom HTML or advertising tags. Keep this container restricted to reviewed public website measurement.
3. If introducing a container-side consent template, use Google’s `setDefaultConsentState` / `updateConsentState` APIs and ensure it does not override the site's denied defaults or ignore withdrawal. Google recommends those APIs for GTM templates. This site instead uses the documented on-page gtag consent alternative, with the entire container blocked until an affirmative choice and a fresh document on withdrawal. Avoid firing arbitrary measurement events concurrently with consent updates.
4. In **Google tag settings → Allow user-provided data capabilities**, disable automatic user-provided-data detection/collection (including email, phone, and address) for this marketing integration. Review enhanced measurement, URL/query collection, outbound-link URLs, masking, Google signals, linked ad products, retention, region, access roles, export/deletion controls, and applicable terms. The site sets query/fragment-free Google page-location/referrer parameters, but a container tag can override them or inspect the page directly. Do not enable collection of sensitive URL parameters, form inputs, authenticated information, or portal identifiers.
5. Preview the deployed site with Google Tag Assistant. Test fresh, essential-only, Analytics-only, advertising-only, repeat visits, and withdrawal. Confirm one destination/page view per page, no duplicate tags, and no provider request before consent. Preview may require a separately reviewed CSP change; do not broadly relax production CSP.
6. Confirm expected events in the intended GA4 Realtime/DebugView, then verify ordinary reporting after processing. A successful static build or a successful container download is not proof of Analytics reporting.

## Data minimization and security

The website has no contact form, portal API connection, shared portal session cookie, or cross-site identity handoff. It does not send custom emails, account/order/file/payment identifiers, document names, messages, or authenticated portal identifiers to Google or Clarity. Providers may still process permitted browser/device/network information and configured website interactions.

Apache/LiteSpeed CSP adds only the Google Tag Manager script origin and Google Analytics collection/image origins needed by this integration. It retains `script-src 'self'` with explicit provider allowlists, no `unsafe-inline`, no `unsafe-eval`, no wildcard global origin, and the existing frame/object restrictions. Custom HTML tags, extra integrations, advertising services, or debug tools may be blocked intentionally. Review a precise additional origin before adding it. Hosts that ignore `.htaccess` need equivalent headers configured in their hosting/CDN layer.

Never commit provider management/API tokens, portal settings, passwords, private keys, customer data, or service credentials. Public GTM/Clarity identifiers are not secrets. See [Advertising and Consent Operations](ADVERTISING_AND_CONSENT_OPERATIONS.md) before enabling advertising; the site's dialog is not a Google-certified CMP/TCF implementation.

## Validation

`npm run validate` checks every normal page and 404 for a single versioned first-party Google head bootstrap, matching container ID, usable consent controls, and no unconditional Google loader/iframe. It also runs `scripts/test-google-analytics.mjs`, which exercises consent/default ordering, old/expired/corrupt records, duplicate prevention, advertising denial, withdrawal, cross-tab changes, and blocked storage without contacting Google.

`scripts/test-browser.py` is an optional development-only Chromium/Playwright regression runner. It serves the static artifact with the actual CSP and mocks all external provider responses. Playwright is not a website runtime/build dependency. Mocked tests demonstrate website loading/privacy behavior, not actual Google Analytics processing.

## Explicit tutorial playback — December 27, 2026

The Tutorials page loads no YouTube iframe, SDK, preconnect or remote thumbnail until the viewer chooses **Play here**. That choice loads only the selected privacy-enhanced player and requests playback; it never grants Analytics or Advertising consent or writes a new persistent video preference. Existing analytics preferences retain their independent meaning. **Close video** removes the iframe browsing context, and activating another video unloads the previous player. An already-sent provider request is not reversed or deleted. Permanent native **Watch on YouTube** links work even without JavaScript or when the player is blocked.

The public notice and tutorial introduction explain provider connection/viewing processing before activation. Privacy-enhanced mode does not promise anonymous, cookie-free or processing-free playback. The iframe sends the origin-only referrer required by YouTube. Browser autoplay restrictions, video embedding settings, age/region restrictions, caption availability and provider failures remain outside the site's guarantee. Deterministic tests mock the child frame; actual public player observations are recorded separately and do not execute the website's optional analytics providers.

Official behavior sources checked December 27: [YouTube embedding/privacy-enhanced mode and required HTTP Referer](https://support.google.com/youtube/answer/171780?hl=en), [player parameters and minimum viewport](https://developers.google.com/youtube/player_parameters), and [player errors 101/150/153](https://developers.google.com/youtube/iframe_api_reference). No provider account setting is changed by this update.

## Homepage Company Overview — December 28, 2026

The home page now uses the same player for the official 3:23 Company Overview video. The introduction appears immediately after the hero, uses a first-party preview and includes a disclosure before Play here. The persistent external watch link and Close video behavior are unchanged. No consent version, analytics identifier, frame origin, autoplay delegation or provider SDK changes. The privacy notice now covers both Home and Tutorials. Homepage tests record fresh, essential-only and Analytics-selected states separately, with provider responses mocked for deterministic control checks; actual public player observations remain separate.

## Sources verified December 19, 2026

- [Google: Install a web container](https://support.google.com/tagmanager/answer/14847097?hl=en) — current supplied snippet form and high-in-head placement.
- [Google: Set up consent mode](https://developers.google.com/tag-platform/security/guides/consent) — denied defaults, consent v2 types, updates/withdrawal, recommended GTM template APIs, and documented on-page alternative.
- [Google: Set up Google Analytics in Tag Manager](https://support.google.com/tagmanager/answer/9442095?hl=en) — Analytics destination, Tag ID, preview, and publishing.
- [Google: Configure Google tag settings](https://support.google.com/analytics/answer/12131703?hl=en) — automatic event detection and user-provided-data capabilities.
- [Google: Consent mode reference](https://support.google.com/tagmanager/answer/13802165?hl=en) — advertising-user-data denial and the distinction between denied storage and blocked tag loading.

## Compliance responsibility

These controls support consent-first operation; they do not certify ADA, GDPR, ePrivacy, CPRA, or other legal compliance. ReadyPackets remains responsible for legal/privacy review, final notices, lawful basis, vendor terms, retention, rights requests, transfer safeguards, provider configuration, and deployed acceptance testing. The System/Light/Dark preference remains local-only and independent of analytics consent.
