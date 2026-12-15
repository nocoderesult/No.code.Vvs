import { continueRender, delayRender, staticFile } from "remotion";

// Fontul e în proiect (public/fonts), ca să nu depindem de internet la randare.
// Rubik are diacriticele românești (ș, ț, ă, î, â) și greutăți foarte groase pentru subtitrări.
export const RUBIK = "Rubik";

const files: [string, string, string][] = [];
for (const w of ["700", "800", "900"]) {
  files.push([w, "latin", "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+2000-206F, U+2074, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD"]);
  files.push([w, "latin-ext", "U+0100-02AF, U+0304, U+0308, U+0329, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C0, U+2113, U+2C60-2C7F, U+A720-A7FF"]);
}

if (typeof document !== "undefined") {
  const handle = delayRender("Încarc fontul Rubik");
  Promise.all(
    files.map(([w, subset, range]) => {
      const f = new FontFace(RUBIK, `url(${staticFile(`fonts/rubik-${w}-${subset}.woff2`)}) format('woff2')`, {
        weight: w,
        unicodeRange: range,
      });
      document.fonts.add(f);
      return f.load();
    }),
  )
    .then(() => continueRender(handle))
    .catch((e) => {
      console.error(e);
      continueRender(handle);
    });
}

// Baloo 2: font rotunjit, prietenos, pentru episoadele cu Blup (are ă, ș, ț). Licență OFL, în public/fonts.
const BALOO_FACE = "Baloo 2";
export const BALOO = "'Baloo 2', 'Rubik', sans-serif";
if (typeof document !== "undefined") {
  const handle = delayRender("Încarc fontul Baloo 2");
  const sets: [string, string, string][] = [];
  for (const w of ["700", "800"]) {
    sets.push([w, "latin", files[0][2]]);
    sets.push([w, "latin-ext", files[1][2]]);
  }
  Promise.all(
    sets.map(([w, subset, range]) => {
      const f = new FontFace(BALOO_FACE, `url(${staticFile(`fonts/baloo2-${w}-${subset}.woff2`)}) format('woff2')`, { weight: w, unicodeRange: range });
      document.fonts.add(f);
      return f.load();
    }),
  )
    .then(() => continueRender(handle))
    .catch((e) => {
      console.error(e);
      continueRender(handle);
    });
}
