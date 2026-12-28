import assert from "node:assert/strict";
import { access, readFile, readdir, stat } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import path from "node:path";
import { pages, site } from "./site-data.mjs";
import { packetGroups } from "./packet-catalogue.mjs";
import { tutorialVideos, packetTutorial, videoUrl } from "./tutorial-videos.mjs";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const dist = path.join(root, "dist");

function relativeLuminance(hex) {
  const channels = hex.match(/[a-f\d]{2}/gi)?.map((value) => Number.parseInt(value, 16) / 255);
  assert.equal(channels?.length, 3, `Expected a six-digit hex color: ${hex}`);
  const [red, green, blue] = channels.map((value) => value <= 0.03928 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4);
  return red * 0.2126 + green * 0.7152 + blue * 0.0722;
}

function contrastRatio(foreground, background) {
  const [first, second] = [relativeLuminance(foreground), relativeLuminance(background)].sort((a, b) => b - a);
  return (first + 0.05) / (second + 0.05);
}

const required = [
  ".htaccess", "404.html", "robots.txt", "sitemap.xml", "llms.txt", "ai.txt", "humans.txt", "site.webmanifest", ".well-known/security.txt",
  "assets/css/site.css", "assets/js/site.js", "assets/js/theme.js", "assets/js/site-config.js", "assets/js/google-analytics.js",
  "assets/brand/readypackets-approved-header-icon-light.png", "assets/brand/readypackets-approved-header-icon-dark.png",
  "assets/brand/readypackets-approved-header-wordmark-light.png", "assets/brand/readypackets-approved-header-wordmark-dark.png",
  "assets/brand/readypackets-approved-header-rule-light.png", "assets/brand/readypackets-approved-header-rule-dark.png",
  "assets/brand/readypackets-approved-header-tagline-light.png", "assets/brand/readypackets-approved-header-tagline-dark.png",
  "assets/brand/readypackets-approved-icon-light-192.png", "assets/brand/readypackets-approved-icon-light-512.png", "favicon.ico",
  ...Object.keys(pages),
];
for (const item of required) await access(path.join(dist, item));

const approvedBrandFiles = new Set([
  "readypackets-approved-header-icon-light.png",
  "readypackets-approved-header-icon-dark.png",
  "readypackets-approved-header-wordmark-light.png",
  "readypackets-approved-header-wordmark-dark.png",
  "readypackets-approved-header-rule-light.png",
  "readypackets-approved-header-rule-dark.png",
  "readypackets-approved-header-tagline-light.png",
  "readypackets-approved-header-tagline-dark.png",
  "readypackets-approved-icon-light-192.png",
  "readypackets-approved-icon-light-512.png",
]);
const deployedBrandFiles = await readdir(path.join(dist, "assets", "brand"));
assert.deepEqual(new Set(deployedBrandFiles), approvedBrandFiles, "Only explicitly approved ReadyPackets artwork may be deployed");

