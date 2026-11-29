// Capture real screenshots of live projects with headless Chrome, over the DevTools protocol.
//
//   node .github/scripts/capture.mjs            (CHROME=/path/to/chrome to override)
//
// Writes raw 2x PNGs to assets/src/. build_assets.py frames them for the README.
import { spawn } from "node:child_process";
import { mkdtempSync, mkdirSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const CHROME = process.env.CHROME || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const OUT = fileURLToPath(new URL("../../assets/src/", import.meta.url));
const PORT = 9333;

// Each shot runs `prepare` inside the page, then captures the viewport.
const SHOTS = [
  {
    name: "privascore",
    url: "https://privascore-production.up.railway.app/",
    width: 1440,
    height: 900,
    // Open the saved OpenAI analysis and expand the "Training AI on your data" finding,
    // which shows the verified quotes the score rests on.
    prepare: `(async () => {
      const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
      const until = async (fn, ms = 20000) => {
        const t = Date.now();
        while (Date.now() - t < ms) { const v = fn(); if (v) return v; await sleep(100); }
        throw new Error("timed out");
      };
      const open = await until(() => [...document.querySelectorAll("button")]
        .find((b) => (b.getAttribute("aria-label") || "").includes("saved analysis of OpenAI")));
      open.click();
      const row = await until(() => [...document.querySelectorAll("body *")]
        .find((e) => e.childElementCount === 0 && e.textContent.trim() === "Training AI on your data"));
      row.click();
      await until(() => document.body.innerText.includes("verified quote"));
      await sleep(500);
      window.scrollTo(0, row.getBoundingClientRect().top + window.scrollY - 40);
      await sleep(800);
      return true;
    })()`,
  },
];

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function devtools() {
  for (let i = 0; i < 50; i++) {
    try {
      const res = await fetch(`http://127.0.0.1:${PORT}/json/new?about:blank`, { method: "PUT" });
      if (res.ok) return (await res.json()).webSocketDebuggerUrl;
    } catch {}
    await sleep(200);
  }
  throw new Error("Chrome did not open its DevTools port");
}

function session(url) {
  const ws = new WebSocket(url);
  let id = 0;
  const pending = new Map();
  const waiters = [];
  ws.onmessage = (event) => {
    const msg = JSON.parse(event.data);
    if (msg.id && pending.has(msg.id)) {
      const { resolve, reject } = pending.get(msg.id);
      pending.delete(msg.id);
      msg.error ? reject(new Error(msg.error.message)) : resolve(msg.result);
    } else if (msg.method) {
      waiters.filter((w) => w.method === msg.method).forEach((w) => w.resolve(msg.params));
    }
  };
  const ready = new Promise((resolve) => (ws.onopen = resolve));
  return {
    ready,
    send: (method, params = {}) => new Promise((resolve, reject) => {
      const n = ++id;
      pending.set(n, { resolve, reject });
      ws.send(JSON.stringify({ id: n, method, params }));
    }),
    once: (method) => new Promise((resolve) => waiters.push({ method, resolve })),
    close: () => ws.close(),
  };
}

const profile = mkdtempSync(join(tmpdir(), "capture-"));
const chrome = spawn(CHROME, [
  "--headless=new", `--remote-debugging-port=${PORT}`, `--user-data-dir=${profile}`,
  "--no-first-run", "--no-default-browser-check", "--hide-scrollbars", "--force-color-profile=srgb",
], { stdio: "ignore" });

try {
  mkdirSync(OUT, { recursive: true });
  for (const shot of SHOTS) {
    const page = session(await devtools());
    await page.ready;
    await page.send("Page.enable");
    await page.send("Emulation.setDeviceMetricsOverride", {
      width: shot.width, height: shot.height, deviceScaleFactor: 2, mobile: false,
    });
    const loaded = page.once("Page.loadEventFired");
    await page.send("Page.navigate", { url: shot.url });
    await loaded;
    await sleep(1500);
    const result = await page.send("Runtime.evaluate", { expression: shot.prepare, awaitPromise: true });
    if (result.exceptionDetails) throw new Error(`${shot.name}: ${result.exceptionDetails.exception?.description}`);
    const { data } = await page.send("Page.captureScreenshot", { format: "png" });
    writeFileSync(join(OUT, `${shot.name}.png`), Buffer.from(data, "base64"));
    console.log(`captured ${shot.name}`);
    page.close();
  }
} finally {
  chrome.kill();
  await sleep(300);
  rmSync(profile, { recursive: true, force: true });
}
