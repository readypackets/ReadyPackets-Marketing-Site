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

`ErrorDocument 404 /404.html` serves the custom not-found page, which uses root-relative assets and the same consent controls/Google bootstrap as other pages. Verify a nested nonexistent URL returns HTTP 404 and that its permanent Cookie preferences control remains usable after a saved essential-only choice.

## Host compatibility

- **Hostinger / Bluehost Apache or LiteSpeed:** upload `.htaccess` at the `public_html` root and verify it takes effect.
- **A host that ignores `.htaccess`:** configure the same rules in the host’s response-header panel, CDN, or web-server configuration. Do not weaken the policy by adding `unsafe-inline` or a wildcard script source.
- **Cloudflare:** retain Cloudflare as DNS/edge protection where used; implement canonical redirects and headers consistently in one layer to avoid duplicates.

The rules intentionally do not implement a portal proxy, cross-origin session sharing, or public API endpoint. Keep the portal at `my.readypackets.com` and/or `portal.readypackets.com` as a separate application boundary.
