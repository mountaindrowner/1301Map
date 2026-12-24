/** Balance report for Seven Nights: npm run nights */
import { district } from '../src/geo/geo';
import { Nav } from '../src/geo/nav';
import { type Style, play } from '../src/hold/bot';
import { type Level, ROAD, burns, clear, homes, roadLit } from '../src/hold/sim';
const nav = new Nav(district), long = process.argv.includes('-v');
console.log('road markers', ROAD.length, ROAD[0], ROAD.at(-1));
const only = process.argv.find((a) => ['easy', 'normal', 'hard'].includes(a));
for (const level of (only ? [only] : ['easy', 'normal', 'hard']) as Level[]) for (const style of ['idle', 'greedy', 'lamps', 'homes'] as Style[]) {
  const ends: string[] = [];
  for (const seed of [617, 1, 2]) {
    const s = play(nav, style, { seed, level }, long && seed === 617 && level === 'normal' ? (s) => console.log(`   day ${s.day} ${s.phase} side ${s.side} clear ${clear(s)} people ${s.people} homes ${homes(s).length} things ${s.things.length} | r ${s.rations} s ${s.scrap} p ${s.power} burn ${burns(s)} | ${JSON.stringify(s.dawn)} road ${roadLit(s, true).toFixed(2)} church ${s.church | 0} searched ${s.tally.searched}`) : undefined);
    ends.push(`${s.phase}@${s.day} ${clear(s)}b ${s.people}p`);
  }
  console.log(level.padEnd(7), style.padEnd(7), ends.join(' | '));
}