const publicFiles = await readdir(dist);
assert.ok(publicFiles.length > 8, "Expected built static-site artifacts");
const hostingerManifest = JSON.parse(await readFile(path.join(root, "deploy", "hostinger-static-package.json"), "utf8"));
assert.equal(hostingerManifest.private, true, "Hostinger build manifest must not be publishable");
assert.equal(hostingerManifest.scripts?.build, "node -e \"console.log('ReadyPackets prebuilt static site: no source build required.')\"");
assert.ok(!("dependencies" in hostingerManifest), "Hostinger build manifest must not add runtime dependencies");
assert.ok(!("devDependencies" in hostingerManifest), "Hostinger build manifest must not add build dependencies");
const sourceJs = await readFile(path.join(dist, "assets/js/site.js"), "utf8");
const themeJs = await readFile(path.join(dist, "assets/js/theme.js"), "utf8");
const googleJs = await readFile(path.join(dist, "assets/js/google-analytics.js"), "utf8");
assert.match(googleJs, /rp_website_consent_v3/);
assert.match(sourceJs, /READYPACKETS_PRIVACY/);
assert.match(sourceJs, /PRIVACY\.applyGoogleConsent\(consent\)/);
assert.match(googleJs, /if \(!granted\)/);
assert.match(googleJs, /window\.location\.reload\(\)/);
assert.match(sourceJs, /consentv2/);
assert.match(sourceJs, /function loadClarity\(projectId\)/);
assert.match(sourceJs, /if \(!consent\?\.analytics\) \{[\s\S]*?return;[\s\S]*?\}[\s\S]*?loadClarity\(safeConfig\(analytics\.clarityProjectId\)\)/);
assert.match(sourceJs, /autocapture: false/);
assert.match(sourceJs, /disable_session_recording: true/);
assert.ok(!sourceJs.includes("unsafe-inline"));
assert.match(themeJs, /rp_website_theme_v1/);
assert.match(themeJs, /\["system", "light", "dark"\]/);
assert.match(themeJs, /prefers-color-scheme: dark/);
assert.match(themeJs, /configureThemeControl/);
assert.match(themeJs, /data-theme-toggle/);
assert.match(themeJs, /nextPreference/);
assert.match(sourceJs, /configurePacketExplorers/);
assert.match(sourceJs, /closeOtherPackets/);
assert.match(sourceJs, /otherDisclosure !== disclosure && otherDisclosure\.open/);
assert.match(sourceJs, /applyAdvertising/);
assert.match(sourceJs, /adsensePublisherId/);
assert.match(sourceJs, /advertising-preference/);
assert.match(sourceJs, /data-ad-placement/);
assert.match(sourceJs, /\[data-packet-card\] > \.packet-card__details/);
assert.ok(!/https?:\/\//i.test(themeJs), "Theme preference loader must not contact an external origin");

for (const [file, page] of Object.entries(pages)) {
  const html = await readFile(path.join(dist, file), "utf8");
  assert.match(html, /<main id="main-content">/);
  assert.match(html, /<a class="skip-link" href="#main-content">/);
  assert.match(html, /<meta name="description" content="[^"]+">/);
  assert.match(html, /<meta name="color-scheme" content="light dark">/);
  assert.match(html, /<link rel="canonical" href="https:\/\/www\.readypackets\.com\//);
  assert.match(html, /<meta name="robots" content="index,follow/);
  assert.match(html, /<script type="application\/ld\+json">/);
  assert.match(html, /data-consent-open/);
  assert.match(html, /advertising-preference/);
  assert.match(html, /data-theme-toggle/);
  assert.match(html, /data-theme-state="system"/);
  assert.match(html, /data-theme-icon="system"/);
  assert.match(html, /<script src="\/assets\/js\/theme\.js\?v=[a-f0-9]{12}"><\/script>[\s\S]*<link rel="stylesheet" href="\/assets\/css\/site\.css\?v=[a-f0-9]{12}">/);
  assert.match(html, /data-portal-link/);
  assert.ok(!html.includes(`${site.portalUrl}/register`), `${file} must route public portal entry links to the portal root`);
  assert.ok(!/\sstyle\s*=/i.test(html), `${file} contains an inline style that strict CSP would block`);
  assert.ok(!html.includes("__PORTAL_ORIGIN__"), `${file} contains an unresolved portal placeholder`);
  assert.ok(!html.includes("localhost"), `${file} contains a localhost reference`);
  assert.ok(!html.includes("Manus"), `${file} contains a prohibited platform reference`);
  assert.ok(!html.includes("https://www.clarity.ms/tag/"), `${file} must not embed Microsoft Clarity before visitor consent`);
  assert.ok(!/readypackets-(?:full-lockup-square|document-flow|mark-(?:light|dark))/i.test(html), `${file} contains retired ReadyPackets artwork`);
  assert.ok(html.includes(page.title), `${file} must contain its title`);

  for (const match of html.matchAll(/<(?:a|link|img|script)\b[^>]*?\s(?:href|src)="([^"]+)"[^>]*>/g)) {
    const reference = match[1];
    if (/^(?:https?:|mailto:|#|data:)/i.test(reference)) continue;
    const localReference = reference.split(/[?#]/, 1)[0];
    const target = localReference.startsWith("/")
      ? path.resolve(dist, `.${localReference}`)
      : path.resolve(path.dirname(path.join(dist, file)), localReference);
    assert.ok(target === dist || target.startsWith(`${dist}${path.sep}`), `${file} points outside the static artifact: ${reference}`);
    await access(target);
  }
  for (const image of html.matchAll(/<img\b([^>]*)>/g)) {
    assert.match(image[1], /\salt="[^"]*"/, `${file} contains an image without alt text`);
  }
}

const homepage = await readFile(path.join(dist, "index.html"), "utf8");
assert.equal((homepage.match(/data-tutorial-video /g) || []).length, 1, "Homepage must contain one Company Overview player");
assert.match(homepage, /data-video-id="8yhyoRTAix8" data-video-title="Company Overview"/);
assert.match(homepage, /id="company-overview" class="section section--soft" aria-labelledby="home-overview-title"/);
assert.match(homepage, /href="#company-overview">Watch Company Overview/);
assert.match(homepage, /id="home-overview-title">Company Overview<\/h2>/);
assert.match(homepage, /src="\/assets\/tutorials\/8yhyoRTAix8\.jpg"/);
assert.match(homepage, /href="https:\/\/www\.youtube\.com\/watch\?v=8yhyoRTAix8" target="_blank" rel="noopener noreferrer"/);
assert.match(homepage, /href="\/privacy\.html#embedded-videos"/);
assert.match(homepage, /playing a video does not turn on this website’s optional Analytics/);
assert.ok(homepage.indexOf('id="company-overview"') < homepage.indexOf('aria-labelledby="story-title"'), "Company introduction should appear directly after the hero");
assert.ok(!/<iframe|<video|<source/i.test(homepage), "Home must not preload an external player");
const homepageSchemas = [...homepage.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)].map((match) => JSON.parse(match[1]));
const homepageSchema = homepageSchemas.find((schema) => schema["@type"] === "WebPage");
assert.equal(homepageSchema.url, `${site.url}/`);
assert.equal(homepageSchema.hasPart["@id"], `${site.url}/#company-overview`);
assert.equal(homepageSchema.hasPart.about.url, videoUrl(tutorialVideos[0]));
assert.ok(!("uploadDate" in homepageSchema.hasPart.about), "Do not invent video upload metadata");

const robots = await readFile(path.join(dist, "robots.txt"), "utf8");
const sitemap = await readFile(path.join(dist, "sitemap.xml"), "utf8");
const llms = await readFile(path.join(dist, "llms.txt"), "utf8");
assert.match(robots, /Sitemap: https:\/\/www\.readypackets\.com\/sitemap\.xml/);
assert.match(sitemap, /https:\/\/www\.readypackets\.com\/solutions\.html/);
assert.match(sitemap, /https:\/\/www\.readypackets\.com\/terms\//);
assert.match(sitemap, /https:\/\/www\.readypackets\.com\/refunds\//);
assert.match(llms, /Primary portal: https:\/\/my\.readypackets\.com/);
assert.ok(sitemap.includes(`${site.url}/tutorials.html`));
assert.ok(llms.includes(`${site.url}/tutorials.html`));
assert.ok(!llms.includes("Manus"));

for (const logo of ["readypackets-approved-header-icon-light.png", "readypackets-approved-header-icon-dark.png", "readypackets-approved-header-wordmark-light.png", "readypackets-approved-header-wordmark-dark.png"]) {
  const info = await stat(path.join(dist, "assets/brand", logo));
  assert.ok(info.size > 20_000, `${logo} must be a substantial approved brand asset`);
}
for (const logo of ["readypackets-approved-icon-light-192.png", "readypackets-approved-icon-light-512.png"]) {
  const info = await stat(path.join(dist, "assets/brand", logo));
  assert.ok(info.size > 1_000, `${logo} must be a non-empty approved app icon`);
}
const indexHtml = await readFile(path.join(dist, "index.html"), "utf8");
assert.match(indexHtml, /brand--header-approved-lockup/);
assert.match(indexHtml, /readypackets-approved-header-icon-light\.png/);
assert.match(indexHtml, /readypackets-approved-header-icon-dark\.png/);
assert.match(indexHtml, /readypackets-approved-header-wordmark-light\.png/);
assert.match(indexHtml, /readypackets-approved-header-wordmark-dark\.png/);
assert.match(indexHtml, /readypackets-approved-header-rule-light\.png/);
assert.match(indexHtml, /readypackets-approved-header-rule-dark\.png/);
assert.match(indexHtml, /readypackets-approved-header-tagline-light\.png/);
assert.match(indexHtml, /readypackets-approved-header-tagline-dark\.png/);
assert.match(indexHtml, /\/assets\/css\/site\.css\?v=[a-f0-9]{12}/);
assert.match(indexHtml, /\/assets\/brand\/readypackets-approved-header-icon-dark\.png\?v=[a-f0-9]{12}/);
assert.match(indexHtml, /\/assets\/brand\/readypackets-approved-header-tagline-light\.png\?v=[a-f0-9]{12}/);
assert.match(indexHtml, new RegExp(`<a class="button button--portal" href="${site.portalUrl}" data-portal-link>My Portal`));
assert.match(indexHtml, /readypackets-approved-icon-light-192\.png/);
assert.match(indexHtml, /readypackets-approved-header-icon-light\.png/);
assert.match(indexHtml, /readypackets-approved-header-icon-dark\.png/);
assert.match(indexHtml, /readypackets-approved-header-wordmark-dark\.png/);
assert.ok(!/readypackets-(?:full-lockup-square|document-flow|mark-(?:light|dark))/i.test(indexHtml), "Homepage must not use retired artwork");

assert.equal(packetGroups.length, 7);
assert.equal(packetGroups.reduce((count, group) => count + group.tiers.length, 0), 19);
const offeringCount = packetGroups.flatMap((group) => group.tiers).reduce((count, tier) => count + tier.features.length, 0);
assert.equal(offeringCount, 115, "Product Matrix v4.0 has 115 public offering descriptions");
for (const group of packetGroups) for (const tier of group.tiers) for (const feature of tier.features) {
  assert.ok(typeof feature.name === "string" && feature.name.trim(), "Every v4 offering must have a source heading");
  assert.ok(typeof feature.description === "string" && feature.description.trim(), "Every v4 offering must have a source description");
}

for (const file of ["index.html", "solutions.html"]) {
  const html = await readFile(path.join(dist, file), "utf8");
  assert.equal((html.match(/data-packet-card/g) || []).length, 7, `${file} must render all seven approved packet groups`);
  assert.equal((html.match(/packet-tier-comparison/g) || []).length, 7, `${file} must render an accessible comparison region for every packet group`);
  assert.equal((html.match(/Included offerings/g) || []).length, 19, `${file} must render every approved tier`);
  assert.ok(!html.includes("Capital" + " &amp; Valuation Services"), `${file} must not render an excluded offering`);
  assert.match(html, /The All-In \(Master Bundle\)/);
  assert.match(html, /Everything in Basic, plus:/);
  assert.match(html, /Everything in Standard, plus:/);
  assert.ok(!/\$\s*\d/.test(html), `${file} must not display a packet price`);
  assert.equal((html.match(/class="packet-offering"/g) || []).length, offeringCount, `${file} must include a description disclosure for every offering`);
  assert.match(html, /Friction &amp; Viability Snapshot/);
  assert.match(html, /Operational Ownership &amp; Handoff Matrix/);
  assert.match(html, /Operational Resilience &amp; Exception-Response Playbook/);
  assert.ok(!/Basic Friction Analysis|One-Hour Operational Implementation Call|Two-Hour Senior Architect Strategy Session/.test(html), `${file} contains a superseded v3 offering`);
  assert.ok(!/15%|2027 Pricing|NeuralNudge|Strategic Reserve/.test(html), `${file} contains non-public matrix material`);
}

for (const [file, placement] of [["index.html", "home-inline"], ["solutions.html", "solutions-inline"]]) {
  const html = await readFile(path.join(dist, file), "utf8");
  assert.match(html, new RegExp(`data-ad-placement="${placement}"`));
  assert.match(html, /class="ad-placement__label">Advertisement<\/span>/);
  assert.match(html, /data-ad-content/);
  assert.ok(!html.includes("adsbygoogle"), `${file} must not embed an advertising unit before configuration and consent`);
}

for (const [file, heading] of [["terms/index.html", "Terms of Use"], ["refunds/index.html", "Refund Policy"]]) {
  const html = await readFile(path.join(dist, file), "utf8");
  assert.match(html, new RegExp(`<p class="eyebrow">${heading}</p>`));
  assert.match(html, new RegExp(`https://www\\.readypackets\\.com/${file.replace("index.html", "")}`));
  assert.ok(!new RegExp("mark" + "eting\\s+(?:site|website)", "i").test(html), `${file} must refer to the ReadyPackets website`);
}

const contactHtml = await readFile(path.join(dist, "contact.html"), "utf8");
assert.match(contactHtml, /<section id="business-address" class="section section--soft">/);
assert.match(contactHtml, /<h2>Business address<\/h2>/);
assert.match(contactHtml, /7404 Executive Pl<br>Lanham, MD 20706<br>United States/);
assert.match(contactHtml, /not a walk-in location and is not monitored for customer correspondence/);
assert.ok(!contactHtml.includes("Visit or write"), "Contact page must not invite physical visits or mail correspondence");

const config = await readFile(path.join(dist, "assets/js/site-config.js"), "utf8");
assert.match(config, /clarityProjectId: "z1tfowyskv"/);
assert.match(config, /posthogProjectKey: ""/);
assert.ok(config.includes(`siteUrl: "${site.url}"`), "Public config canonical site URL must match rendered metadata");
assert.ok(config.includes(`portalUrl: "${site.portalUrl}"`), "Public config primary portal URL must match rendered portal links");
assert.ok(config.includes(`alternatePortalUrl: "${site.alternatePortalUrl}"`), "Public config alternate portal URL must match rendered portal links");
assert.match(config, /adsensePublisherId: ""/);
assert.match(config, /"home-inline": ""/);
assert.match(config, /"solutions-inline": ""/);
assert.ok(!/^\s*(?:[A-Za-z0-9_]*secret|password|privateKey|apiSecret)\s*:/im.test(config), "Public config must not contain a secret setting");
const headers = await readFile(path.join(dist, ".htaccess"), "utf8");
assert.ok(!headers.includes("unsafe-inline"));
assert.match(headers, /Content-Security-Policy/);
assert.match(headers, /!\^\(\?:www\|go\)\\\.readypackets\\\.com\$/);
assert.match(headers, /SetEnvIfNoCase Host "\^go\\\.readypackets\\\.com/);
assert.match(headers, /X-Robots-Tag "noindex, nofollow, noarchive" env=rp_staging_host/);
assert.match(headers, /pagead2\.googlesyndication\.com/);
assert.match(headers, /googleads\.g\.doubleclick\.net/);
assert.match(headers, /https:\/\/www\.googletagmanager\.com/);
assert.match(headers, /https:\/\/\*\.google-analytics\.com/);
assert.match(headers, /ErrorDocument 404 \/404\.html/);
const stylesheet = await readFile(path.join(dist, "assets/css/site.css"), "utf8");
assert.match(stylesheet, /:root\[data-theme="dark"\]/);
assert.match(stylesheet, /@media \(prefers-color-scheme: dark\)/);
assert.match(stylesheet, /\.theme-toggle/);
assert.match(stylesheet, /\.nav \.button--portal[^}]*border: 2px solid #0f5f55[^}]*background: #0f5f55[^}]*color: #fff/);
assert.match(stylesheet, /:root\[data-theme="dark"\] \.nav \.button--portal[^}]*border-color: #8ef4e6[^}]*background: #8ef4e6[^}]*color: #082a2e/);
assert.match(stylesheet, /:root:not\(\[data-theme\]\) \.nav \.button--portal[^}]*background: #8ef4e6[^}]*color: #082a2e/);
assert.ok(contrastRatio("#ffffff", "#0f5f55") >= 4.5, "Light-theme portal CTA must meet WCAG AA text contrast");
assert.ok(contrastRatio("#082a2e", "#8ef4e6") >= 4.5, "Dark-theme portal CTA must meet WCAG AA text contrast");
assert.match(stylesheet, /\.logo-lockup--square[^}]*aspect-ratio: 1 \/ 1[^}]*object-fit: contain/);
assert.match(stylesheet, /\.brand-header-lockup__tagline/);
assert.match(stylesheet, /\.packet-card\.is-open[^}]*grid-column: 1 \/ -1/);
assert.match(stylesheet, /\.packet-tier-comparison/);
assert.match(stylesheet, /\.ad-placement\[hidden\]/);
assert.match(stylesheet, /--glass-top: rgba\(255,255,255,\.96\)/);
assert.match(stylesheet, /--glass-button-ink: #0d1b2a/);
assert.match(stylesheet, /@supports \(\(backdrop-filter: blur\(1px\)\)/);
assert.match(stylesheet, /@media \(prefers-reduced-transparency: reduce\)/);
assert.match(stylesheet, /@media \(forced-colors: active\)/);
assert.match(stylesheet, /@media \(prefers-reduced-motion: reduce\)/);
assert.ok(!/@import|url\(https?:/i.test(stylesheet), "Glass finish must not add a remote stylesheet or asset dependency");
assert.match(stylesheet, /\.packet-card__details > summary:focus-visible[^}]*outline-offset: -4px/);
assert.match(stylesheet, /\.header[^}]*background-color: var\(--glass-header\)[^}]*background-image: linear-gradient/);
const notFound = await readFile(path.join(dist, "404.html"), "utf8");
assert.match(notFound, /<meta name="color-scheme" content="light dark">/);
assert.match(stylesheet, /\.brand-header-lockup__icon[^}]*height: auto !important[^}]*object-fit: contain/);
assert.match(stylesheet, /\.brand--hero-approved\.brand-mark--dark[^}]*display: inline-flex/);
assert.match(notFound, /href="\/tutorials\.html"/);
const aboutHtml = await readFile(path.join(dist, "about.html"), "utf8");
assert.equal((aboutHtml.match(/brand--showcase-approved/g) || []).length, 2, "About must contain coordinated light/dark showcase lockups");

const tutorialsHtml = await readFile(path.join(dist, "tutorials.html"), "utf8");
const sourceVideos = JSON.parse(await readFile(path.join(root, "docs/YOUTUBE_VIDEO_SOURCE_2026-12-27.json"), "utf8"));
assert.equal(tutorialVideos.length, 8);
assert.equal(new Set(tutorialVideos.map((video) => video.id)).size, 8);
assert.deepEqual(tutorialVideos.map((video) => video.id), sourceVideos.videos.map((video) => video.videoId));
assert.equal(sourceVideos.channelVideoCount, tutorialVideos.length);
assert.equal((tutorialsHtml.match(/data-tutorial-packet=/g) || []).length, 7);
assert.ok(!/<iframe|<video|<source/i.test(tutorialsHtml), "Tutorials must not preload a provider player before explicit activation");
assert.equal((tutorialsHtml.match(/data-tutorial-video /g) || []).length, 8);
assert.equal((tutorialsHtml.match(/data-video-play aria-controls=/g) || []).length, 8);
assert.equal((tutorialsHtml.match(/data-video-close aria-controls=/g) || []).length, 8);
assert.equal((tutorialsHtml.match(/data-video-player hidden/g) || []).length, 8);
assert.equal((tutorialsHtml.match(/aria-expanded="false" hidden/g) || []).length, 8, "No-JS play buttons must not be dead controls");
assert.match(tutorialsHtml, /href="\/privacy\.html#embedded-videos"/);
assert.match(sourceJs, /https:\/\/www\.youtube-nocookie\.com\/embed\/\$\{id\}/);
assert.match(sourceJs, /videoIds\.has\(id\)/);
assert.match(sourceJs, /frame\.referrerPolicy = "strict-origin-when-cross-origin"/);
assert.match(sourceJs, /host\.replaceChildren\(\)/);
assert.match(sourceJs, /wrapper\.dataset\.videoId !== id/);
assert.ok(!/youtube\.com\/(?:iframe_api|player_api)/.test(sourceJs), "No provider SDK is needed");
assert.match(headers, /frame-src https:\/\/www\.youtube-nocookie\.com /);
assert.match(headers, /X-Frame-Options "DENY"/);
assert.match(headers, /frame-ancestors 'none'/);
assert.ok(!headers.includes("https://*.youtube"));
assert.ok(headers.includes(`Header always set Permissions-Policy 'accelerometer=(), autoplay=("https://www.youtube-nocookie.com"), camera=(), geolocation=(), microphone=(), payment=(), usb=()'`), "Media policy must not emit escaped origin quotes on LiteSpeed");
assert.match(tutorialsHtml, /name="twitter:image" content="https:\/\/www\.readypackets\.com\/assets\/brand\/readypackets-approved-header-icon-light\.png/);
assert.match(tutorialsHtml, /property="og:image:alt"/);
assert.ok(tutorialsHtml.includes('"sameAs":["https://www.youtube.com/@ReadyPackets"]'));
assert.equal((tutorialsHtml.match(/data-watch-link><span class="sr-only">/g) || []).length, 8, "Watch links must use native text with a descriptive video title");
for (const video of tutorialVideos) {
  assert.ok(tutorialsHtml.includes(`id="${video.anchor}"`));
  assert.ok(tutorialsHtml.includes(`href="${videoUrl(video)}" target="_blank" rel="noopener noreferrer"`));
  assert.ok(tutorialsHtml.includes(`data-video-id="${video.id}"`));
  assert.ok(sourceJs.includes(`"${video.id}"`), "Every official ID must be in the browser allowlist");
  assert.ok(tutorialsHtml.includes(`id="tutorial-player-${video.anchor}"`));
  if (video.preview === "text") {
    assert.ok(tutorialsHtml.includes('class="tutorial-thumbnail__poster"'));
    assert.ok(!tutorialsHtml.includes(`/assets/tutorials/${video.id}.jpg`));
    continue;
  }
  assert.ok(tutorialsHtml.includes(`src="/assets/tutorials/${video.id}.jpg"`));
  const thumbnail = await readFile(path.join(dist, "assets/tutorials", `${video.id}.jpg`));
  assert.ok(thumbnail.length > 1000 && thumbnail[0] === 0xff && thumbnail[1] === 0xd8, "Every preview must be a local JPEG");
}
assert.equal((await readdir(path.join(dist, "assets/tutorials"))).length, 7);
assert.ok(!/15%|\$\s*\d/.test(tutorialsHtml), "Tutorial library must remain price-free");
for (const group of packetGroups) {
  const video = packetTutorial(group.number);
  assert.ok(tutorialsHtml.includes(`href="/solutions.html#solutions-packet-${group.slug}"`));
  for (const [file, prefix] of [["index.html", "home-packet"], ["solutions.html", "solutions-packet"]]) {
    const html = await readFile(path.join(dist, file), "utf8");
    assert.ok(html.includes(`id="${prefix}-${group.slug}"`));
    assert.ok(html.includes(`href="/tutorials.html#${video.anchor}"`));
  }
}
for (const file of Object.keys(pages)) {
  const html = await readFile(path.join(dist, file), "utf8");
  assert.ok(html.includes('<a href="/tutorials.html"'), `${file} must link Tutorials in the shared navigation`);
  assert.ok(html.match(/href="\/tutorials\.html"/g).length >= 2, `${file} must link Tutorials in header and footer`);
}
const collection = [...tutorialsHtml.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)].map((match) => JSON.parse(match[1])).find((item) => item["@type"] === "CollectionPage");
assert.equal(collection.mainEntity.numberOfItems, 8);
assert.deepEqual(collection.mainEntity.itemListElement.map((item) => item.url), tutorialVideos.map(videoUrl));
assert.match(tutorialsHtml, /aria-current="page">Tutorials/);
assert.match(notFound, /<script src="\/assets\/js\/theme\.js\?v=[a-f0-9]{12}"><\/script>/);
assert.match(notFound, /data-theme-toggle/);
assert.match(notFound, /readypackets-approved-header-tagline-light\.png/);

for (const file of [...Object.keys(pages), "404.html"]) {
  const html = await readFile(path.join(dist, file), "utf8");
  assert.match(html, /<head>\s*<meta charset="utf-8">\s*<script src="\/assets\/js\/google-analytics\.js\?v=[a-f0-9]{12}" data-google-container="GTM-KBV88BVM"><\/script>/);
  assert.equal((html.match(/data-google-container="GTM-KBV88BVM"/g) || []).length, 1, `${file} must initialize Google only once`);
  assert.ok(!/src="https:\/\/www\.googletagmanager\.com/.test(html), `${file} must not contact Google before consent`);
  assert.ok(!html.includes("googletagmanager.com/ns.html"), `${file} must not bypass consent through a noscript iframe`);
  assert.match(html, /data-consent-open/);
  assert.match(html, /id="analytics-preference"/);
  assert.match(html, /Google Analytics through Google Tag Manager/);
  assert.match(html, /src="\/assets\/js\/site\.js\?v=[a-f0-9]{12}"/);
}
await import("./test-google-analytics.mjs");

for (const file of required) {
  const info = await stat(path.join(dist, file));
  assert.ok(info.size > 0, `${file} is empty`);
}
console.log(`Validated ${Object.keys(pages).length} static pages, ${required.length} required artifacts, accessibility/consent markers, SEO metadata, machine discovery files, and self-hosted asset boundaries for ${site.url}.`);
