'use client'

import { Suspense, useRef } from 'react'
import { Canvas } from '@react-three/fiber'
import { useFrame } from '@react-three/fiber'
import * as THREE from 'three'
import type { Group } from 'three'

import AICore from './AICore'
import ParticlesBackground from './ParticlesBackground'
import GridFloor from './GridFloor'
import LightBeams from './LightBeams'
import GlowEffect from './GlowEffect'

function CameraRig() {
  const groupRef = useRef<Group>(null)

  useFrame((state) => {
    if (groupRef.current) {
      groupRef.current.position.x +=
        (state.pointer.x * 0.3 - groupRef.current.position.x) * 0.02
      groupRef.current.position.y +=
        (-state.pointer.y * 0.2 - groupRef.current.position.y) * 0.02
    }
  })

  return <group ref={groupRef} />
}

export default function Scene() {
  return (
    <div className="absolute inset-0 -z-10">
      <Canvas
        camera={{
          position: [0, 0.5, 4.5],
          fov: 45,
          near: 0.1,
          far: 100,
        }}
        dpr={[1, 2]}
        gl={{
          antialias: true,
          toneMapping: THREE.ACESFilmicToneMapping,
          toneMappingExposure: 1.2,
        }}
        style={{
          background: 'transparent',
          position: 'fixed',
          top: 0,
          left: 0,
          width: '100%',
          height: '100%',
          pointerEvents: 'none',
        }}
      >
        <Suspense fallback={null}>
          <CameraRig />

          <ambientLight intensity={0.2} />
          <directionalLight position={[5, 5, 5]} intensity={0.5} color="#00f5ff" />
          <directionalLight position={[-3, 2, -5]} intensity={0.3} color="#0066ff" />
          <pointLight position={[0, 2, 0]} intensity={0.8} color="#00f5ff" />
          <pointLight position={[0, -1, 2]} intensity={0.3} color="#0044ff" />

          <AICore />
          <ParticlesBackground count={2500} spread={12} />
          <GridFloor height={-2.5} opacity={0.12} />
          <LightBeams count={20} />
          <GlowEffect />
        </Suspense>
      </Canvas>
    </div>
  )
}
