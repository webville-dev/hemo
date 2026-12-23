/** The trailer runs on the beat: every cut, hit and note is placed by counting beats. */
export const FPS = 60;
export const BEAT = 60 / 160;
export const BAR = 4;
/** The whole trailer, in beats. */
export const LENGTH = 45 * BAR;
export const FRAMES = Math.round(LENGTH * BEAT * FPS);

/** The first beat of each part, shared by the picture and the music. */
export const PART = { intro: 0, splat: 12, title: 16, verbs: 24, stages: 40, cast: 88, bosses: 104, losing: 120, over: 128, frozen: 132, again: 136, end: 168 } as const;
