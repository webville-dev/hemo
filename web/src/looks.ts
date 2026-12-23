import type { Look } from "./liquid.ts";

/** Hemo's colours, each opened by the iron collected over all stages. */
export const LOOKS: readonly { name: string; iron: number; look: Look }[] = [
  { name: "RUBY", iron: 0, look: { outline: [74, 12, 38], deep: [150, 12, 40], body: [224, 24, 48], light: [255, 84, 92] } },
  { name: "PLASMA", iron: 60, look: { outline: [98, 52, 12], deep: [206, 128, 20], body: [246, 184, 46], light: [255, 224, 122] } },
  { name: "PLATELET", iron: 120, look: { outline: [62, 26, 84], deep: [122, 70, 168], body: [170, 116, 216], light: [214, 176, 246] } },
  { name: "IRON", iron: 180, look: { outline: [34, 40, 58], deep: [92, 106, 130], body: [146, 162, 184], light: [208, 220, 232] } },
  { name: "GOLD", iron: 240, look: { outline: [92, 40, 6], deep: [214, 120, 0], body: [255, 196, 0], light: [255, 244, 170] } },
];
