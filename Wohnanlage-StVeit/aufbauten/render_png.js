// PNG-Render der Schichtdiagramme: Viewport = SVG-Groesse, kein fullPage
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const sizes = JSON.parse(fs.readFileSync(path.join(__dirname, '.svg_sizes.json')));
  const b = await chromium.launch();
  for (const [id, [w, h]] of Object.entries(sizes)) {
    const p = await b.newPage({ viewport: { width: w, height: h } });
    await p.goto('file://' + path.join(__dirname, `aufbau_${id}.svg`));
    await p.screenshot({ path: path.join(__dirname, `aufbau_${id}.png`) });
    await p.close();
  }
  await b.close();
})();
