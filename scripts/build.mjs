import { cp, mkdir, readdir, readFile, rm, writeFile } from "node:fs/promises";
import { createHash } from "node:crypto";
import { fileURLToPath } from "node:url";
import path from "node:path";
import { approvedBrandLockupHtml, pages, nav, site, faqsForSchema } from "./site-data.mjs";
import { tutorialVideos, videoUrl } from "./tutorial-videos.mjs";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const source = path.join(root, "src");
const output = path.join(root, "dist");
let assetRevision = "unbuilt";

function versionLocalAssetUrls(html) {
  return html.replace(/(=(?:"|')\/?assets\/(?:css|js|brand)\/[^"'?#\s>]+)(?=(?:"|'))/g, `$1?v=${assetRevision}`);
}

function escapeJson(value) {
  return JSON.stringify(value).replace(/</g, "\\u003c").replace(/>/g, "\\u003e").replace(/&/g, "\\u0026");
}

function navHtml(current) {
  return nav.map(([href, label]) => `<a href="/${href === "index.html" ? "" : href}"${href === current ? ' aria-current="page"' : ""}>${label}</a>`).join("\n");
}

function themeControlHtml() {
  return `<button class="theme-toggle" type="button" data-theme-toggle data-theme-state="system" aria-label="Color theme: System. Activate to switch to Light." title="Color theme: System. Activate to switch to Light."><svg data-theme-icon="system" viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="4" width="18" height="12" rx="2"></rect><path d="M8 20h8M12 16v4"></path></svg><svg data-theme-icon="light" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"></circle><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41"></path></svg><svg data-theme-icon="dark" viewBox="0 0 24 24" aria-hidden="true"><path d="M20.6 15.6A8.5 8.5 0 0 1 8.4 3.4 8.5 8.5 0 1 0 20.6 15.6Z"></path></svg><span class="sr-only" data-theme-label>Color theme: System</span></button>`;
}

function approvedHeaderLogoHtml() {
  return `<a class="brand brand--header-approved-lockup" href="/" aria-label="ReadyPackets home">${approvedBrandLockupHtml("light", { label: "" })}${approvedBrandLockupHtml("dark", { label: "" })}</a>`;
}

function footerHtml() {
  return `<footer class="footer"><div class="wrap footer-grid"><div><a class="brand brand--footer-approved-lockup" href="/" aria-label="ReadyPackets home">${approvedBrandLockupHtml("dark", { label: "" })}</a><p class="footer-tagline">Your Business, Professionally Packeted™</p><p>Structured business documentation and practical operating foundations for founders ready to move forward.</p></div><div><h2>Explore</h2><ul><li><a href="/process.html">The process</a></li><li><a href="/solutions.html">What we build</a></li><li><a href="/tutorials.html">Tutorials</a></li><li><a href="/faq.html">Frequently asked questions</a></li><li><a href="/about.html">About ReadyPackets</a></li></ul></div><div><h2>Portal</h2><ul><li><a href="${site.portalUrl}" data-portal-link>Open portal</a></li><li><a href="${site.portalUrl}/login" data-portal-link>Sign in</a></li><li><a href="${site.alternatePortalUrl}/login" data-portal-link>Alternate portal address</a></li></ul></div><div><h2>Policies</h2><ul><li><a href="/contact.html">Contact</a></li><li><a href="/privacy.html">Privacy &amp; cookies</a></li><li><a href="/accessibility.html">Accessibility</a></li><li><a href="/terms/">Terms of Use</a></li><li><a href="/refunds/">Refund Policy</a></li></ul></div></div><div class="wrap footer-bottom"><span>© ${new Date().getFullYear()} ReadyPackets. All rights reserved.</span><button class="text-button" type="button" data-consent-open>Cookie preferences</button></div></footer>`;
}

