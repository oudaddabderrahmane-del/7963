'use client'

import { useRef, useMemo } from 'react'
import { useFrame } from '@react-three/fiber'
import * as THREE from 'three'
import type { Points } from 'three'

interface ParticlesBackgroundProps {
  count?: number
  color?: string
  size?: number
  speed?: number
  spread?: number
  interactive?: boolean
}

export default function ParticlesBackground({
  count = 3000,
  color = '#00f5ff',
  size = 0.02,
  speed = 0.0003,
  spread = 15,
  interactive = true,
}: ParticlesBackgroundProps) {
  const pointsRef = useRef<Points>(null)
  const mouseRef = useRef({ x: 0, y: 0 })

  const [positions, colors] = useMemo(() => {
    const pos = new Float32Array(count * 3)
    const cols = new Float32Array(count * 3)
    const colorObj = new THREE.Color(color)

    for (let i = 0; i < count; i++) {
      pos[i * 3] = (Math.random() - 0.5) * spread * 2
      pos[i * 3 + 1] = (Math.random() - 0.5) * spread * 1.5
      pos[i * 3 + 2] = (Math.random() - 0.5) * spread * 2 - 5

      const brightness = 0.3 + Math.random() * 0.7
      cols[i * 3] = colorObj.r * brightness
      cols[i * 3 + 1] = colorObj.g * brightness
      cols[i * 3 + 2] = colorObj.b * brightness
    }

    return [pos, cols]
  }, [count, color, spread])

  const geometry = useMemo(() => {
    const geo = new THREE.BufferGeometry()
    geo.setAttribute('position', new THREE.BufferAttribute(positions, 3))
    geo.setAttribute('color', new THREE.BufferAttribute(colors, 3))
    return geo
  }, [positions, colors])

  useFrame((state) => {
    if (!pointsRef.current) return

    const pos = pointsRef.current.geometry.attributes.position.array as Float32Array
    const time = state.clock.elapsedTime

    for (let i = 0; i < count; i++) {
      const i3 = i * 3
      pos[i3 + 1] += Math.sin(time * 0.1 + pos[i3] * 0.1) * 0.001
      pos[i3] += Math.cos(time * 0.08 + pos[i3 + 1] * 0.1) * 0.001

      if (Math.abs(pos[i3]) > spread) pos[i3] *= -0.9
      if (Math.abs(pos[i3 + 1]) > spread * 0.75) pos[i3 + 1] *= -0.9
    }

    if (interactive) {
      const targetX = state.pointer.x * 0.5
      const targetY = state.pointer.y * 0.3
      mouseRef.current.x += (targetX - mouseRef.current.x) * 0.02
      mouseRef.current.y += (targetY - mouseRef.current.y) * 0.02
      pointsRef.current.rotation.y = mouseRef.current.x * 0.1
      pointsRef.current.rotation.x = mouseRef.current.y * 0.05
    }

    pointsRef.current.geometry.attributes.position.needsUpdate = true
  })

  return (
    <points ref={pointsRef}>
      <primitive object={geometry} attach="geometry" />
      <pointsMaterial
        size={size}
        vertexColors
        transparent
        opacity={0.6}
        sizeAttenuation
        blending={THREE.AdditiveBlending}
        depthWrite={false}
      />
    </points>
  )
}
