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
  // Settings go in from the page itself, then it loads again. An init script that reads localStorage makes Chromium return empty storage on some reloads, even on a blank page.
  const url = file('dist/offline/TwoMilesLeft.html') + (settings.nights ? '' : '#dispatch'); await p.goto(url);
  await p.evaluate((s) => { localStorage.setItem('tml-settings', JSON.stringify(s)); localStorage.setItem('tml-prefs', JSON.stringify({ quality: 'low', sound: false, ...(s.prefs ?? {}) })); }, { quality: 'low', motion: true, ...settings });
  await p.reload(); await p.waitForFunction(() => !!window.game, null, { timeout: 30000 });
  return p;
}
const spot = (p, site) => p.evaluate((id) => { const g = game, a = g.nav.access[id]; return g.stage.project(a, 0.5); }, site);
const act = (p, a, arg) => p.locator(`[data-act="${a}"]${arg === undefined ? '' : `[data-arg="${arg}"]`}`).first();

// Seven Nights: what a player does, by mouse or finger.
const hit = (p, a, v) => p.locator(`[data-a="${a}"]${v === undefined ? '' : `[data-v="${v}"]`}`).first();
const tapHouse = async (p, touch, pick) => { const q = await p.evaluate(`(() => { const b = (${pick})(game); const c = game.where(b); const r = game.stage.project(c, 4); return { b, x: r.x, y: r.y, top: document.elementFromPoint(r.x, r.y)?.tagName }; })()`); check(q.top === 'CANVAS', `building ${q.b} is not behind a panel (${q.top} at ${Math.round(q.x)}, ${Math.round(q.y)})`); await (touch ? p.touchscreen.tap(q.x, q.y) : p.mouse.click(q.x, q.y)); return q.b; };
const run = (p, until) => p.evaluate(`(() => { let i = 0; const f = ${until}; while (!f(game.state) && i++ < 2500) { if (game.film) game.act('skip', ''); if (game.state.event) game.do({ k: 'answer', a: 1 }) || game.do({ k: 'answer', a: 0 }); game.stepOnce(); } if (game.film) game.act('skip', ''); game.draw(); return f(game.state); })()`);
const settled = async (p) => { let a = ''; for (let i = 0; i < 40; i++) { await p.waitForTimeout(250); const b = await p.evaluate(() => { const r = game.stage.rig; return [r.dist, r.target.x, r.target.z, r.pitch].map((n) => n.toFixed(0)).join(); }); if (a === b && i > 2) return; a = b; } };
/** Past the opening, the questions and the house, to the first morning. */
const morning = async (p, touch) => { const go = async (a, v) => (touch ? hit(p, a, v).tap() : hit(p, a, v).click()); await go('story'); check(await p.evaluate(() => game.film?.name === 'prologue'), 'the story opens on its opening'); await go('skip'); await go('met'); await go('later'); };
const small = (p) => p.evaluate(() => [...document.querySelectorAll('#hold button')].filter((b) => { const r = b.getBoundingClientRect(); return r.width && (r.height < 43.5 || r.width < 43.5); }).map((b) => b.textContent.trim() || b.ariaLabel));

