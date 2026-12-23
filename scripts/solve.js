// Plays a stage by searching for button presses, to prove it can be finished.
// Usage: bun scripts/solve.js <stage 1-6> [small]    `small` never takes a blood bag.
// SAVE=<file> keeps the presses, also at every checkpoint. FROM=<file> starts by replaying such a file.
import { existsSync, readFileSync, writeFileSync } from "node:fs";

const stage = Number(process.argv[2] ?? 1);
const noBags = process.argv[3] === "small";
const { instance } = await WebAssembly.instantiate(readFileSync(new URL("../web/src/hemo.wasm", import.meta.url)));
const w = instance.exports;
const ROOM = 8192;
const out = w.blood_alloc(ROOM * 4, 16) >>> 0;
const mapAt = w.blood_alloc(32768, 16) >>> 0;
const HOLD = 10;
const LEFT = 1, RIGHT = 2, JUMP = 4, DOWN = 8;
const MOVES = [RIGHT, RIGHT | JUMP, 0, JUMP, LEFT, LEFT | JUMP, RIGHT | DOWN, LEFT | DOWN];
const TILE = 32;
const HEAD = 48;
/** How many positions to carry forward each moment, and how many moments without progress to allow. */
const WIDTH = Number(process.env.WIDTH ?? 160);
const PATIENCE = 200;
/** Ledges to pass on the way where the straight line to the next stop misleads the search, as column and row. */
const HINTS = { 2: [[12, 64], [17, 62], [21, 60], [15, 58], [19, 44], [13, 43], [7, 41], [22, 28], [8, 23], [20, 18], [8, 13]], 3: [[83, 14]], 5: [[172, 9]] };

const read = () => {
  const n = new Float32Array(w.memory.buffer, out, w.hemo_read(game, out, ROOM));
  return {
    x: n[2], y: n[3], big: n[7], phase: n[8], lives: n[10], iron: n[11], hoops: n[12], rescued: n[14], clock: n[15], grounded: n[17] === 1,
    vx: n[18], vy: n[19], flat: n[24], riding: n[25], armed: n[26], pulse: n[30], pulseLeft: n[31], mood: n[38], bossX: n[39], hits: n[42], bossSince: n[43], all: n,
  };
};
// A saved position is the stretch of memory the game uses. Playing at random first shows which stretch that is.
let base = new Int32Array(w.memory.buffer).slice();
let low = Infinity;
let high = 0;
function measure() {
  const now = new Int32Array(w.memory.buffer);
  for (let at = 0; at < now.length; at++) {
    if (now[at] === (base[at] ?? 0)) continue;
    low = Math.min(low, at);
    high = Math.max(high, at + 1);
  }
}
{
  const scratch = w.hemo_open(stage);
  for (let i = 0; i < 6000; i++) w.hemo_step(scratch, MOVES[Math.floor(i / 25) % MOVES.length]);
  w.hemo_read(scratch, out, ROOM);
  w.hemo_close(scratch);
  measure();
  low = Math.max(0, low - 4096);
  high = Math.min(w.memory.buffer.byteLength / 4, high + 4096);
}
const save = () => new Int32Array(w.memory.buffer, low * 4, high - low).slice();
const load = (state) => new Int32Array(w.memory.buffer, low * 4, high - low).set(state);
/** Fails loudly if the game ever writes outside the stretch, which would make every later position wrong. */
function checkStretch() {
  const [was, until] = [low, high];
  measure();
  if (low < was || high > until) throw new Error("The game used memory the search does not save");
}

const game = w.hemo_open(stage);
const width = w.hemo_map(game, mapAt, 32768);
const start = read();
const height = (() => {
  const all = new Uint8Array(w.memory.buffer, mapAt, 32768);
  let end = all.length;
  while (end > 0 && all[end - 1] === 0) end--;
  return end / 2 / width;
})();
const letters = new TextDecoder().decode(new Uint8Array(w.memory.buffer, mapAt, width * height).slice());
const letter = (c, r) => (c < 0 || c >= width || r >= height ? "#" : r < 0 ? "." : letters[r * width + c]);

