import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import vm from "node:vm";

const code = await readFile(new URL("../src/assets/js/google-analytics.js", import.meta.url), "utf8");
const KEY = "rp_website_consent_v3";
const consent = (analytics, advertising = false, extra = {}) => ({
  version: 3, analytics, advertising, updatedAt: new Date().toISOString(), ...extra,
});

function browser({ record, blocked = false, writeFails = false, removeFails = false, store, initialCookie = "", id = "GTM-KBV88BVM", legacy } = {}) {
  const values = store || new Map();
  if (record !== undefined) values.set(KEY, typeof record === "string" ? record : JSON.stringify(record));
  if (legacy) values.set("rp_website_consent_v2", JSON.stringify(legacy));
  const scripts = [];
  const listeners = {};
  let reloads = 0;
  let queueAtLoad;
  const window = {
    location: { origin: "https://www.readypackets.com", href: "https://www.readypackets.com/solutions.html?email=private#secret", reload() { reloads++; } },
    addEventListener(name, fn) { listeners[name] = fn; },
  };
  const document = {
    currentScript: { dataset: { googleContainer: id } },
    referrer: "https://example.org/path?token=private#secret",
    cookie: initialCookie,
    head: { append(script) { scripts.push(script); queueAtLoad = window.dataLayer.map((item) => [...item]); } },
    createElement() { return { remove() { const index = scripts.indexOf(this); if (index >= 0) scripts.splice(index, 1); } }; },
    getElementById(id) { return scripts.find((script) => script.id === id); },
  };
  const cookies = new Map(initialCookie.split(";").map((part) => part.trim()).filter(Boolean).map((part) => {
    const separator = part.indexOf("=");
    return [part.slice(0, separator), part.slice(separator + 1)];
  }));
  const cookieWrites = [];
  Object.defineProperty(document, "cookie", {
    get() { return [...cookies].map(([key, value]) => `${key}=${value}`).join("; "); },
    set(value) {
      cookieWrites.push(value);
      const [pair] = value.split(";");
      const separator = pair.indexOf("=");
      const key = pair.slice(0, separator);
      if (/Max-Age=0(?:;|$)/i.test(value)) cookies.delete(key);
      else cookies.set(key, pair.slice(separator + 1));
    },
  });
  const localStorage = {
    getItem(key) { if (blocked) throw new Error("Blocked"); return values.get(key) ?? null; },
    setItem(key, value) { if (blocked || writeFails) throw new Error("Blocked write"); values.set(key, value); },
    removeItem(key) { if (blocked || removeFails) throw new Error("Blocked deletion"); values.delete(key); },
  };
  const context = vm.createContext({ window, document, localStorage, URL, Date });
  vm.runInContext(code, context);
  return { window, document, scripts, values, listeners, cookieWrites, runAgain() { vm.runInContext(code, context); }, get reloads() { return reloads; }, get queueAtLoad() { return queueAtLoad; } };
}

let scenarios = 0;
function test(name, fn) { fn(); scenarios++; console.log(`Google consent: ${name}`); }

test("fresh visitor: no third-party load, defaults denied", () => {
  const b = browser();
  assert.equal(b.scripts.length, 0);
  const first = [...b.window.dataLayer[0]];
  assert.deepEqual(first.slice(0, 2), ["consent", "default"]);
  assert.ok(Object.values(first[2]).every((value) => value === "denied"));
});

test("essential-only and advertising-only do not load Google", () => {
  for (const record of [consent(false), consent(false, true)]) assert.equal(browser({ record }).scripts.length, 0);
});

test("old, malformed, expired, future and incomplete consent fail closed", () => {
  for (const record of ["{", consent(true, false, { version: 2 }), consent(true, false, { updatedAt: "2020-01-01T00:00:00Z" }), consent(true, false, { updatedAt: "2099-01-01T00:00:00Z" }), consent("true"), { version: 3, analytics: true }]) {
    assert.equal(browser({ record }).scripts.length, 0);
  }
  const b = browser({ legacy: { version: 2, analytics: true, advertising: true } });
  assert.equal(b.scripts.length, 0);
  assert.equal(b.values.has("rp_website_consent_v2"), false);
});

