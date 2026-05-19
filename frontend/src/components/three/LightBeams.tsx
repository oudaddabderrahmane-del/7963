'use client'

import { useRef, useMemo } from 'react'
import { useFrame } from '@react-three/fiber'
import * as THREE from 'three'
import type { Mesh, Group } from 'three'

interface BeamProps {
  position: [number, number, number]
  rotation: [number, number, number]
  color?: string
  length?: number
  speed?: number
  opacity?: number
  delay?: number
}

function Beam({
  position,
  rotation,
  color = '#00f5ff',
  length = 8,
  speed = 0.5,
  opacity = 0.08,
  delay = 0,
}: BeamProps) {
  const meshRef = useRef<Mesh>(null)
  const initialOpacity = opacity

  useFrame((state) => {
    if (meshRef.current) {
      const material = meshRef.current.material as THREE.MeshBasicMaterial
      const pulse = Math.sin(
        state.clock.elapsedTime * speed + delay
      )
      material.opacity = initialOpacity * (0.5 + pulse * 0.5)
    }
  })

  return (
    <mesh
      ref={meshRef}
      position={position}
      rotation={new THREE.Euler(...rotation)}
    >
      <planeGeometry args={[0.05, length]} />
      <meshBasicMaterial
        color={color}
        transparent
        opacity={initialOpacity}
        blending={THREE.AdditiveBlending}
        depthWrite={false}
        side={THREE.DoubleSide}
      />
    </mesh>
  )
}

export default function LightBeams({ count = 24 }: { count?: number }) {
  const beams = useMemo(() => {
    const data: BeamProps[] = []
    for (let i = 0; i < count; i++) {
      const angle = (i / count) * Math.PI * 2
      const radius = 3 + Math.random() * 4
      data.push({
        position: [
          Math.cos(angle) * radius,
          -1 + Math.random() * 2,
          Math.sin(angle) * radius - 3,
        ] as [number, number, number],
        rotation: [
          Math.random() * Math.PI * 0.2 - Math.PI * 0.1,
          angle + Math.PI / 2,
          Math.random() * Math.PI * 0.1,
        ] as [number, number, number],
        color: ['#00f5ff', '#0088ff', '#0066ff', '#0044ff'][
          Math.floor(Math.random() * 4)
        ],
        length: 3 + Math.random() * 6,
        speed: 0.3 + Math.random() * 0.5,
        opacity: 0.03 + Math.random() * 0.08,
        delay: Math.random() * Math.PI * 2,
      })
    }
    return data
  }, [count])

  return (
    <group>
      {beams.map((beam, i) => (
        <Beam key={i} {...beam} />
      ))}
    </group>
  )
}
