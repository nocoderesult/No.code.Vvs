import React from "react";
import { AbsoluteFill } from "remotion";

// „Look-ul de film”, din studiul conturilor pentru copii și al celor cu personaje drăguțe care prind pe Instagram:
// cele care merg cel mai bine față de mărimea lor au culori mai calme (saturația medie ~20 față de ~34 la cele slabe)
// și lumină mai caldă și mai joasă; clipurile noastre aveau 41–44 și erau foarte luminoase și reci. Aici: culorile
// coborâte și încălzite (filtrul de mai jos, pus pe scenă), lumina caldă de la soare, un ton de apus, o vignetă caldă
// și un grăunte fin, care scoate desenul din aspectul plat de vector.
// doar pe fundal: personajele rămân vii și clare (o primă probă cu filtrul pe toată scena a ieșit cenușie și tulbure)
export const CINEMA_FILTER = "saturate(0.8) contrast(1.03) brightness(0.97)";

export const CinemaGrade: React.FC<{ t: number; sun?: [number, number] }> = ({ t, sun = [0.14, 0.1] }) => (
  <>
    {/* lumina de la soare, caldă și moale */}
    <AbsoluteFill
      style={{
        background: `radial-gradient(circle at ${(sun[0] * 100).toFixed(1)}% ${(sun[1] * 100).toFixed(1)}%, rgba(255,214,150,0.42), rgba(255,176,96,0.12) 36%, rgba(255,150,80,0) 68%)`,
        mixBlendMode: "screen",
      }}
    />
    {/* tonul de apus peste tot */}
    <AbsoluteFill
      style={{
        background: "linear-gradient(180deg, rgba(255,178,100,0.22) 0%, rgba(255,150,90,0.08) 52%, rgba(120,58,28,0.12) 100%)",
        mixBlendMode: "soft-light",
      }}
    />
    {/* vigneta caldă: ochiul merge spre mijloc, unde sunt Blup și prietenul */}
    <AbsoluteFill
      style={{
        background: "radial-gradient(ellipse 78% 64% at 50% 50%, rgba(0,0,0,0) 58%, rgba(58,26,10,0.32) 100%)",
        mixBlendMode: "multiply",
      }}
    />
    {/* grăuntele fin: o textură de zgomot pe jumătate de rezoluție, alt model la fiecare cadru */}
    <svg viewBox="0 0 540 960" preserveAspectRatio="none" style={{ position: "absolute", inset: 0, width: "100%", height: "100%", mixBlendMode: "overlay", opacity: 0.07 }}>
      <filter id="cgGrain" x="0" y="0" width="100%" height="100%">
        <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={t % 97} stitchTiles="stitch" />
        <feColorMatrix type="saturate" values="0" />
      </filter>
      <rect width="540" height="960" filter="url(#cgGrain)" />
    </svg>
  </>
);