const scenarios = {
  async 'nights: search, build, hold, draw, reload'(b) {
    const ctx = await b.newContext({ viewport: { width: 1280, height: 720 } }), p = await open(ctx, { nights: true });
    await morning(p); await hit(p, 'speed', '0').click(); await settled(p);
    const h = await tapHouse(p, false, '(g) => g.near()[0]'); check((await state(p, '(s) => s.jobs.map((j) => j.b)')).includes(h), 'one click sends a crew to the house');
    check(await run(p, `(s) => s.searched.includes(${h})`), 'the crew gets there and searches it');
    const scrap = await state(p, '(s) => s.scrap'); await p.evaluate(() => { const g = game, d = { north: [0, 1], east: [1, 0], south: [0, -1], west: [-1, 0] }[g.state.side]; g.stage.rig.fly([d[0] * 190, d[1] * 190], 260, false, 0, 0.9); g.stage.rig.snap(); }); await hit(p, 'tool', 'lamp').click();
    let built = false; for (const [x, y] of [[700, 400], [760, 430], [600, 350], [820, 420], [640, 480], [560, 420]]) { await p.mouse.click(x, y); if (await state(p, "(s) => s.jobs.some((j) => j.kind === 'lamp')")) { built = true; break; } }
    check(built, 'a lamp post can be placed'); check(await state(p, '(s) => s.scrap') === scrap - 4, 'it costs 4 scrap once'); if (await p.evaluate(() => game.tool)) await p.keyboard.press('Escape');
    check(await run(p, "(s) => s.things.some((t) => t.kind === 'lamp')"), 'and it gets built'); await hit(p, 'dusk').click(); check(await run(p, "(s) => s.phase === 'night' && s.things[0].hp < 0.6 * 100"), 'the white wears down a light at the edge');
    const w = await state(p, '(s) => [s.power, s.things[0].hp]'); await hit(p, 'weak').click(); const w2 = await state(p, '(s) => [s.power, s.things[0].hp]'); check(w2[0] === w[0] - 1 && w2[1] > w[1], 'feeding costs one power and brings it back');
    check(await run(p, "(s) => s.phase === 'dawn'"), 'dawn comes'); await p.screenshot({ path: `${out}/nights-dawn.png` }); await p.locator('.cards button').first().click(); check(await state(p, '(s) => s.day === 2 && s.cards.length === 1'), 'one card drawn, day two begins');
    const before = await state(p, '(s) => JSON.stringify(s.things)'); await p.reload(); await p.waitForFunction(() => !!window.game); await hit(p, 'continue').click(); check((await state(p, '(s) => JSON.stringify(s.things)')) === before, 'a reload keeps the city'); return p;
  },
  async 'nights: build freely, light, name and paint a house'(b) {
    const ctx = await b.newContext({ viewport: { width: 1280, height: 720 } }), p = await open(ctx, { nights: true });
    await hit(p, 'free').click(); await settled(p); const h = await tapHouse(p, false, '(g) => [...Array(858).keys()].find((b) => { const c = g.where(b), q = g.stage.project(c, 4); return Math.hypot(...c) > 40 && Math.hypot(...c) < 150 && g.building(q.x, q.y) === b && document.elementFromPoint(q.x, q.y)?.tagName === "CANVAS"; })'); check(await p.evaluate(() => game.sel?.b) === h, 'a click opens the house');
    await hit(p, 'paint').click(); check(!!(await state(p, `(s) => s.paint[${h}]`)), 'painted'); await p.locator('#h-info input').fill('Casa <i>Rosa</i>'); await hit(p, 'mine').click(); check(await state(p, "(s) => s.mine.name") === 'Casa <i>Rosa</i>', 'named'); check(await p.locator('#h-info h3 i').count() === 0, 'a name is only ever text');
    await hit(p, 'home').click(); check(await run(p, `(s) => s.things.some((t) => t.b === ${h})`), 'lit'); await hit(p, 'modal', 'streets').click(); await p.locator('.list button', { hasText: 'Lois Lane' }).click(); check(await p.evaluate(() => game.modal === null), 'the street finder flies there');
    await p.screenshot({ path: `${out}/nights-free.png` }); return p;
  },
  async 'nights: phone portrait by touch'(b) {
    const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true }), p = await open(ctx, { nights: true });
    check(!(await small(p)).length, 'title targets are at least 44 px'); await morning(p, true); await hit(p, 'speed', '0').tap(); await settled(p);
    const h = await tapHouse(p, true, '(g) => g.near().find((b) => { const q = g.stage.project(g.where(b), 4); return document.elementFromPoint(q.x, q.y)?.tagName === "CANVAS"; }) ?? g.near()[0]'); check((await state(p, '(s) => s.jobs.map((j) => j.b)')).includes(h), 'a tap sends a crew');
    const s = await small(p); check(!s.length, `touch targets under 44 px: ${s}`); check(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'nothing overflows sideways');
    await hit(p, 'close').tap(); await hit(p, 'tool', 'lamp').tap(); await p.touchscreen.tap(195, 480); check(await p.evaluate(() => game.tool !== null || game.state.jobs.some((j) => j.kind === 'lamp')), 'a tap places or explains'); await p.screenshot({ path: `${out}/nights-phone.png` }); return p;
  },
  async 'nights: larger text and a short landscape phone'(b) {
    const ctx = await b.newContext({ viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true }), p = await open(ctx, { nights: true, prefs: { text: 1.2 } });
    await morning(p, true); await p.waitForTimeout(500); const s = await small(p); check(!s.length, `touch targets under 44 px: ${s}`); check(await p.evaluate(() => { const r = (i) => document.getElementById(i).getBoundingClientRect(); return r('h-mid').right <= r('h-stock').left && r('h-goal').bottom <= innerHeight; }), 'the bars do not collide'); await p.screenshot({ path: `${out}/nights-landscape.png` }); return p;
  },

  async 'nights: the opening plays through, then asks who you are and which house is yours'(b) {
    const ctx = await b.newContext({ viewport: { width: 1280, height: 720 } }), p = await open(ctx, { nights: true, prefs: { sound: true } });
    await hit(p, 'story').click(); const said = await p.evaluate(() => { const f = game.film, all = new Set(), hand = f.hand, voice = hand.voice; hand.voice = (id) => all.add(id); let n = 0; while (!f.over && n++ < 2000) f.update(0.1); hand.voice = voice; return { all: [...all], len: f.time }; });
    check(said.all.length === 9 && said.len > 60 && said.len < 100, `every line is spoken once in about a minute and a quarter (${said.all.length}, ${said.len})`);
    await hit(p, 'role', 'map').click(); await p.locator('#h-modal input').fill('Rosa <b>'); await hit(p, 'met').click(); check(await state(p, "(s) => s.role === 'map' && s.name === 'Rosa <b>'"), 'the game knows who is playing');
    const h = await tapHouse(p, false, "(g) => [...Array(858).keys()].find((b) => { const c = g.where(b), q = g.stage.project(c, 4); return Math.hypot(...c) > 120 && q.y < 480 && q.y > 60 && g.building(q.x, q.y) === b && document.elementFromPoint(q.x, q.y)?.tagName === 'CANVAS'; })");
    await p.locator('#h-info input').fill('Our house'); await hit(p, 'mine').click(); check(await state(p, `(s) => s.mine.b === ${h} && s.day === 1`), 'a house is chosen and the first day begins');
    await p.waitForFunction(() => game.sound.score?.now.live.includes('day') && game.sound.score.now.speaking, null, { timeout: 20000 }); await p.waitForFunction(() => /Fifteen of us/.test(document.getElementById('h-radio').textContent), null, { timeout: 25000 });
    await run(p, "(s) => s.phase === 'night'"); await p.waitForFunction(() => game.sound.score.now.live.includes('night') && game.sound.score.now.live.includes('danger'), null, { timeout: 20000 }); await hit(p, 'bell').click(); check(await state(p, '(s) => s.rung && s.bell > 0'), 'the bell rings once'); check(await hit(p, 'bell').isDisabled(), 'and only once'); return p;
  },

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
  let bad = 0; const only = process.argv[2];
  // Three at a time, each in its own browser. Pages in one browser share a single drawing process, and without a graphics card they starve each other.
  const queue = Object.entries(scenarios).filter(([n]) => !only || n.includes(only)), one = async ([name, f]) => {
    const t = Date.now(), b = await chromium.launch({ executablePath: process.env.CHROMIUM || undefined });
    try { const p = await f(b); check(!p.errors.length, p.errors.join('; ')); console.log(`ok    ${name} (${((Date.now() - t) / 1000).toFixed(1)} s)`); } catch (e) { bad++; console.log(`FAIL  ${name}: ${e.message.split('\n').slice(0, 6).join(' | ')}`); }
    await b.close();
  };
  await Promise.all([0, 1, 2].map(async () => { while (queue.length) await one(queue.shift()); }));
  process.exit(bad ? 1 : 0);
})();
