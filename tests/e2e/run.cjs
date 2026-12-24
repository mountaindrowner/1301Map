/** Plays the packaged game through its real interface. Run `npm run pack` first. Scenarios run side by side. */
const path = require('node:path');
let chromium; try { ({ chromium } = require('playwright')); } catch { console.error('Playwright is needed for these tests: npm i -D playwright && npx playwright install chromium'); process.exit(1); }
const file = (f) => `file://${path.resolve(__dirname, '../..', f)}`, out = path.resolve(__dirname, '../../test-results');
require('node:fs').mkdirSync(out, { recursive: true });
const check = (ok, what) => { if (!ok) throw new Error(what); };
const state = (p, f) => p.evaluate(`(() => { const s = game.state; return (${f})(s); })()`);
async function open(ctx, settings = {}) {
  const p = await ctx.newPage(); p.errors = [];
  p.on('pageerror', (e) => p.errors.push(e.message)); p.on('console', (m) => m.type() === 'error' && p.errors.push(m.text()));
  p.on('request', (r) => { if (/^https?:/.test(r.url())) p.errors.push(`network request: ${r.url()}`); });
  await p.addInitScript((s) => { if (!localStorage.getItem('tml-settings')) localStorage.setItem('tml-settings', JSON.stringify(s)); }, { quality: 'low', motion: true, ...settings });
  await p.goto(file('dist/offline/TwoMilesLeft.html')); await p.waitForFunction(() => !!window.game, null, { timeout: 30000 });
  return p;
}
const spot = (p, site) => p.evaluate((id) => { const g = game, a = g.nav.access[id]; return g.stage.project(a, 0.5); }, site);
const act = (p, a, arg) => p.locator(`[data-act="${a}"]${arg === undefined ? '' : `[data-arg="${arg}"]`}`).first();