function consentHtml() {
  return `<aside id="cookie-banner" class="cookie-banner" aria-label="Cookie preferences" hidden><p><strong>Your privacy choices.</strong> ReadyPackets uses essential storage to remember this preference. Optional analytics and advertising are off until you choose them. Read the <a href="/privacy.html">Privacy &amp; cookie notice</a>.</p><div class="cookie-actions"><button class="button button--gold" type="button" data-consent-accept>Accept optional features</button><button class="button button--light" type="button" data-consent-essential>Use essential only</button><button class="text-button" type="button" data-consent-open>Customize</button></div></aside><dialog id="cookie-preferences" aria-labelledby="cookie-title"><form method="dialog"><h2 id="cookie-title">Privacy preferences</h2><p>Essential preference storage is required to remember this decision. Optional analytics and advertising are disabled unless you select them.</p><label><input type="checkbox" checked disabled><span><strong>Essential</strong><br>Remembers your privacy preference. Required for the site to honor your selection.</span></label><label><input id="analytics-preference" type="checkbox"><span><strong>Analytics (optional)</strong><br>Allows configured Google Analytics through Google Tag Manager and Microsoft Clarity measurement after affirmative consent. Google advertising consent stays denied. If ReadyPackets later configures PostHog, its autocapture and session replay remain disabled.</span></label><label><input id="advertising-preference" type="checkbox"><span><strong>Advertising (optional)</strong><br>Allows only a configured, clearly labelled sponsored placement or manual AdSense unit after affirmative consent. See the privacy notice before enabling this option.</span></label><div class="dialog-actions"><button class="button button--outline" type="button" data-consent-close>Cancel</button><button class="button" value="save" type="submit">Save preferences</button></div></form></dialog>`;
}

function pageSchema(page) {
  const graph = [
    { "@context": "https://schema.org", "@type": "Organization", "@id": `${site.url}/#organization`, name: site.name, url: site.url, sameAs: ["https://www.youtube.com/@ReadyPackets"], logo: `${site.url}/assets/brand/readypackets-approved-header-icon-light.png`, description: site.description, address: { "@type": "PostalAddress", streetAddress: site.address[0], addressLocality: "Lanham", addressRegion: "MD", postalCode: "20706", addressCountry: "US" } },
    { "@context": "https://schema.org", "@type": "WebSite", "@id": `${site.url}/#website`, name: site.name, url: site.url, publisher: { "@id": `${site.url}/#organization` }, inLanguage: "en-US" },
  ];
  if (page.faq) graph.push({ "@context": "https://schema.org", "@type": "FAQPage", mainEntity: faqsForSchema.map(([question, answer]) => ({ "@type": "Question", name: question, acceptedAnswer: { "@type": "Answer", text: answer } })) });
  if (page.companyOverview) graph.push({
    "@context": "https://schema.org", "@type": "WebPage", "@id": `${site.url}/#webpage`,
    url: `${site.url}/`, name: page.title, description: page.description, inLanguage: "en-US",
    isPartOf: { "@id": `${site.url}/#website` }, about: { "@id": `${site.url}/#organization` },
    hasPart: { "@type": "WebPageElement", "@id": `${site.url}/#company-overview`, name: "Company Overview",
      description: "An introduction to ReadyPackets and its professionally prepared business packets.",
      about: { "@type": "CreativeWork", name: tutorialVideos[0].title, url: videoUrl(tutorialVideos[0]), creator: { "@id": `${site.url}/#organization` } } },
  });
  if (page.tutorials) graph.push({
    "@context": "https://schema.org", "@type": "CollectionPage", "@id": `${site.url}/tutorials.html#webpage`,
    url: `${site.url}/tutorials.html`, name: "ReadyPackets Tutorials", description: page.description,
    isPartOf: { "@id": `${site.url}/#website` }, publisher: { "@id": `${site.url}/#organization` }, inLanguage: "en-US",
    mainEntity: { "@type": "ItemList", numberOfItems: tutorialVideos.length, itemListElement: tutorialVideos.map((video, index) => ({ "@type": "ListItem", position: index + 1, name: video.title, url: videoUrl(video) })) },
  });
  return graph.map(escapeJson).map((json) => `<script type="application/ld+json">${json}</script>`).join("\n");
}

