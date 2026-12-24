# Implementing the Crossroads game base

Read README.md and main.js. Preserve the existing district and its attribution. Use Three.js for the world, DOM for menus and Vite for build. Keep simulation independent of drawing. Do not fetch live geographic data during gameplay.

## Coordinates and identity

The 1100 m square has origin at the base. district.json stores origin as longitude, latitude. Local polygon ring and road points are [east, north] in meters. Three.js position is [east, altitude, -north]. For Phaser 2D use [east + 550, 550 - north] times pixels per meter. Each building ring closes implicitly. The reviewed base key is crossroads. Other IDs are local to this snapshot. Do not assume stable IDs after regeneration. Road IDs may repeat on clipped segments.

## First playable milestone when requested

1. Keep the orange building selectable. Store base state separately under its ID. Add a compact base panel and focus button. Keep app state independent of camera zoom.
2. Build a 2 m occupancy grid from polygon interiors and edges. Inflate obstacles by player radius, block the map boundary and forbid diagonal corner cutting. Pick the nearest walkable cell outside the base for a placeholder spawn. Use A* for tap-to-move. Reject goals inside buildings. Distinguish camera drags from taps.
3. Add a fixed-step simulation with requestAnimationFrame rendering while moving. Keep the merged static meshes. Test return to the base, blocked destinations, camera reset, mobile touch and refresh. Run npm run build and node pack.mjs after changes.
4. For a detailed campus, accept an optional custom GLB in meters centered at the origin. Replace only the orange visual mesh, retain selection and update collision separately. Confirm roof sections and doors with user-supplied references before modeling. Avoid inventing interiors.
