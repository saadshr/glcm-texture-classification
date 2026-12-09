// Run with an existing Playwright browser; never downloads browsers or opens Test images.
const fs = require('node:fs/promises');
const path = require('node:path');

module.exports = async function capture(browser, {baseURL, outputDir}) {
  await fs.mkdir(outputDir, {recursive: true});
  const context = await browser.newContext({viewport: {width: 1920, height: 1080},
    deviceScaleFactor: 2, reducedMotion: 'reduce'});
  const page = await context.newPage();
  const routes = [['', 'dashboard'], ['dataset', 'dataset'], ['traitement', 'traitement'],
    ['glcm', 'glcm'], ['caracteristiques', 'caracteristiques'],
    ['classification', 'classification'], ['evaluation', 'evaluation'], ['methodologie', 'methodologie']];
  try {
    for (const [route, name] of routes) {
      const destination = path.join(outputDir, `${name}.png`);
      try { await fs.access(destination); throw new Error(`Capture existante : ${destination}`); }
      catch (error) { if (error.code !== 'ENOENT') throw error; }
      await page.goto(new URL(route, baseURL.endsWith('/') ? baseURL : `${baseURL}/`).href);
      await page.locator('h1').waitFor();
      await page.locator('[data-testid="stApp"][data-test-script-state="notRunning"]').waitFor({timeout: 60000});
      await page.waitForTimeout(1800);
      await page.evaluate(async () => {
        await document.fonts.ready;
        await Promise.all([...document.images].map(image => image.decode().catch(() => {})));
      });
      if (await page.locator('[data-testid="stException"], [data-testid="stSkeleton"]').count())
        throw new Error(`Rendu incomplet : ${route}`);
      await page.screenshot({path: destination, scale: 'device'});
    }
  } finally { await context.close(); }
};
