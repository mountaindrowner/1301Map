/** Folds the production build into one HTML file that runs from disk with no server and no network. */
import fs from 'node:fs';
let html = fs.readFileSync('dist/index.html', 'utf8');
const used = [];
html = html.replace(/<script type="module"[^>]*src="\.\/(.+?)"><\/script>/, (_, f) => { used.push(f); return ''; })
  .replace(/<link rel="stylesheet"[^>]*href="\.\/(.+?)">/, (_, f) => `<style>${fs.readFileSync(`dist/${f}`, 'utf8')}</style>`);
const js = fs.readFileSync(`dist/${used[0]}`, 'utf8').replaceAll('</script', '<\\/script');
html = html.replace('</body>', () => `<script type="module">${js}</script></body>`);
if (/(src|href)="\.\//.test(html)) throw new Error('something was left outside the file');
fs.mkdirSync('dist/offline', { recursive: true });
fs.writeFileSync('dist/offline/TwoMilesLeft.html', html);
for (const f of ['legacy/THREE-LICENSE.txt', 'legacy/district.json']) fs.copyFileSync(f, `dist/offline/${f.split('/')[1]}`);
fs.copyFileSync('docs/map-provenance.md', 'dist/offline/MAP-CREDITS.md');
console.log(`dist/offline/TwoMilesLeft.html ${(html.length / 1e6).toFixed(2)} MB`);