test("affirmative consent: supplied container loads once after consent and initializer", () => {
  const b = browser();
  const api = b.window.READYPACKETS_PRIVACY;
  const saved = api.writeConsent({ analytics: true, advertising: true });
  api.applyGoogleConsent(saved);
  api.applyGoogleConsent(saved);
  assert.equal(b.scripts.length, 1);
  assert.equal(b.scripts[0].src, "https://www.googletagmanager.com/gtm.js?id=GTM-KBV88BVM");
  assert.equal(b.scripts[0].async, true);
  assert.equal(b.queueAtLoad.filter(([command]) => command === "js").length, 1);
  const updates = b.queueAtLoad.filter(([command, type]) => command === "consent" && type === "update");
  assert.equal(updates.at(-1)[2].analytics_storage, "granted");
  assert.equal(updates.at(-1)[2].ad_storage, "denied");
  assert.equal(updates.at(-1)[2].ad_user_data, "denied");
  assert.equal(updates.at(-1)[2].ad_personalization, "denied");
  assert.ok(b.cookieWrites.some((value) => value.includes("SameSite=Lax; Secure")));
  assert.equal(JSON.parse(b.values.get(KEY)).version, 3);
});

test("valid returning visitor loads once; duplicate bootstrap is harmless", () => {
  const b = browser({ record: consent(true) });
  assert.equal(b.scripts.length, 1);
  const length = b.window.dataLayer.length;
  b.runAgain();
  assert.equal(b.scripts.length, 1);
  assert.equal(b.window.dataLayer.length, length);
});

test("Google location/referrer settings omit query strings and fragments", () => {
  const b = browser({ record: consent(true) });
  const settings = b.queueAtLoad.find(([command, value]) => command === "set" && typeof value === "object")[1];
  assert.equal(settings.page_location, "https://www.readypackets.com/solutions.html");
  assert.equal(settings.page_referrer, "https://example.org/path");
  assert.equal(settings.allow_google_signals, false);
});

test("withdrawal persists denied, removes tag and reloads existing runtime", () => {
  const b = browser({ record: consent(true) });
  const api = b.window.READYPACKETS_PRIVACY;
  api.applyGoogleConsent(api.writeConsent({ analytics: false, advertising: false }));
  assert.equal(b.reloads, 1);
  assert.equal(b.scripts.length, 0);
  assert.equal(JSON.parse(b.values.get(KEY)).analytics, false);
  assert.equal(b.window.dataLayer.at(-1)[2].analytics_storage, "denied");
});

test("blocked storage: initial state denied; immediate choice and withdrawal do not throw", () => {
  const b = browser({ blocked: true });
  assert.equal(b.scripts.length, 0);
  const api = b.window.READYPACKETS_PRIVACY;
  api.applyGoogleConsent(api.writeConsent({ analytics: true, advertising: false }));
  assert.equal(b.scripts.length, 1);
  api.applyGoogleConsent(api.writeConsent({ analytics: false, advertising: false }));
  assert.equal(b.reloads, 1);
});

test("untrusted container IDs cannot inject a script", () => {
  for (const id of ["", "G-1234", "https://evil.example", "GTM-ABCD&x=y"]) assert.equal(browser({ id, record: consent(true) }).scripts.length, 0);
});

test("failed write removes an old readable grant before withdrawal reload", () => {
  const b = browser({ record: consent(true), writeFails: true });
  const api = b.window.READYPACKETS_PRIVACY;
  api.applyGoogleConsent(api.writeConsent({ analytics: false, advertising: false }));
  assert.equal(b.reloads, 1);
  assert.equal(b.values.has(KEY), false);
  assert.equal(browser({ store: b.values, initialCookie: b.document.cookie }).scripts.length, 0);
});

test("denial-only cookie blocks stale grant when write and deletion both fail", () => {
  const b = browser({ record: consent(true), writeFails: true, removeFails: true });
  const api = b.window.READYPACKETS_PRIVACY;
  api.applyGoogleConsent(api.writeConsent({ analytics: false, advertising: false }));
  assert.equal(JSON.parse(b.values.get(KEY)).analytics, true);
  assert.ok(b.document.cookie.includes("rp_website_consent_denied_v3=1"));
  const next = browser({ store: b.values, initialCookie: b.document.cookie });
  assert.equal(next.scripts.length, 0);
  assert.equal(next.window.READYPACKETS_PRIVACY.readConsent(), null);
  const nextApi = next.window.READYPACKETS_PRIVACY;
  nextApi.applyGoogleConsent(nextApi.writeConsent({ analytics: true, advertising: false }));
  assert.equal(next.scripts.length, 1);
  assert.equal(nextApi.readConsent().analytics, true);
});

test("cross-tab removal/withdrawal reloads; unrelated storage does not", () => {
  const b = browser({ record: consent(true) });
  b.listeners.storage({ key: "unrelated" });
  assert.equal(b.reloads, 0);
  b.values.delete(KEY);
  b.listeners.storage({ key: KEY });
  assert.equal(b.reloads, 1);
  const c = browser({ record: consent(true) });
  c.values.clear();
  c.listeners.storage({ key: null });
  assert.equal(c.reloads, 1);
});

console.log(`Passed ${scenarios} dependency-free Google consent regression scenarios.`);