function render(filename, page) {
  const canonical = `${site.url}/${page.canonicalPath ?? (filename === "index.html" ? "" : filename)}`;
  return `<!doctype html>
<html lang="en-US">
<head>
  <meta charset="utf-8">
  <script src="/assets/js/google-analytics.js" data-google-container="GTM-KBV88BVM"></script>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <meta name="theme-color" content="#F7FAFB">
  <meta name="description" content="${page.description}">
  <meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1">
  <meta name="author" content="ReadyPackets">
  <link rel="canonical" href="${canonical}">
  <link rel="icon" href="/favicon.ico" sizes="any">
  <link rel="icon" type="image/png" sizes="192x192" href="/assets/brand/readypackets-approved-icon-light-192.png">
  <link rel="manifest" href="/site.webmanifest">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="ReadyPackets">
  <meta property="og:title" content="${page.title}">
  <meta property="og:description" content="${page.description}">
  <meta property="og:url" content="${canonical}">
  <meta property="og:image" content="${site.url}/assets/brand/readypackets-approved-header-icon-light.png">
  <meta property="og:image:alt" content="ReadyPackets approved brand icon">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="${page.title}">
  <meta name="twitter:description" content="${page.description}">
  <meta name="twitter:image" content="${site.url}/assets/brand/readypackets-approved-header-icon-light.png">
  <meta name="twitter:image:alt" content="ReadyPackets approved brand icon">
  <title>${page.title}</title>
  <script src="/assets/js/theme.js"></script>
  <link rel="stylesheet" href="/assets/css/site.css">
  <script defer src="/assets/js/site-config.js"></script>
  <script defer src="/assets/js/site.js"></script>
  ${pageSchema(page)}
</head>
<body>
  <a class="skip-link" href="#main-content">Skip to main content</a>
  <header class="header"><div class="wrap header-row">${approvedHeaderLogoHtml()}<div class="header-controls"><nav id="site-navigation" class="nav" aria-label="Primary navigation">${navHtml(filename)}<a class="button button--portal" href="${site.portalUrl}" data-portal-link>My Portal <span aria-hidden="true">→</span></a></nav>${themeControlHtml()}<button class="menu-toggle" type="button" aria-expanded="false" aria-controls="site-navigation" data-menu-toggle>Menu <span aria-hidden="true">☰</span></button></div></div></header>
  <main id="main-content">${page.body}</main>
  ${footerHtml()}
  ${consentHtml()}
</body>
</html>`;
}

const brandAssets = await readdir(path.join(source, "assets", "brand"));
const versionedAssetSources = [
  path.join(source, "assets", "css", "site.css"),
  path.join(source, "assets", "js", "site.js"),
  path.join(source, "assets", "js", "theme.js"),
  path.join(source, "assets", "js", "site-config.js"),
  path.join(source, "assets", "js", "google-analytics.js"),
  ...brandAssets.sort().map((filename) => path.join(source, "assets", "brand", filename)),
];
const revisionHash = createHash("sha256");
for (const file of versionedAssetSources) revisionHash.update(await readFile(file));
assetRevision = revisionHash.digest("hex").slice(0, 12);

await rm(output, { recursive: true, force: true });
await mkdir(output, { recursive: true });
await cp(path.join(source, "assets"), path.join(output, "assets"), { recursive: true });
await cp(path.join(source, ".htaccess"), path.join(output, ".htaccess"));
await cp(path.join(source, "favicon.ico"), path.join(output, "favicon.ico"));
await cp(path.join(source, "site.webmanifest"), path.join(output, "site.webmanifest"));
await cp(path.join(source, "robots.txt"), path.join(output, "robots.txt"));
await cp(path.join(source, "llms.txt"), path.join(output, "llms.txt"));
await cp(path.join(source, "ai.txt"), path.join(output, "ai.txt"));
await cp(path.join(source, "sitemap.xml"), path.join(output, "sitemap.xml"));
await cp(path.join(source, "humans.txt"), path.join(output, "humans.txt"));
await writeFile(path.join(output, "404.html"), versionLocalAssetUrls((await readFile(path.join(source, "404.html"), "utf8")).replace("</body>", `${consentHtml()}\n</body>`)), "utf8");
await cp(path.join(source, ".well-known"), path.join(output, ".well-known"), { recursive: true });
for (const [filename, page] of Object.entries(pages)) {
  const destination = path.join(output, filename);
  await mkdir(path.dirname(destination), { recursive: true });
  await writeFile(destination, versionLocalAssetUrls(render(filename, page)), "utf8");
}

const files = await readdir(output);
console.log(`Built ${Object.keys(pages).length} HTML pages and ${files.length} root artifacts in dist/.`);
