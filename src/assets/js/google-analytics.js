/* ReadyPackets Google Tag Manager bootstrap. Self-hosted; no build/runtime dependency. */
(() => {
  "use strict";
  if (window.READYPACKETS_PRIVACY) return;

  const VERSION = 3;
  const KEY = "rp_website_consent_v3";
  const DENIAL_KEY = "rp_website_consent_denied_v3";
  const MAX_AGE_MS = 365 * 24 * 60 * 60 * 1000;
  const containerId = document.currentScript?.dataset.googleContainer || "";
  let googleLoaded = false;
  let currentConsent = null;

  function validConsent(value) {
    const timestamp = Date.parse(value?.updatedAt);
    return value?.version === VERSION && typeof value.analytics === "boolean"
      && typeof value.advertising === "boolean" && Number.isFinite(timestamp)
      && timestamp <= Date.now() && Date.now() - timestamp < MAX_AGE_MS;
  }

  function readConsent() {
    try {
      // A denial-only cookie can block a stale grant, but can never grant consent.
      if (document.cookie.split(";").some((cookie) => cookie.trim() === `${DENIAL_KEY}=1`)) return null;
      const parsed = JSON.parse(localStorage.getItem(KEY) || "null");
      return validConsent(parsed) ? parsed : null;
    } catch {
      // Storage unavailable or corrupt: never infer permission from an old cookie.
      return null;
    }
  }

  function writeConsent({ analytics, advertising }) {
    const consent = {
      version: VERSION,
      essential: true,
      analytics: Boolean(analytics),
      advertising: Boolean(advertising),
      updatedAt: new Date().toISOString(),
    };
    try {
      localStorage.setItem(KEY, JSON.stringify(consent));
      document.cookie = `${KEY}=${encodeURIComponent(JSON.stringify(consent))}; Max-Age=31536000; Path=/; SameSite=Lax; Secure`;
      document.cookie = `${DENIAL_KEY}=; Max-Age=0; Path=/; SameSite=Lax; Secure`;
    } catch {
      // A storage failure must not prevent an immediate choice or withdrawal.
      // Remove an old readable grant (e.g. quota-exceeded writes). If deletion
      // fails too, retain a denial-only marker across the withdrawal reload.
      try { localStorage.removeItem(KEY); } catch { /* Browser may deny deletion. */ }
      document.cookie = `${DENIAL_KEY}=1; Max-Age=31536000; Path=/; SameSite=Lax; Secure`;
    }
    return consent;
  }

  function clearLegacyConsent() {
    for (const key of ["rp_website_consent_v1", "rp_website_consent_v2"]) {
      try {
        localStorage.removeItem(key);
        document.cookie = `${key}=; Max-Age=0; Path=/; SameSite=Lax; Secure`;
      } catch {
        // Old consent is never accepted, even if browser storage cannot be cleared.
      }
    }
  }

  // Initialize the supplied dataLayer/gtag API before any Google network activity.
  window.dataLayer = window.dataLayer || [];
  window.gtag = window.gtag || function gtag() { window.dataLayer.push(arguments); };
  window.gtag("consent", "default", {
    analytics_storage: "denied",
    ad_storage: "denied",
    ad_user_data: "denied",
    ad_personalization: "denied",
  });
  window.gtag("set", "ads_data_redaction", true);
  window.gtag("set", "url_passthrough", false);

  function publicPageUrl(value) {
    try {
      const url = new URL(value, window.location.origin);
      return `${url.origin}${url.pathname}`;
    } catch {
      return "";
    }
  }

  function applyGoogleConsent(consent) {
    const granted = consent?.analytics === true;
    window.gtag("consent", "update", {
      analytics_storage: granted ? "granted" : "denied",
      // The supplied container is for Analytics, not personalized Google advertising.
      ad_storage: "denied",
      ad_user_data: "denied",
      ad_personalization: "denied",
    });
    currentConsent = consent;
    if (!granted) {
      if (googleLoaded) {
        document.getElementById("rp-google-tag-manager")?.remove();
        // Removing a loaded tag cannot unload its code. A fresh document ends the
        // existing provider runtime and re-enters the essential-only loading gate.
        window.location.reload();
      }
      return;
    }
    if (googleLoaded || !/^GTM-[A-Z0-9]{4,20}$/.test(containerId)) return;
    googleLoaded = true;
    window.gtag("set", {
      page_location: publicPageUrl(window.location.href),
      page_referrer: document.referrer ? publicPageUrl(document.referrer) : "",
      allow_google_signals: false,
      allow_ad_personalization_signals: false,
    });
    // The owner's current Google installation snippet, with its external load
    // gated by affirmative consent and its initializer ordered before the load.
    window.gtag("js", new Date());
    const script = document.createElement("script");
    script.id = "rp-google-tag-manager";
    script.async = true;
    script.src = `https://www.googletagmanager.com/gtm.js?id=${encodeURIComponent(containerId)}`;
    script.referrerPolicy = "strict-origin-when-cross-origin";
    document.head.append(script);
  }

  window.READYPACKETS_PRIVACY = Object.freeze({
    version: VERSION,
    key: KEY,
    readConsent,
    writeConsent,
    clearLegacyConsent,
    applyGoogleConsent,
  });
  clearLegacyConsent();
  applyGoogleConsent(readConsent());

  // Honor withdrawal in another tab without trusting arbitrary event payloads.
  window.addEventListener("storage", (event) => {
    if (event.key !== KEY && event.key !== null) return;
    const consent = readConsent();
    if ((currentConsent?.analytics && !consent?.analytics)
      || (currentConsent?.advertising && !consent?.advertising)) {
      window.location.reload();
    }
  });
})();
