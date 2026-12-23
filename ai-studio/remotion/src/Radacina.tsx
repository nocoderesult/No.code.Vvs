import React from "react";
import { Composition } from "remotion";
import { Cabluri, CADRE } from "./Cabluri";

export const Radacina: React.FC = () => <Composition id="Cabluri" component={Cabluri} durationInFrames={CADRE} fps={30} width={1080} height={1920} />;
