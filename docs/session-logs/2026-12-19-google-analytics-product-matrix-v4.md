# Marketing website session — Google Analytics and Product Matrix v4.0

**Date:** December 19, 2026  
**Correlation ID:** `rp-marketing-20261219-gtm-matrix-v4`  
**Repository:** `readypackets/ReadyPackets-Marketing-Site`  
**Starting source:** `main` at `8a3c6b032cd5ad2e04edfe4750b3a2c197044ff0`

## User prompt, verbatim

> 1. Add Google Analytics capabilities to the marketing site. Add this code below to each page according to the screenshot.
> 2. Update the Products on the site based on the product matrix 4.0 document
>
> Code Below:

```html
<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-KBV88BVM"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
</script>
```

The attached files were `ProductMatrix(v4.0).docx` and the Google installation screenshot. The standing instructions require an independent self-hosted site, only approved updated branding, no platform runtime/authentication dependencies, responsive and accessible interfaces, security-conscious SDLC, GitHub publication, and session/application-context records. This request does not authorize unrelated portal/server migration work.

## Assistant responses during work

1. “I’ll compare Product Matrix v4.0 with the current catalogue and review the site’s analytics setup. Then I’ll update and test the marketing code, preserve its consent controls, and publish the changes to GitHub.”
2. “I’m continuing the source review. Google’s current documentation matches your supplied snippet; I’ll keep it consent-controlled so it doesn’t bypass the site’s existing cookie preferences, and check every product tier against v4.0.”
3. “The matrix changes three deliverables: the Idea & IP viability snapshot and two Operating Design offerings. I’m also adding the matrix’s offering descriptions to expandable details. Prices and the explicitly unlisted Packet 8 will stay off the public site; adding Google will require a fresh Analytics choice from returning visitors.”
4. “All 19 tiers are now reconciled with v4.0, including 115 offering descriptions. The supplied Google container also returns published code containing a GA4 identifier. I’m testing consent, withdrawal, all-page coverage, and mobile reflow now; Analytics reporting will still need confirmation in your Google property.”
5. “The browser tests passed across all pages and five screen widths. Review caught a withdrawal edge case where a failed storage write could leave an old consent grant behind; I’m fixing that before publishing. I also found automatic user-data collection enabled in the Google container and will document the Google-side setting to review.”

## Source review and authorization

Cloned and inspected the existing correct marketing repository; the older similarly named repository was not edited. Confirmed GitHub access and the existing `main` workflows that validate and publish the static `hostinger-static` branch. No replatforming, scaffold, framework, dependency installation, portal code, or authentication change was introduced.

Read all 17 pages of the supplied matrix by extracting Word XML paragraphs and bullet levels. The source hash is `caf0648cd2412d01a50f76e7c9c5c3fc6374f4c9a339e716fd19041ad01da05c`. The public catalogue remains seven groups and 19 tiers. The matrix explicitly labels the reserve offering unlisted and the appendix internal. The established public price-free policy is preserved; the full untracked extraction was replaced with a scoped public transcription before GitHub publication.

Google's current official installation guide matches the supplied snippet. The supplied `GTM-...` identifier is a container, not a measurement ID. The public container URL returned HTTP 200; its code contains destination `G-PS9J90TF19` and automatic user-provided-data detection flags. The code was inspected as text, not executed. No Google account settings or reports were accessed or changed. The operator guide recommends disabling that automatic collection in Google tag settings and verifying the intended GA4 destination/Realtime reports.

## Implemented results

**Analytics:** One locally hosted Google bootstrap at the top of every page head, including 404, reproduces the supplied dataLayer/gtag initializer and async container load after consent. It sets denied defaults first and creates no Google request on fresh, essential-only, advertising-only, invalid, expired, or old-consent visits. Preference version 3 invalidates prior provider consent. Google advertising consent types stay denied. Withdrawal updates consent and reloads an already-loaded Google runtime. The strict CSP retains no inline/eval exemption. Existing Clarity, optional PostHog, disabled advertising, theme, approved logos and portal-root entry links are preserved.