/** Steps from every tile to the goal through open tiles; ledges only let the way up through. */
function distances(goal) {
  const far = new Float32Array(width * height).fill(Infinity);
  const from = [Math.min(width - 1, Math.floor(goal.x / TILE)), Math.max(0, Math.min(height - 1, Math.floor(goal.y / TILE)))];
  far[from[1] * width + from[0]] = 0;
  const queue = [from];
  for (let i = 0; i < queue.length; i++) {
    const [c, r] = queue[i];
    for (const [dc, dr] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const nc = c + dc, nr = r + dr;
      if (nc < 0 || nc >= width || nr < 0 || nr >= height || letter(nc, nr) === "#") continue;
      // The search runs backwards, so going up here is coming down onto the ledge.
      if (dr === -1 && "-=vu_%".includes(letter(c, r))) continue;
      const at = nr * width + nc;
      if (far[at] !== Infinity) continue;
      far[at] = far[r * width + c] + 1;
      queue.push([nc, nr]);
    }
  }
  return far;
}

const things = [];
for (let i = 0, at = HEAD + start.all[20] * 2; i < start.all[21]; i++, at += 7) things.push({ kind: start.all[at], x: start.all[at + 1], y: start.all[at + 2], i });
const used = (s, i) => s.all[HEAD + s.all[20] * 2 + i * 7 + 3] === 1;
const upwards = height > width;
const stops = [
  ...things.filter((t) => t.kind === 1).map((t) => ({ name: "hoop", x: t.x, y: t.y - 16, done: (s) => used(s, t.i) })),
  ...things.filter((t) => t.kind === 6).map((t) => ({ name: "checkpoint", x: t.x, y: t.y - 16, done: (s) => used(s, t.i) })),
  ...things.filter((t) => t.kind === 19).map((t) => ({ name: "B cell", x: t.x, y: t.y - 16, done: (s) => used(s, t.i) })),
  ...things.filter((t) => t.kind === 17).map((t) => ({ name: "neutrophil", x: t.x, y: t.y - 30, done: (s) => s.riding === 1 || s.y < t.y - 200 })),
  ...(HINTS[stage] ?? []).map(([c, r]) => ({ name: "ledge", x: (c + 0.5) * TILE, y: (r + 0.5) * TILE, done: (s) => (s.grounded || s.riding === 1) && Math.abs(s.x - (c + 0.5) * TILE) < 60 && s.y < (r + 1.1) * TILE && s.y > (r - (s.riding ? 4 : 1)) * TILE })),
].sort((a, b) => (upwards ? b.y - a.y : a.x - b.x));
const exit = things.find((t) => t.kind === 7);
if (start.all[37] > 0) {
  for (let left = start.hits - 1; left >= 0; left--) stops.push({ name: `boss, ${left} to go`, boss: true, x: start.bossX, y: start.all[41] - 40, done: (s) => s.hits <= left && s.mood !== 0 });
}
stops.push({ name: "exit", x: exit.x, y: exit.y - 20, done: (s) => s.phase === 2 });

for (const stop of stops) stop.far = distances(stop);

/** How far a position is from its next stop, in pixels. */
function away(s, stop) {
  if (stop.boss && s.mood > 0) return Math.abs(s.x - s.bossX) * 0.3 + (s.bossX === 0 ? 0 : Math.abs(s.y - stop.y) * 0.1);
  const c = Math.max(0, Math.min(width - 1, Math.floor(s.x / TILE)));
  const r = Math.max(0, Math.min(height - 1, Math.floor(s.y / TILE)));
  const tiles = stop.far[r * width + c];
  return (Number.isFinite(tiles) ? tiles * TILE : 9999) + Math.hypot(s.x - stop.x, s.y - stop.y) * 0.1;
}

function report(node) {
  const presses = [];
  for (let at = node; at.move !== undefined; at = at.from) presses.push(at.move);
  return presses.reverse();
}

const keep = (node) => writeFileSync(process.env.SAVE, JSON.stringify({ stage, hold: HOLD, presses: report(node) }));

