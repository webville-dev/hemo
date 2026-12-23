import antibody from "../assets/antibody.png";
import bacillus from "../assets/bacillus.png";
import bag from "../assets/bag.png";
import balloon from "../assets/balloon.png";
import bcell from "../assets/bcell.png";
import bridge from "../assets/bridge.png";
import bubble from "../assets/bubble.png";
import bumper from "../assets/bumper.png";
import cells from "../assets/cells.png";
import checkpoint from "../assets/checkpoint.png";
import clot from "../assets/clot.png";
import coin from "../assets/coin.png";
import complement from "../assets/complement.png";
import door from "../assets/door.png";
import ending from "../assets/ending.png";
import exit from "../assets/exit.png";
import face from "../assets/face.png";
import faceBig from "../assets/face-big.png";
import hoop from "../assets/hoop.png";
import icons from "../assets/icons.png";
import leech from "../assets/leech.png";
import logo from "../assets/logo.png";
import malaria from "../assets/malaria.png";
import map from "../assets/map.png";
import mosquito from "../assets/mosquito.png";
import muscle from "../assets/muscle.png";
import needle from "../assets/needle.png";
import neutrophil from "../assets/neutrophil.png";
import nursery from "../assets/nursery.png";
import oxygen from "../assets/oxygen.png";
import platelet from "../assets/platelet.png";
import proboscis from "../assets/proboscis.png";
import puddle from "../assets/puddle.png";
import pump from "../assets/pump.png";
import redcell from "../assets/redcell.png";
import scab from "../assets/scab.png";
import sickle from "../assets/sickle.png";
import sign from "../assets/sign.png";
import splash from "../assets/splash.png";
import spring from "../assets/spring.png";
import staph from "../assets/staph.png";
import staphSmall from "../assets/staph-small.png";
import stemcell from "../assets/stemcell.png";
import strep from "../assets/strep.png";
import ui from "../assets/ui.png";
import valve from "../assets/valve.png";
import valveWeak from "../assets/valve-weak.png";
import virus from "../assets/virus.png";
import waterfall from "../assets/waterfall.png";
import web from "../assets/web.png";
import wormBody from "../assets/hookworm-body.png";
import wormHead from "../assets/hookworm-head.png";
import marrowSky from "../assets/sky.png";
import marrowFar from "../assets/far.png";
import marrowNear from "../assets/near.png";
import marrowBone from "../assets/bone.png";
import marrowTerrain from "../assets/terrain.png";
import marrowLedge from "../assets/ledge.png";
import marrowMoss from "../assets/moss.png";
import veinsSky from "../assets/veins/sky.png";
import veinsFar from "../assets/veins/far.png";
import veinsNear from "../assets/veins/near.png";
import veinsBone from "../assets/veins/bone.png";
import veinsTerrain from "../assets/veins/terrain.png";
import veinsLedge from "../assets/veins/ledge.png";
import veinsMoss from "../assets/veins/moss.png";
import heartSky from "../assets/heart/sky.png";
import heartFar from "../assets/heart/far.png";
import heartNear from "../assets/heart/near.png";
import heartBone from "../assets/heart/bone.png";
import heartTerrain from "../assets/heart/terrain.png";
import heartLedge from "../assets/heart/ledge.png";
import heartMoss from "../assets/heart/moss.png";
import lungsSky from "../assets/lungs/sky.png";
import lungsFar from "../assets/lungs/far.png";
import lungsNear from "../assets/lungs/near.png";
import lungsBone from "../assets/lungs/bone.png";
import lungsTerrain from "../assets/lungs/terrain.png";
import lungsLedge from "../assets/lungs/ledge.png";
import lungsMoss from "../assets/lungs/moss.png";
import arteriesSky from "../assets/arteries/sky.png";
import arteriesFar from "../assets/arteries/far.png";
import arteriesNear from "../assets/arteries/near.png";
import arteriesBone from "../assets/arteries/bone.png";
import arteriesTerrain from "../assets/arteries/terrain.png";
import arteriesLedge from "../assets/arteries/ledge.png";
import arteriesMoss from "../assets/arteries/moss.png";
import capillariesSky from "../assets/capillaries/sky.png";
import capillariesFar from "../assets/capillaries/far.png";
import capillariesNear from "../assets/capillaries/near.png";
import capillariesBone from "../assets/capillaries/bone.png";
import capillariesTerrain from "../assets/capillaries/terrain.png";
import capillariesLedge from "../assets/capillaries/ledge.png";
import capillariesMoss from "../assets/capillaries/moss.png";
import woundSky from "../assets/wound/sky.png";
import woundFar from "../assets/wound/far.png";
import woundNear from "../assets/wound/near.png";
import woundBone from "../assets/wound/bone.png";
import woundTerrain from "../assets/wound/terrain.png";
import woundLedge from "../assets/wound/ledge.png";
import woundMoss from "../assets/wound/moss.png";

