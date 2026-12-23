import { Config } from "@remotion/cli/config";
import fs from "node:fs";

// În cloud nu se poate descărca browserul Remotion; îl folosim pe cel deja instalat, dacă există.
const local = "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell";
if (fs.existsSync(local)) Config.setBrowserExecutable(local);
Config.setVideoImageFormat("jpeg");
Config.setJpegQuality(94);
Config.setConcurrency(4);
