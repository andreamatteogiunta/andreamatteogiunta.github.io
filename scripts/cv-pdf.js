#!/usr/bin/env node
// Render the built CV page (_site/cv/index.html) to _site/files/cv.pdf
// using headless Chromium. Run after `jekyll build`:
//   node scripts/cv-pdf.js [siteDir] [outFile]

const http = require("http");
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const siteDir = path.resolve(process.argv[2] || "_site");
const outFile = path.resolve(process.argv[3] || path.join(siteDir, "files", "cv.pdf"));

const types = {
  ".html": "text/html; charset=utf-8", ".css": "text/css", ".js": "application/javascript",
  ".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
  ".woff": "font/woff", ".woff2": "font/woff2", ".ttf": "font/ttf", ".json": "application/json",
};

// The built pages reference assets with absolute URLs (site.url from _config.yml).
// Requests to that origin are answered from the local build, so the PDF always
// uses the CSS being deployed rather than whatever is currently live.
const cfg = fs.readFileSync(path.join(__dirname, "..", "_config.yml"), "utf8");
const siteUrl = ((cfg.match(/^url\s*:\s*"?([^"\s#]+)/m) || [])[1] || "").replace(/\/$/, "");

function resolveFile(urlPath) {
  let file = path.join(siteDir, decodeURIComponent(urlPath.split("?")[0].split("#")[0]));
  if (!file.startsWith(siteDir)) return null;
  if (fs.existsSync(file) && fs.statSync(file).isDirectory()) file = path.join(file, "index.html");
  if (!fs.existsSync(file) && fs.existsSync(file + ".html")) file += ".html";
  return fs.existsSync(file) ? file : null;
}
const typeOf = (file) => types[path.extname(file)] || "application/octet-stream";

const server = http.createServer((req, res) => {
  const file = resolveFile(req.url);
  if (!file) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "Content-Type": typeOf(file) });
  fs.createReadStream(file).pipe(res);
});

(async () => {
  await new Promise((r) => server.listen(0, "127.0.0.1", r));
  const { port } = server.address();
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage({ colorScheme: "light" });
    if (siteUrl) {
      await page.route(siteUrl + "/**", (route) => {
        const file = resolveFile(new URL(route.request().url()).pathname);
        return file
          ? route.fulfill({ status: 200, contentType: typeOf(file), body: fs.readFileSync(file) })
          : route.fulfill({ status: 404, body: "" });
      });
    }
    await page.goto(`http://127.0.0.1:${port}/cv/`, { waitUntil: "networkidle" });
    await page.emulateMedia({ media: "print", colorScheme: "light" });
    await page.evaluate(() => document.fonts.ready);
    fs.mkdirSync(path.dirname(outFile), { recursive: true });
    await page.pdf({ path: outFile, preferCSSPageSize: true, printBackground: true });
    console.log(`CV PDF written to ${path.relative(process.cwd(), outFile)}`);
  } finally {
    await browser.close();
    server.close();
  }
})().catch((err) => { console.error(err); process.exit(1); });