let layer = [{ state: save(), stop: 0 }];
if (process.env.FROM && existsSync(process.env.FROM)) {
  // Played one press at a time so the stops on the way are counted too.
  for (const move of JSON.parse(readFileSync(process.env.FROM, "utf8")).presses) {
    const [node] = layer;
    let { stop } = node;
    for (let i = 0; i < HOLD; i++) w.hemo_step(game, move);
    while (stop < stops.length && stops[stop].done(read())) stop++;
    layer = [{ from: { ...node, state: undefined }, move, stop }];
  }
  layer[0].state = save();
}
let furthest = layer[0].stop;
let since = 0;
let nearest = { d: Infinity };
let winner;
while (!winner && since < PATIENCE) {
  since++;
  const seen = new Set();
  const next = [];
  for (const node of layer) {
    // Only positions that are carried forward get saved, by playing their last move again.
    if (!node.state) {
      load(node.from.state);
      for (let i = 0; i < HOLD; i++) w.hemo_step(game, node.move);
      node.state = save();
    }
    for (const move of MOVES) {
      load(node.state);
      for (let i = 0; i < HOLD; i++) w.hemo_step(game, move);
      const s = read();
      if (s.lives < start.lives || s.phase === 1 || s.phase === 3 || (noBags && s.big)) continue;
      let stop = node.stop;
      while (stop < stops.length && stops[stop].done(s)) stop++;
      if (stop > furthest) {
        console.log(`stage ${stage} ${stops[stop - 1].name} (${Math.floor(stops[stop - 1].x / TILE)},${Math.floor(stops[stop - 1].y / TILE)}): ${s.clock.toFixed(1)}s, iron ${s.iron}, big ${s.big}`);
        furthest = stop;
        since = 0;
        if (process.env.SAVE && stops[stop - 1].name === "checkpoint") keep({ from: node, move });
        nearest = { d: Infinity };
      }
      if (stop === stops.length) { winner = { from: node, move }; break; }
      const key = [stop, s.x / 9, s.y / 9, s.vx / 70, s.vy / 90, s.big, s.flat, s.hits].map(Math.round).join();
      if (seen.has(key)) continue;
      seen.add(key);
      const d = away(s, stops[stop]);
      if (stop === furthest && d < nearest.d) nearest = { d, x: s.x / TILE, y: s.y / TILE };
      next.push({ from: node, move, stop, d, place: `${stop},${Math.round(s.x / 24)},${Math.round(s.y / 24)}` });
    }
    if (winner) break;
  }
  // Most places go to the leaders, some to those one or two stops behind, in case the leaders are about to fall.
  next.sort((a, b) => a.d - b.d);
  const crowd = new Map();
  const old = layer;
  layer = [];
  for (const [behind, share] of [[0, 0.6], [1, 0.3], [2, 0.1]]) {
    let room = Math.ceil(WIDTH * share);
    for (const node of next) {
      if (room === 0) break;
      if (node.stop !== furthest - behind) continue;
      const count = crowd.get(node.place) ?? 0;
      if (count >= 4) continue;
      crowd.set(node.place, count + 1);
      layer.push(node);
      room--;
    }
  }
  for (const node of old) if (node.from) node.from.state = undefined;
  if (layer.length === 0) break;
  checkStretch();
}
if (!winner) {
  const stop = stops[furthest];
  console.error(`stage ${stage}: could not reach ${stop.name} at tile ${Math.floor(stop.x / TILE)},${Math.floor(stop.y / TILE)}; nearest ${nearest.x?.toFixed(1)},${nearest.y?.toFixed(1)}`);
  process.exit(1);
}
const end = read();
console.log(`stage ${stage} finished in ${end.clock.toFixed(1)}s with ${end.iron} of ${end.all[32]} iron and ${end.rescued} of ${end.all[33]} rescued`);
if (process.env.SAVE) keep(winner);

const fresh = w.hemo_open(stage);
for (const move of report(winner)) for (let i = 0; i < HOLD; i++) w.hemo_step(fresh, move);
const phase = new Float32Array(w.memory.buffer, out, w.hemo_read(fresh, out, ROOM))[8];
if (phase !== 2) { console.error(`stage ${stage}: the presses do not finish the stage when played again`); process.exit(1); }
console.log(`stage ${stage} finished again from the start with the same presses`);