/** Every sheet with the size of one frame. `art/STAGE-ASSETS.md` and `art/ASSET-BRIEF.md` list what each frame shows. */
const SHEETS = {
  antibody: [antibody, 20, 20],
  bacillus: [bacillus, 48, 36],
  bag: [bag, 28, 34],
  balloon: [balloon, 64, 48],
  bcell: [bcell, 40, 40],
  bridge: [bridge, 32, 20],
  bubble: [bubble, 64, 32],
  bumper: [bumper, 32, 32],
  cells: [cells, 64, 48],
  checkpoint: [checkpoint, 32, 64],
  clot: [clot, 96, 96],
  coin: [coin, 16, 16],
  complement: [complement, 36, 36],
  door: [door, 32, 96],
  ending: [ending, 640, 360],
  exit: [exit, 64, 96],
  face: [face, 22, 14],
  faceBig: [faceBig, 34, 22],
  hoop: [hoop, 36, 84],
  icons: [icons, 16, 16],
  leech: [leech, 32, 72],
  logo: [logo, 360, 120],
  malaria: [malaria, 44, 36],
  map: [map, 640, 360],
  mosquito: [mosquito, 128, 96],
  muscle: [muscle, 32, 64],
  needle: [needle, 24, 48],
  neutrophil: [neutrophil, 56, 44],
  nursery: [nursery, 96, 96],
  oxygen: [oxygen, 96, 96],
  platelet: [platelet, 32, 32],
  proboscis: [proboscis, 16, 128],
  puddle: [puddle, 96, 40],
  pump: [pump, 64, 40],
  redcell: [redcell, 64, 32],
  scab: [scab, 32, 32],
  sickle: [sickle, 48, 48],
  sign: [sign, 64, 48],
  splash: [splash, 64, 24],
  spring: [spring, 64, 40],
  staph: [staph, 48, 56],
  staphSmall: [staphSmall, 28, 28],
  stemcell: [stemcell, 64, 72],
  strep: [strep, 24, 24],
  ui: [ui, 16, 16],
  valve: [valve, 96, 40],
  valveWeak: [valveWeak, 96, 40],
  virus: [virus, 40, 40],
  waterfall: [waterfall, 48, 96],
  web: [web, 64, 40],
  wormBody: [wormBody, 32, 32],
  wormHead: [wormHead, 48, 48],
} as const;
export type SheetName = keyof typeof SHEETS;

/** What a stage is painted with. The veins are a climb, so their scenery repeats upwards instead of sideways. */
const THEMES = {
  marrow: { sky: marrowSky, far: marrowFar, near: marrowNear, bone: marrowBone, terrain: marrowTerrain, ledge: marrowLedge, moss: marrowMoss },
  veins: { sky: veinsSky, far: veinsFar, near: veinsNear, bone: veinsBone, terrain: veinsTerrain, ledge: veinsLedge, moss: veinsMoss },
  heart: { sky: heartSky, far: heartFar, near: heartNear, bone: heartBone, terrain: heartTerrain, ledge: heartLedge, moss: heartMoss },
  lungs: { sky: lungsSky, far: lungsFar, near: lungsNear, bone: lungsBone, terrain: lungsTerrain, ledge: lungsLedge, moss: lungsMoss },
  arteries: { sky: arteriesSky, far: arteriesFar, near: arteriesNear, bone: arteriesBone, terrain: arteriesTerrain, ledge: arteriesLedge, moss: arteriesMoss },
  capillaries: { sky: capillariesSky, far: capillariesFar, near: capillariesNear, bone: capillariesBone, terrain: capillariesTerrain, ledge: capillariesLedge, moss: capillariesMoss },
  wound: { sky: woundSky, far: woundFar, near: woundNear, bone: woundBone, terrain: woundTerrain, ledge: woundLedge, moss: woundMoss },
} as const;
export type ThemeName = keyof typeof THEMES;
export type ThemePart = keyof (typeof THEMES)["marrow"];
/** Frame sizes of the parts that come in several pieces. */
const PIECES = { terrain: [32, 32], ledge: [32, 24], moss: [32, 24] } as const;
export type PieceName = keyof typeof PIECES;

