import type { ThemeName } from "./sprites.ts";

export type SignName = "move" | "jump" | "squeeze" | "squirt" | "up";
type Stage = {
  name: string;
  /** Themes in order, each used from its column onwards. */
  themes: readonly { from: number; theme: ThemeName }[];
  /** What each signpost shows, from left to right. */
  signs: readonly SignName[];
  boss?: string;
};

export const STAGES: readonly Stage[] = [
  { name: "BONE MARROW", themes: [{ from: 0, theme: "marrow" }], signs: ["move", "jump", "squeeze"] },
  { name: "VEINS", themes: [{ from: 0, theme: "veins" }], signs: ["up"] },
  { name: "HEART", themes: [{ from: 0, theme: "heart" }], signs: [], boss: "HOOKWORM" },
  { name: "LUNGS", themes: [{ from: 0, theme: "lungs" }], signs: ["squirt"] },
  { name: "CAPILLARIES", themes: [{ from: 0, theme: "arteries" }, { from: 96, theme: "capillaries" }], signs: ["squeeze"] },
  { name: "THE WOUND", themes: [{ from: 0, theme: "wound" }], signs: [], boss: "MOSQUITO" },
];

export function stageAt(number: number): Stage {
  const stage = STAGES[number - 1];
  if (!stage) throw new Error(`There is no stage ${number}`);
  return stage;
}

/** Which theme paints a column of a stage. */
export function themeAt(number: number, col: number): ThemeName {
  let found: ThemeName = "marrow";
  for (const { from, theme } of stageAt(number).themes) if (col >= from) found = theme;
  return found;
}
