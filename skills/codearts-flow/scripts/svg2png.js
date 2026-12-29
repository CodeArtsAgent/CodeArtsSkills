// Public edition: local identifiers, paths or packaging details adapted for distribution.
const puppeteerCore = require('puppeteer-core');
const fs = require('fs');
const path = require('path');

// rendering configuration
const DIMENSION = {
  fallback: { w: 1200, h: 800 },
  zoom: 2,
};

const CHROME_BIN = process.env.CHROME_BIN || 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const LAUNCH_FLAGS = ['--no-sandbox', '--disable-setuid-sandbox'];

function parseArgs(argv) {
  const [src, dst] = argv.slice(2);
  const ok = src && dst;
  return { src, dst, ok };
}

function usageDie() {
  console.error('Usage: node svg2png.js <input.svg> <output.png>');
  process.exit(1);
}

function dimsFromViewBox(svg) {
  const captured = /viewBox="[^"]*\s(\d+)\s(\d+)"/.exec(svg);
  if (!captured) return DIMENSION.fallback;
  return { w: parseInt(captured[1], 10), h: parseInt(captured[2], 10) };
}

function buildHtml(svg, w, h) {
  const dataUri = `data:image/svg+xml;base64,${Buffer.from(svg).toString('base64')}`;
  return [
    '<!DOCTYPE html>',
    '<html><head><style>',
    '  body { margin: 0; padding: 0; background: transparent; }',
    '  img { display: block; }',
    '</style></head>',
    '<body>',
    `  <img src="${dataUri}" width="${w}" height="${h}" />`,
    '</body></html>',
  ].join('\n');
}

async function withBrowser(fn) {
  const browser = await puppeteerCore.launch({
    headless: 'new',
    executablePath: CHROME_BIN,
    args: LAUNCH_FLAGS,
  });
  try {
    return await fn(browser);
  } finally {
    await browser.close();
  }
}

async function render(browser, src, dst) {
  const svg = fs.readFileSync(path.resolve(src), 'utf-8');
  const { w, h } = dimsFromViewBox(svg);
  const zoom = DIMENSION.zoom;

  const page = await browser.newPage();
  await page.setViewport({
    width: w * zoom,
    height: h * zoom,
    deviceScaleFactor: zoom,
  });

  await page.setContent(buildHtml(svg, w, h), { waitUntil: 'networkidle0' });
  await page.screenshot({
    path: path.resolve(dst),
    type: 'png',
    omitBackground: false,
    clip: { x: 0, y: 0, width: w * zoom, height: h * zoom },
  });
  await page.close();

  return { w: w * zoom, h: h * zoom };
}

(async () => {
  const { src, dst, ok } = parseArgs(process.argv);
  if (!ok) usageDie();

  const { w, h } = await withBrowser((browser) => render(browser, src, dst));
  console.log(`Done: ${src} -> ${dst} (${w}x${h}px)`);
})();
