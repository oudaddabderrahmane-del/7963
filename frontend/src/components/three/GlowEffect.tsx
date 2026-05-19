'use client'

import { EffectComposer, Bloom, ChromaticAberration, DepthOfField } from '@react-three/postprocessing'
import { BlendFunction } from 'postprocessing'
import { Vector2 } from 'three'

export default function GlowEffect() {
  return (
    <EffectComposer>
      <Bloom
        intensity={0.8}
        luminanceThreshold={0.1}
        luminanceSmoothing={0.6}
        mipmapBlur
        blendFunction={BlendFunction.ADD}
      />
      <Bloom
        intensity={0.4}
        luminanceThreshold={0.5}
        luminanceSmoothing={0.3}
        mipmapBlur
        blendFunction={BlendFunction.ADD}
      />
      <ChromaticAberration
        offset={new Vector2(0.002, 0.002)}
        radialModulation
        modulationOffset={0.5}
      />
      <DepthOfField
        focusDistance={0.01}
        focalLength={0.02}
        bokehScale={2}
        height={480}
      />
    </EffectComposer>
  )
}
