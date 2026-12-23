/**
 * Makes the trailer. `bun trailer/make.ts` renders everything to `trailer/build/hemo-launch-trailer.mp4`.
 * `score` only makes the music, `film` reuses the last music, `sheet <from> <to> [columns] [rows] [name]` puts frames on one picture.
 */
import { mkdir } from "node:fs/promises";
import { join, normalize } from "node:path";
import page from "./index.html";
import { FPS, FRAMES } from "./time.ts";

const HERE = import.meta.dir;
const BUILD = join(HERE, "build");
const WORKERS = 8;
const SCALE = 3;
const OUT = join(BUILD, "hemo-launch-trailer.mp4");

const encoders = new Map<string, Bun.Subprocess<"pipe", "ignore", "inherit">>();

function encoder(part: string) {
  const running = encoders.get(part);
  if (running) return running;
  // Lossless at the game's own size; the last step enlarges it.
  const started = Bun.spawn(
    ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", "640x360", "-r", String(FPS), "-i", "-",
      "-c:v", "libx264rgb", "-qp", "0", "-preset", "ultrafast", "-threads", "1", join(BUILD, `part-${part}.mkv`)],
    { stdin: "pipe", stdout: "ignore", stderr: "inherit" },
  );
  encoders.set(part, started);
  return started;
}

/** Opens a page without a window and waits until it says it has finished. */
function open(url: string, profile: string): Promise<void> {
  return new Promise((done, fail) => {
    const browser = Bun.spawn(
      ["chromium", "--headless=new", "--disable-gpu", "--no-first-run", `--user-data-dir=${join(BUILD, "profiles", profile)}`, "--remote-debugging-port=0", url],
      { stdout: "ignore", stderr: "ignore" },
    );
    waiting.set(profile, (error) => {
      browser.kill();
      if (error) fail(new Error(error));
      else done();
    });
  });
}
const waiting = new Map<string, (error?: string) => void>();
const whose = (request: Request) => new URL(request.headers.get("referer") ?? "http://x/").searchParams.get("profile") ?? "";

function buildFile(path: string): Response {
  const full = normalize(join(BUILD, path));
  return full.startsWith(BUILD) ? new Response(Bun.file(full)) : new Response(null, { status: 404 });
}

const server = Bun.serve({
  port: 0,
  hostname: "127.0.0.1",
  maxRequestBodySize: 1024 ** 3,
  idleTimeout: 0,
  development: false,
  routes: {
    "/": page,
    "/build/*": (request) => buildFile(new URL(request.url).pathname.slice("/build/".length)),
    "/runs/*": (request) => new Response(Bun.file(join(HERE, "runs", normalize(new URL(request.url).pathname.slice("/runs/".length)))),),
    "/frames/:part": async (request) => {
      const { stdin } = encoder(request.params.part);
      stdin.write(await request.arrayBuffer());
      await stdin.flush();
      return new Response();
    },
    "/score": async (request) => {
      await Bun.write(join(BUILD, "score.wav"), await request.arrayBuffer());
      return new Response();
    },
    "/sheet/:name": async (request) => {
      await Bun.write(join(BUILD, `${request.params.name}.png`), await request.arrayBuffer());
      return new Response();
    },
    "/done": (request) => {
      waiting.get(whose(request))?.();
      return new Response();
    },
    "/failed": async (request) => {
      waiting.get(whose(request))?.(await request.text());
      return new Response();
    },
  },
});

function run(job: string, name: string, more: Record<string, string | number> = {}): Promise<void> {
  const profile = `${job}-${name}`;
  const query = new URLSearchParams({ job, profile, name, ...Object.fromEntries(Object.entries(more).map(([key, value]) => [key, String(value)])) });
  return open(`${server.url}?${query}`, profile);
}

async function ffmpeg(...rest: string[]): Promise<void> {
  const code = await Bun.spawn(["ffmpeg", "-v", "error", "-y", ...rest], { stdout: "inherit", stderr: "inherit" }).exited;
  if (code !== 0) throw new Error(`ffmpeg stopped with ${code}`);
}

async function makeFilm(withScore: boolean): Promise<void> {
  const edge = (part: number) => Math.round((FRAMES * part) / WORKERS);
  const parts = Array.from({ length: WORKERS }, (_, part) => part);
  await Promise.all([...(withScore ? [run("score", "all")] : []), ...parts.map((part) => run("film", String(part), { part, from: edge(part), to: edge(part + 1) }))]);
  for (const { stdin, exited } of encoders.values()) {
    await stdin.end();
    if ((await exited) !== 0) throw new Error("An encoder failed");
  }
  await Bun.write(join(BUILD, "parts.txt"), parts.map((part) => `file 'part-${part}.mkv'`).join("\n"));
  await ffmpeg(
    "-f", "concat", "-safe", "0", "-i", join(BUILD, "parts.txt"), "-i", join(BUILD, "score.wav"),
    "-vf", `scale=iw*${SCALE}:ih*${SCALE}:flags=neighbor:out_color_matrix=bt709:out_range=tv,format=yuv420p`,
    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
    "-c:v", "libx264", "-preset", "medium", "-tune", "animation", "-crf", "18", "-af", "loudnorm=I=-14:TP=-1.2:LRA=11", "-ar", "48000",
    "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", OUT,
  );
}

const [job, from = "0", to = String(FRAMES), columns = "4", rows = "6", name = "sheet"] = Bun.argv.slice(2);
await mkdir(BUILD, { recursive: true });
try {
  if (job === "score") await run("score", "all");
  else if (job === "sheet") await run("sheet", name, { from, to, columns, rows });
  else await makeFilm(job !== "film");
} finally {
  await server.stop(true);
}
process.exit(0);