const scenarios = {
  async 'first trip, double click, save and reload mid-trip'(b) {
    const ctx = await b.newContext({ viewport: { width: 1100, height: 640 } }), p = await open(ctx);
    await act(p, 'begin').click(); await p.waitForTimeout(400);
    for (const s of ['bluedoor', 'neighbors', 'church']) { const q = await spot(p, s); check(await p.evaluate((q) => document.elementFromPoint(q.x, q.y)?.tagName === 'CANVAS', q), `${s} is not hidden behind a panel in the opening shot`); }
    const at = await spot(p, 'bluedoor'); await p.mouse.click(at.x, at.y);
    check(await p.evaluate(() => game.selected) === 'bluedoor', 'clicking Blue Door on the map selects it');
    await act(p, 'action').click(); await act(p, 'send').dblclick();
    check(await state(p, '(s) => s.commands.length') === 1, 'double click sent exactly one order');
    await act(p, 'speed', '0').click(); await p.evaluate(() => { while (!game.facts().carried) game.stepOnce(); });
    const mid = await state(p, '(s) => [s.tick, JSON.stringify(s)]');
    await act(p, 'modal', 'menu').click(); await act(p, 'save').click(); await p.waitForFunction(() => game.ui.saves.length > 0);
    await p.reload(); await p.waitForFunction(() => !!window.game && game.ui.saves.length > 0); await act(p, 'continue').click();
    check((await state(p, '(s) => JSON.stringify(s)')) === mid[1], 'reload in transit restores the same world');
    for (let i = 0; i < 4 && (await state(p, "(s) => s.units[0].steps.length")); i++) await act(p, 'skip').click();
    check(await state(p, '(s) => s.sites.church.stock.water') === 20, 'eight water arrived exactly once');
    check(await state(p, '(s) => s.sites.bluedoor.stock.water ?? 0') === 0, 'Blue Door is empty');
    await p.screenshot({ path: `${out}/first-trip.png` }); return p;
  },
  async 'pause and resume, drag a crew card, both openings'(b) {
    const ctx = await b.newContext({ viewport: { width: 1100, height: 640 } }), p = await open(ctx);
    await act(p, 'begin').click(); await p.waitForTimeout(400);
    const from = await p.locator('.crew[data-arg="repair"]').boundingBox(), to = await spot(p, 'neighbors');
    await p.mouse.move(from.x + 40, from.y + 20); await p.mouse.down(); await p.mouse.move(to.x, to.y, { steps: 4 }); await p.mouse.up();
    check(await p.evaluate(() => game.draft?.action.job === 'cart' && game.draft.crews[0] === 'repair'), 'dropping the repair crew on the Neighbors plans the cart');
    await p.keyboard.press('Escape'); await act(p, 'action').click(); await act(p, 'send').click();
    await p.keyboard.press('Space'); const t = await state(p, '(s) => s.tick'); await p.waitForTimeout(600);
    check(await state(p, '(s) => s.tick') === t, 'space pauses');
    await p.keyboard.press('3'); await p.waitForFunction((t) => game.state.tick > t, t, { timeout: 15000 });
    for (let i = 0; i < 5 && !(await state(p, '(s) => s.vehicles.cart')); i++) await act(p, 'skip').click();
    check(await state(p, '(s) => s.vehicles.cart') === 1, 'the cart is built before the water run: second valid opening');
    await act(p, 'modal', 'routes').click(); await act(p, 'route-start').waitFor(); await act(p, 'close').click();
    await act(p, 'report', 'well').click(); check(await p.evaluate(() => game.selected) === 'well', 'a radio report leads to its place'); return p;
  },
  async 'phone landscape, touch only, 150% text'(b) {
    const ctx = await b.newContext({ viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true }), p = await open(ctx, { text: 1.5 });
    await act(p, 'begin').tap(); await p.waitForTimeout(400);
    await act(p, 'report', 'towel').tap(); await act(p, 'action').tap();
    check(await p.evaluate(() => document.getElementById('draft').getBoundingClientRect().top >= document.getElementById('top').getBoundingClientRect().bottom), 'the order panel stays below the top bar'); await act(p, 'send').tap();
    check(await state(p, '(s) => s.commands.some((c) => c.cmd.kind === "haul")'), 'a crew can be sent by touch alone');
    const small = await p.evaluate(() => [...document.querySelectorAll('#ui button:not(#credit)')].filter((b) => { const r = b.getBoundingClientRect(); return r.width && (r.height < 43.5 || r.width < 43.5); }).map((b) => b.textContent.trim()));
    check(!small.length, `touch targets under 44 px: ${small}`);
    check(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'nothing overflows sideways');
    await p.screenshot({ path: `${out}/phone.png` }); return p;
  },
  async 'phone portrait: both leads in view, nothing covered'(b) {
    const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true }), p = await open(ctx);
    await act(p, 'begin').tap(); await p.waitForTimeout(400);
    for (const s of ['bluedoor', 'neighbors', 'church']) { const q = await spot(p, s); check(await p.evaluate((q) => document.elementFromPoint(q.x, q.y)?.tagName === 'CANVAS', q), `${s} is on screen and uncovered in the opening shot`); }
    await act(p, 'report', 'towel').tap(); await act(p, 'action').tap();
    const hits = await p.evaluate(() => { const r = (i) => document.getElementById(i).getBoundingClientRect(), d = r('draft'); return d.top < r('top').bottom || d.bottom > r('left').top; });
    check(!hits, 'the order panel overlaps neither bar'); await act(p, 'send').tap();
    check(await state(p, '(s) => s.commands.filter((c) => c.cmd.kind === "haul").length') === 1, 'exactly one order sent'); return p;
  },
  async 'the legacy viewer still opens on the same church'(b) {
    const p = await b.newPage(); p.errors = []; p.on('pageerror', (e) => p.errors.push(e.message)); await p.goto(file('legacy/Preview.html'));
    check(await p.locator('text=Church of the Crossroads').isVisible(), 'legacy title'); check(await p.locator('canvas').count() === 1, 'legacy canvas'); return p;
  },
};
(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROMIUM || undefined }); let bad = 0; const only = process.argv[2];
  await Promise.all(Object.entries(scenarios).filter(([n]) => !only || n.includes(only)).map(async ([name, f]) => {
    const t = Date.now();
    try { const p = await f(b); check(!p.errors.length, p.errors.join('; ')); console.log(`ok    ${name} (${((Date.now() - t) / 1000).toFixed(1)} s)`); } catch (e) { bad++; console.log(`FAIL  ${name}: ${e.message.split('\n').slice(0, 6).join(' | ')}`); }
  }));
  await b.close(); process.exit(bad ? 1 : 0);
})();
