const host = document.getElementById('world')!;
try {
  // Seven Nights is the front door. The first game, a single evening of dispatching, lives behind #dispatch.
  const game = location.hash === '#dispatch' ? new (await import('./game')).Game(host) : new (await import('./hold/game')).Nights(host);
  // Tests drive the real game through this handle; it exposes nothing a player could not do.
  (window as unknown as { game: unknown }).game = game;
} catch (e) {
  console.error(e);
  host.innerHTML = '<p style="padding:2rem;max-width:32rem;color:#f3ead6;font:16px sans-serif">This game needs WebGL 2, and this browser could not start it. Try an up-to-date Chrome, Edge, Firefox or Safari with graphics acceleration switched on.</p>';
}
export {};