**Products:** All 19 tier names/outcomes/timelines/inheritance and 115 offering names/descriptions were reconciled. The three replacements are Friction & Viability Snapshot, Operational Ownership & Handoff Matrix, and Operational Resilience & Exception-Response Playbook. The bundle uses The Premium Vault. Every source description is inspectable with native details/summary; the outer-only accordion selector keeps offering details independent. Exact public exclusions and normalizations are in `docs/PACKET_OFFERING_RECONCILIATION_2026-12-19.md`.

**404 and privacy:** Shared consent markup and first-party scripts cover the custom 404. Root-relative assets work at nested missing URLs. A permanent Cookie preferences control lets visitors reopen preferences after an essential-only choice. Public privacy/FAQ copy, provider operations, security headers, README, hosting checklist and application context now reflect Google and v4.0 accurately.

## Defects found and resolved before publication

The first browser run exposed that the 404 preference opener was inside a hidden banner after saved consent. Added the permanent button and reran the entire browser suite successfully.

Independent focused review reproduced a medium privacy defect: when an old consent record remained readable but writes failed, withdrawal could reload and reaccept the old grant. Failed writes now remove the old record and set a denial-only cookie that blocks stale grants if deletion also fails. Added explicit tests for readable old grants plus failed writes/deletions. This cookie never grants consent. Ordinary blocked-storage choices do not crash the website.

## Validation and scope limits

Static build/package and validation passed: **10 normal pages plus custom 404**, **35 required artifacts**, full catalogue counts, source-based descriptions, SEO/branding/portal boundaries, one Google bootstrap per page, strict CSP and no unconditional provider tags. Dependency-free Google tests cover default ordering, consent invalidation, duplicates, advertising denial, sanitized location/referrer settings, withdrawal, blocked storage and cross-tab revocation; strengthened stale-grant regressions are included.

Chromium tests serve the artifact with its actual CSP and intercept/mock every provider response. They cover initial/essential/advertising/Analytics choices, revocation/reload, old consent, keyboard nested disclosures, one-open-packet behavior, light/dark mode, custom 404 and every page's returning-consent Google load. Reflow is checked on all 11 pages at 320, 390, 768, 1024 and 1440 CSS pixels. No provider telemetry is sent by these tests. Browser evidence is `docs/BROWSER_VALIDATION_2026-12-19.json`.

ZIP structure/integrity checks passed: 11 HTML pages with Google coverage, approved assets only, no source/docs/context/Git contents in the hosted artifact. JavaScript syntax and `git diff --check` passed. Source review found no other concrete blocker within this change scope.

A successful build, mocked browser test, public container download or GitHub deploy-branch publication does not prove live Hostinger deployment, Google property ownership, production tag behavior or GA4 reporting. Those remaining provider/hosting acceptance checks are documented. No portal/VPS/SSH/customer data, credentials, DNS/TLS, or Google account setting was changed.

## Publication record

Source commit, workflow outcomes and final release hash will be appended after the final validated publication. The complete session record and application context are included in the same marketing repository, not the separate portal repository.

### Final local acceptance

Completed 2026-12-19T20:45:01.084015+00:00: `npm run package` passed, including **12 dependency-free Google consent scenarios** and **10 normal pages / 35 required artifacts**. The complete Chromium suite passed **16 scenarios**, including the failed-write/deletion withdrawal reproduction, all 11 pages, five screen widths, keyboard disclosures, actual CSP and no JavaScript/CSP errors. All external provider traffic was mocked. The test cookie model was corrected to preserve independent browser cookies rather than overwrite the entire cookie string; the strengthened regressions then passed.

The final archive passes ZIP integrity and public-only membership checks. SHA-256: `c32ed4b20d1fb16645d3e0998131283899006685b0bd391bc7e3be4d6ca1bbb0`. Source syntax, whitespace and changed-file high-confidence credential checks passed. The final source/docs publication and workflows follow.

6. “The final checks passed: 12 consent regressions and 16 browser scenarios, including all 11 pages at five screen widths. I’m publishing the code, application context, and session records to the marketing repository, then checking both GitHub workflows.”
