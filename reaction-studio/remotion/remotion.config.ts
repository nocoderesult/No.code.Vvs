import { Config } from "@remotion/cli/config";
import fs from "node:fs";

// În cloud nu se poate descărca Chrome-ul Remotion; folosim Chromium-ul deja instalat dacă există.
const local = "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell";
if (fs.existsSync(local)) Config.setBrowserExecutable(local);
Config.setVideoImageFormat("jpeg");
Config.setJpegQuality(92);
Config.setConcurrency(4);
// Prima imagine 3D cere 18–20 de secunde și pe o mașină bună (shaderele se compilează pe procesor, în patru file deodată), iar limita obișnuită e 30:
// pe o mașină înceată, robotul renunța la episodul nou (docs/GRESELI.md, 10.28).
Config.setDelayRenderTimeoutInMilliseconds(240000);
