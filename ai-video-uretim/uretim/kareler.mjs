import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import fs from "fs"; import path from "path";
const [,, comp, propsFile, outDir, ...kareler] = process.argv;
const inputProps = JSON.parse(fs.readFileSync(propsFile, "utf8"));
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts") });
const opts = { browserExecutable: "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell", chromiumOptions: { gl: "swangle" }, timeoutInMilliseconds: 180000 };
const composition = await selectComposition({ serveUrl, id: comp, inputProps, ...opts });
fs.mkdirSync(outDir, { recursive: true });
for (const k of kareler) {
  await renderStill({ composition, serveUrl, frame: Number(k), output: `${outDir}/k${String(k).padStart(6, "0")}.png`, inputProps, ...opts });
  console.log("ok", k);
}