async function loadImage(url: string): Promise<HTMLImageElement> {
  const image = new Image();
  image.src = url;
  await image.decode();
  return image;
}

export class Sprites {
  #sheets: Map<string, HTMLImageElement>;
  #themes: Map<string, HTMLImageElement>;

  private constructor(sheets: Map<string, HTMLImageElement>, themes: Map<string, HTMLImageElement>) {
    this.#sheets = sheets;
    this.#themes = themes;
  }

  /** Loads every picture, telling `onProgress` how much is done, from 0 to 1. */
  static async load(onProgress: (share: number) => void): Promise<Sprites> {
    const sheets = Object.entries(SHEETS).map(([name, [url]]) => [name, url] as const);
    const themes = Object.entries(THEMES).flatMap(([theme, parts]) => Object.entries(parts).map(([part, url]) => [`${theme}/${part}`, url] as const));
    let done = 0;
    const load = async ([name, url]: readonly [string, string]) => {
      const image = await loadImage(url);
      onProgress(++done / (sheets.length + themes.length));
      return [name, image] as const;
    };
    const [sheetImages, themeImages] = await Promise.all([Promise.all(sheets.map(load)), Promise.all(themes.map(load))]);
    return new Sprites(new Map(sheetImages), new Map(themeImages));
  }

  /** Draws one frame with its top left corner at (x, y). */
  draw(g: CanvasRenderingContext2D, name: SheetName, frame: number, x: number, y: number, flip = false): void {
    const [, width, height] = SHEETS[name];
    this.#frame(g, this.#sheets.get(name), width, height, frame, x, y, flip);
  }

  /** Draws a frame standing on the ground at `y`, centred on `x`. */
  stand(g: CanvasRenderingContext2D, name: SheetName, frame: number, x: number, y: number, flip = false): void {
    const [, width, height] = SHEETS[name];
    this.draw(g, name, frame, x - width / 2, y - height, flip);
  }

  /** Draws a frame with its middle at (x, y), turned by `angle`. */
  turned(g: CanvasRenderingContext2D, name: SheetName, frame: number, x: number, y: number, angle: number, flip = false): void {
    const [, width, height] = SHEETS[name];
    g.save();
    g.translate(Math.round(x), Math.round(y));
    g.rotate(angle);
    this.draw(g, name, frame, -width / 2, -height / 2, flip);
    g.restore();
  }

  piece(g: CanvasRenderingContext2D, theme: ThemeName, name: PieceName, frame: number, x: number, y: number): void {
    const [width, height] = PIECES[name];
    this.#frame(g, this.#themes.get(`${theme}/${name}`), width, height, frame, x, y, false);
  }

  /** A whole picture of a theme, such as its sky. */
  picture(theme: ThemeName, part: ThemePart): HTMLImageElement {
    const image = this.#themes.get(`${theme}/${part}`);
    if (!image) throw new Error(`There is no ${part} for ${theme}`);
    return image;
  }

  #frame(g: CanvasRenderingContext2D, image: HTMLImageElement | undefined, width: number, height: number, frame: number, x: number, y: number, flip: boolean): void {
    if (!image) return;
    const left = Math.round(x);
    const top = Math.round(y);
    if (!flip) {
      g.drawImage(image, frame * width, 0, width, height, left, top, width, height);
      return;
    }
    g.save();
    g.translate(left + width, top);
    g.scale(-1, 1);
    g.drawImage(image, frame * width, 0, width, height, 0, 0, width, height);
    g.restore();
  }
}
