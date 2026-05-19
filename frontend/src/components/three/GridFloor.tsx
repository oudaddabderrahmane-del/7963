'use client'

import { useRef, useMemo } from 'react'
import { useFrame } from '@react-three/fiber'
import * as THREE from 'three'
import type { GridHelper, Mesh } from 'three'

export default function GridFloor({
  size = 30,
  divisions = 60,
  color = '#00f5ff',
  fadeDistance = 25,
  height = -3,
  opacity = 0.15,
  animate = true,
}) {
  const gridRef = useRef<GridHelper>(null)
  const gridRef2 = useRef<GridHelper>(null)

  const gridConfig = useMemo(
    () => ({
      size,
      divisions,
      color1: color,
      color2: color,
    }),
    [size, divisions, color]
  )

  useFrame((state) => {
    if (gridRef.current && animate) {
      const material = (gridRef.current as any).material
      if (material) {
        material.opacity =
          opacity + Math.sin(state.clock.elapsedTime * 0.5) * 0.05
      }
    }
    if (gridRef2.current && animate) {
      gridRef2.current.position.z =
        (state.clock.elapsedTime * 0.5) % 1
    }
  })

  return (
    <group position={[0, height, 0]}>
      <gridHelper
        ref={gridRef}
        args={[size, divisions, color, color]}
        position={[0, 0, 0]}
      >
        <primitive
          object={
            new (THREE as any).LineBasicMaterial({
              color,
              transparent: true,
              opacity,
              depthWrite: false,
            })
          }
          attach="material"
        />
      </gridHelper>

      <gridHelper
        ref={gridRef2}
        args={[size * 1.5, divisions, color, color]}
        position={[0, -0.01, 0]}
        rotation={[0, 0, 0]}
      >
        <primitive
          object={
            new (THREE as any).LineBasicMaterial({
              color: '#0044ff',
              transparent: true,
              opacity: opacity * 0.3,
              depthWrite: false,
            })
          }
          attach="material"
        />
      </gridHelper>

      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.02, 0]}>
        <planeGeometry args={[size * 2, size * 2]} />
        <meshBasicMaterial
          color="#000000"
          transparent
          opacity={0.3}
          depthWrite={false}
        />
      </mesh>
    </group>
  )
}
