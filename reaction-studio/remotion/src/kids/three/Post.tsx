import React, { useLayoutEffect, useMemo } from "react";
import { useFrame, useThree } from "@react-three/fiber";
import * as THREE from "three";
import {
  BlendFunction,
  DepthOfFieldEffect,
  EffectComposer,
  EffectPass,
  NoiseEffect,
  RenderPass,
  ToneMappingEffect,
  ToneMappingMode,
  VignetteEffect,
} from "postprocessing";

// Efectele „de film” (adâncime de câmp, ton ACES, vignetă, grăunte), făcute direct cu biblioteca `postprocessing`.
// Compozitorul se construiește sincron (useMemo), deci e gata de la primul cadru: varianta din
// @react-three/postprocessing se construiește într-un efect React, iar la randarea cadru cu cadru din Remotion primul
// cadru al fiecărei file de randare ieșea negru.

export type PostProps = {
  width: number;
  height: number;
  focus: [number, number, number];
  range?: number; // cât de adâncă e zona clară (unități de scenă)
  bokeh?: number; // cât de tare se estompează restul
  vignette?: number;
  grain?: number;
};

export const Post: React.FC<PostProps> = ({ width, height, focus, range = 2.6, bokeh = 4, vignette = 0.42, grain = 0.16 }) => {
  const { gl, scene, camera } = useThree();
  const st = useMemo(() => {
    const composer = new EffectComposer(gl, { frameBufferType: THREE.HalfFloatType });
    composer.addPass(new RenderPass(scene, camera));
    const dof = new DepthOfFieldEffect(camera, { focusRange: range, bokehScale: bokeh });
    dof.target = new THREE.Vector3(...focus);
    const tone = new ToneMappingEffect({ mode: ToneMappingMode.ACES_FILMIC });
    const vig = new VignetteEffect({ offset: 0.3, darkness: vignette });
    const noise = new NoiseEffect({ premultiply: true, blendFunction: BlendFunction.SOFT_LIGHT });
    noise.blendMode.opacity.value = grain;
    composer.addPass(new EffectPass(camera, dof));
    composer.addPass(new EffectPass(camera, tone, vig, noise));
    composer.setSize(width, height);
    return { composer, dof };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [gl, scene, camera, width, height]);
  st.dof.target = new THREE.Vector3(...focus);
  st.dof.cocMaterial.focusRange = range;
  st.dof.bokehScale = bokeh;
  useFrame((_, delta) => {
    st.composer.render(delta);
  }, 1);
  useLayoutEffect(() => () => st.composer.dispose(), [st]);
  return null;
};
