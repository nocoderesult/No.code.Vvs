// Găsește ffmpeg: cel din sistem, cel pus de „npm install” sau cel dat în variabila FFMPEG.
import { spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';
const cere = createRequire(import.meta.url),
  merge = (f) => {
    try {
      return f && spawnSync(f, ['-version'], { stdio: 'ignore' }).status === 0;
    } catch {
      return false;
    }
  },
  gasit = {};
const cauta = (nume, extra) => {
  if (gasit[nume]) return gasit[nume];
  for (const f of [process.env[nume.toUpperCase()], nume, extra()]) if (merge(f)) return (gasit[nume] = f);
  throw new Error(
    `Lipsește ${nume}. Rulează „npm install” în folderul skillului sau instalează-l: pe Mac „brew install ffmpeg”, pe Windows „winget install ffmpeg”, pe Linux „sudo apt install ffmpeg”.`,
  );
};
const modul = (n, f) => () => {
  try {
    return f(cere(n));
  } catch {
    return null;
  }
};
export const ffmpeg = () =>
  cauta(
    'ffmpeg',
    modul('ffmpeg-static', (m) => m.default || m),
  );
