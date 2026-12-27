# Static Hosting Security Headers

The site includes an Apache/LiteSpeed `.htaccess` file in the deployment artifact. It configures a strict static-site baseline without inline script/style allowances, permissive CORS, portal credentials, or server-side application routing.

## Required production checks

After upload, verify headers from an external network:

```bash
curl -fsSI https://www.readypackets.com/
```

Confirm `Content-Security-Policy`, `X-Content-Type-Options`, `Referrer-Policy`, `Permissions-Policy`, `X-Frame-Options`, and a single `Strict-Transport-Security` header. Confirm that the canonical public hostname resolves over HTTPS and that the marketing host does **not** set portal cookies.

## Optional provider allowlist

The CSP allows the Google Tag Manager script at `https://www.googletagmanager.com` and Google Analytics collection/image origins, in addition to the existing Microsoft Clarity/PostHog and disabled-by-default advertising allowlists. These permissions do not load a provider. The first-party `google-analytics.js` blocks Google until fresh Analytics consent; `site.js` retains the corresponding analytics/advertising gates. Neither inline executable code nor `unsafe-eval` is allowed. Extra container integrations or preview tools need separate precise review, not a broad wildcard exemption. See [Analytics and Privacy](ANALYTICS_AND_PRIVACY.md) and [Advertising, Sponsorship, and Consent Operations](ADVERTISING_AND_CONSENT_OPERATIONS.md).

The Tutorials follow-up permits `https://www.youtube-nocookie.com` in `frame-src` only for explicitly activated privacy-enhanced video players. No YouTube host is added to parent script/image/connect sources. `Permissions-Policy` allows autoplay only for that exact child-frame origin; camera, microphone, geolocation and other existing denials remain. The iframe delegates only autoplay, encrypted media, fullscreen and picture-in-picture, and uses a cross-origin sandbox permitting scripts, same-origin provider functionality and presentation—not top navigation, forms or popups. Direct external watch links provide the separate fallback.

Keep `X-Frame-Options: DENY` and CSP `frame-ancestors 'none'`: these protect the marketing page from being framed and do not prohibit its child players. Keep `Referrer-Policy: strict-origin-when-cross-origin` on both the response and iframe so YouTube receives the origin-only HTTP Referer required for playback, without page query strings/fragments. Do not replace it with `no-referrer`, or add a blanket wildcard/inline exception to work around player errors. Test the actual public response; a host/CDN overriding the origin policy can still block playback.

`ErrorDocument 404 /404.html` serves the custom not-found page, which uses root-relative assets and the same consent controls/Google bootstrap as other pages. Verify a nested nonexistent URL returns HTTP 404 and that its permanent Cookie preferences control remains usable after a saved essential-only choice.

## Host compatibility

- **Hostinger / Bluehost Apache or LiteSpeed:** upload `.htaccess` at the `public_html` root and verify it takes effect.
- **A host that ignores `.htaccess`:** configure the same rules in the host’s response-header panel, CDN, or web-server configuration. Do not weaken the policy by adding `unsafe-inline` or a wildcard script source.
- **Cloudflare:** retain Cloudflare as DNS/edge protection where used; implement canonical redirects and headers consistently in one layer to avoid duplicates.

The rules intentionally do not implement a portal proxy, cross-origin session sharing, or public API endpoint. Keep the portal at `my.readypackets.com` and/or `portal.readypackets.com` as a separate application boundary.
