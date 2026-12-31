import React, { useLayoutEffect, useMemo } from "react";
import { useFrame, useThree } from "@react-three/fiber";
import * as THREE from "three";
import {
  BlendFunction,
  DepthOfFieldEffect,
  EffectComposer,
  EffectPass,
  Effect,
  FXAAEffect,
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

// saturație și contrast, fără valori sub zero: efectele gata făcute din bibliotecă le lăsau negative, iar la trecerea în sRGB ieșeau pete
// negre pe tot ce era galben sau verde închis (GRESELI 2.117)
class Grad extends Effect {
  constructor(sat: number, contrast: number) {
    super("Grad", `uniform vec2 sc;
void mainImage(const in vec4 i, const in vec2 uv, out vec4 o) {
  vec3 x = clamp(i.rgb, 0., 1.);
  x = clamp(mix(vec3(dot(x, vec3(.2126, .7152, .0722))), x, 1. + sc.x), 0., 1.);
  x = pow(x, vec3(1. / 2.2));
  x = mix(x, x * x * (3. - 2. * x), sc.y);
  o = vec4(pow(x, vec3(2.2)), i.a);
}`, { uniforms: new Map([["sc", new THREE.Uniform(new THREE.Vector2(sat, contrast))]]) });
  }
}

export type PostProps = {
  width: number;
  height: number;
  focus: [number, number, number];
  range?: number; // cât de adâncă e zona clară (unități de scenă)
  bokeh?: number; // cât de tare se estompează restul
  vignette?: number;
  grain?: number;
  neutru?: boolean; // tonul neutru lasă culorile cum au fost alese; ACES (implicit) le spală: roz-ul iese gri, iarba palidă (GRESELI 2.117)
  sat?: number; // cu cât mai vii culorile (0 = cum sunt)
  contrast?: number; // 0..1: cât din curba în S
  neted?: boolean; // margini netede (FXAA), aproape fără timp în plus; cu 4 probe pe pixel ieșea la fel, dar cu 30% mai mult timp
};

export const Post: React.FC<PostProps> = ({ width, height, focus, range = 2.6, bokeh = 4, vignette = 0.42, grain = 0.16, neutru = false, sat = 0, contrast = 0, neted = false }) => {
  const { gl, scene, camera } = useThree();
  const st = useMemo(() => {
    const composer = new EffectComposer(gl, { frameBufferType: THREE.HalfFloatType });
    composer.addPass(new RenderPass(scene, camera));
    const dof = new DepthOfFieldEffect(camera, { focusRange: range, bokehScale: bokeh });
    dof.target = new THREE.Vector3(...focus);
    const tone = new ToneMappingEffect({ mode: neutru ? ToneMappingMode.NEUTRAL : ToneMappingMode.ACES_FILMIC });
    const vig = new VignetteEffect({ offset: 0.3, darkness: vignette });
    const noise = new NoiseEffect({ premultiply: true, blendFunction: BlendFunction.SOFT_LIGHT });
    noise.blendMode.opacity.value = grain;
    composer.addPass(new EffectPass(camera, dof));
    composer.addPass(new EffectPass(camera, tone, ...(sat || contrast ? [new Grad(sat, contrast)] : []), vig, noise));
    if (neted) composer.addPass(new EffectPass(camera, new FXAAEffect()));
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
