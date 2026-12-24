import { Game } from './game';

const host = document.getElementById('world')!;
try {
  const game = new Game(host);
  // Tests drive the real game through this handle; it exposes nothing a player could not do.
  (window as unknown as { game: Game }).game = game;
} catch (e) {
  console.error(e);
  host.innerHTML = '<p style="padding:2rem;max-width:32rem">This game needs WebGL 2, and this browser could not start it. Try an up-to-date Chrome, Edge, Firefox or Safari with graphics acceleration switched on.</p>';
}
