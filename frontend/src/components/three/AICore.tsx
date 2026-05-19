// @ts-nocheck
'use client'

import { useRef, useMemo, useCallback } from 'react'
import { useFrame } from '@react-three/fiber'
import { useGLTF, Float, Trail, MeshTransmissionMaterial } from '@react-three/drei'
import * as THREE from 'three'
import type { Mesh, Group, Points } from 'three'

function OrbitingRing({
  radius,
  speed,
  color,
  thickness = 0.02,
  opacity = 0.6,
  tilt = 0,
  phase = 0,
}: {
  radius: number
  speed: number
  color: string
  thickness?: number
  opacity?: number
  tilt?: number
  phase?: number
}) {
  const ringRef = useRef<Mesh>(null)
  const particlesRef = useRef<Points>(null)

  const ringGeometry = useMemo(() => {
    const geo = new THREE.TorusGeometry(radius, thickness, 32, 64)
    return geo
  }, [radius, thickness])

  const particlesGeometry = useMemo(() => {
    const count = 60
    const positions = new Float32Array(count * 3)
    for (let i = 0; i < count; i++) {
      const theta = (i / count) * Math.PI * 2
      positions[i * 3] = Math.cos(theta) * radius
      positions[i * 3 + 1] = Math.sin(theta) * radius * 0.3
      positions[i * 3 + 2] = 0
    }
    const geo = new THREE.BufferGeometry()
    geo.setAttribute('position', new THREE.BufferAttribute(positions, 3))
    return geo
  }, [radius])

  useFrame((state) => {
    if (ringRef.current) {
      ringRef.current.rotation.x = Math.sin(state.clock.elapsedTime * 0.3 + phase) * 0.4 + tilt
      ringRef.current.rotation.y += speed * 0.005
      ringRef.current.rotation.z = Math.cos(state.clock.elapsedTime * 0.2 + phase) * 0.2
    }
    if (particlesRef.current) {
      particlesRef.current.rotation.x = Math.sin(state.clock.elapsedTime * 0.3 + phase) * 0.4 + tilt
      particlesRef.current.rotation.y += speed * 0.005
      particlesRef.current.rotation.z = Math.cos(state.clock.elapsedTime * 0.2 + phase) * 0.2
    }
  })

  return (
    <group>
      <mesh ref={ringRef}>
        <primitive object={ringGeometry} attach="geometry" />
        <meshBasicMaterial color={color} transparent opacity={opacity} wireframe />
      </mesh>
      <points ref={particlesRef}>
        <primitive object={particlesGeometry} attach="geometry" />
        <pointsMaterial
          color={color}
          size={0.03}
          transparent
          opacity={0.8}
          sizeAttenuation
        />
      </points>
    </group>
  )
}

function InnerCore() {
  const coreRef = useRef<Mesh>(null)
  const glowRef = useRef<Mesh>(null)

  useFrame((state) => {
    if (coreRef.current) {
      coreRef.current.rotation.x = Math.sin(state.clock.elapsedTime * 0.2) * 0.3
      coreRef.current.rotation.y += 0.008
      coreRef.current.rotation.z = Math.cos(state.clock.elapsedTime * 0.15) * 0.2
      const scale = 1 + Math.sin(state.clock.elapsedTime * 1.5) * 0.03
      coreRef.current.scale.setScalar(scale)
    }
    if (glowRef.current) {
      glowRef.current.rotation.x += 0.001
      glowRef.current.rotation.y += 0.003
      const scale = 1 + Math.sin(state.clock.elapsedTime * 0.8) * 0.05
      glowRef.current.scale.setScalar(scale)
    }
  })

  return (
    <group>
      <mesh ref={coreRef}>
        <icosahedronGeometry args={[0.5, 1]} />
        <meshPhysicalMaterial
          color="#00f5ff"
          emissive="#00f5ff"
          emissiveIntensity={0.6}
          metalness={0.9}
          roughness={0.1}
          transparent
          opacity={0.9}
          wireframe={false}
        />
      </mesh>

      <mesh ref={glowRef}>
        <icosahedronGeometry args={[0.65, 0]} />
        <meshBasicMaterial
          color="#00f5ff"
          transparent
          opacity={0.12}
          wireframe
        />
      </mesh>

      <mesh>
        <icosahedronGeometry args={[0.55, 1]} />
        <meshBasicMaterial
          color="#00f5ff"
          transparent
          opacity={0.08}
          wireframe
        />
      </mesh>
    </group>
  )
}

function OuterShell() {
  const shellRef = useRef<Mesh>(null)

  useFrame((state) => {
    if (shellRef.current) {
      shellRef.current.rotation.y += 0.002
      shellRef.current.rotation.x = Math.sin(state.clock.elapsedTime * 0.1) * 0.15
    }
  })

  return (
    <mesh ref={shellRef}>
      <torusKnotGeometry args={[1.0, 0.3, 128, 16]} />
      <meshPhysicalMaterial
        color="#1a1a2e"
        emissive="#00f5ff"
        emissiveIntensity={0.15}
        metalness={0.8}
        roughness={0.2}
        transparent
        opacity={0.4}
        wireframe={false}
        side={THREE.DoubleSide}
      />
    </mesh>
  )
}

function EnergyParticles() {
  const pointsRef = useRef<Points>(null)
  const count = 400

  const [positions, velocities] = useMemo(() => {
    const pos = new Float32Array(count * 3)
    const vel = new Float32Array(count * 3)
    for (let i = 0; i < count; i++) {
      const theta = Math.random() * Math.PI * 2
      const phi = Math.acos(2 * Math.random() - 1)
      const r = 0.8 + Math.random() * 0.8
      pos[i * 3] = r * Math.sin(phi) * Math.cos(theta)
      pos[i * 3 + 1] = r * Math.sin(phi) * Math.sin(theta)
      pos[i * 3 + 2] = r * Math.cos(phi)
      vel[i * 3] = (Math.random() - 0.5) * 0.005
      vel[i * 3 + 1] = (Math.random() - 0.5) * 0.005
      vel[i * 3 + 2] = (Math.random() - 0.5) * 0.005
    }
    return [pos, vel]
  }, [])

  const geometry = useMemo(() => {
    const geo = new THREE.BufferGeometry()
    geo.setAttribute('position', new THREE.BufferAttribute(positions, 3))
    return geo
  }, [positions])

  useFrame(() => {
    if (pointsRef.current) {
      const pos = pointsRef.current.geometry.attributes.position.array as Float32Array
      for (let i = 0; i < count; i++) {
        pos[i * 3] += velocities[i * 3]
        pos[i * 3 + 1] += velocities[i * 3 + 1]
        pos[i * 3 + 2] += velocities[i * 3 + 2]
        const dist = Math.sqrt(
          pos[i * 3] ** 2 + pos[i * 3 + 1] ** 2 + pos[i * 3 + 2] ** 2
        )
        if (dist > 1.5) {
          const theta = Math.random() * Math.PI * 2
          const phi = Math.acos(2 * Math.random() - 1)
          const r = 0.5
          pos[i * 3] = r * Math.sin(phi) * Math.cos(theta)
          pos[i * 3 + 1] = r * Math.sin(phi) * Math.sin(theta)
          pos[i * 3 + 2] = r * Math.cos(phi)
        }
      }
      pointsRef.current.geometry.attributes.position.needsUpdate = true
    }
  })

  return (
    <points ref={pointsRef}>
      <primitive object={geometry} attach="geometry" />
      <pointsMaterial
        color="#00f5ff"
        size={0.015}
        transparent
        opacity={0.6}
        sizeAttenuation
        blending={THREE.AdditiveBlending}
      />
    </points>
  )
}

function DataRings() {
  const count = 3
  const rings = useMemo(() => {
    return Array.from({ length: count }, (_, i) => ({
      radius: 1.3 + i * 0.25,
      speed: 1 + i * 0.5,
      color: i === 0 ? '#00f5ff' : i === 1 ? '#0088ff' : '#0044ff',
      tilt: (i - 1) * 0.3,
      phase: i * 1.2,
    }))
  }, [])

  return (
    <group>
      {rings.map((ring, i) => (
        <OrbitingRing key={i} {...ring} />
      ))}
    </group>
  )
}

function Satellite() {
  const satRef = useRef<Group>(null)
  const orbitRef = useRef<Group>(null)

  useFrame((state) => {
    if (orbitRef.current) {
      orbitRef.current.rotation.y += 0.01
    }
    if (satRef.current) {
      satRef.current.rotation.x += 0.02
      satRef.current.rotation.y += 0.03
    }
  })

  const positions = useMemo(() => {
    const count = 3
    const data: { angle: number; radius: number }[] = []
    for (let i = 0; i < count; i++) {
      data.push({
        angle: (i / count) * Math.PI * 2,
        radius: 1.8,
      })
    }
    return data
  }, [])

  return (
    <group ref={orbitRef}>
      {positions.map((pos, i) => (
        <group
          key={i}
          position={[
            Math.cos(pos.angle) * pos.radius,
            Math.sin(pos.angle) * pos.radius * 0.3,
            0,
          ]}
        >
          <group ref={satRef}>
            <mesh>
              <octahedronGeometry args={[0.06, 0]} />
              <meshBasicMaterial color="#00f5ff" />
            </mesh>
            <Trail
              width={0.5}
              length={4}
              color="#00f5ff"
              attenuation={(t) => t * t}
            >
              <mesh visible={false}>
                <sphereGeometry args={[0.01]} />
              </mesh>
            </Trail>
          </group>
        </group>
      ))}
    </group>
  )
}

export default function AICore({ isLoaded = true }: { isLoaded?: boolean }) {
  const groupRef = useRef<Group>(null)

  useFrame((state) => {
    if (groupRef.current) {
      groupRef.current.position.y = Math.sin(state.clock.elapsedTime * 0.3) * 0.1
    }
  })

  return (
    <Float
      speed={1.5}
      rotationIntensity={0.1}
      floatIntensity={0.5}
    >
      <group ref={groupRef}>
        <InnerCore />
        <OuterShell />
        <DataRings />
        <EnergyParticles />
        <Satellite />

        <ParticleField />
      </group>
    </Float>
  )
}

function ParticleField() {
  const ref = useRef<Points>(null!)
  const positions = useMemo(() => {
    const arr = new Float32Array(30 * 3)
    for (let i = 0; i < 30 * 3; i++) arr[i] = (Math.random() - 0.5) * 5
    return arr
  }, [])
  useFrame((_, delta) => {
    if (ref.current) ref.current.rotation.y += delta * 0.05
  })
  return (
    <points ref={ref}>
      <bufferGeometry>
        <bufferAttribute attach="attributes-position" args={[positions, 3]} />
      </bufferGeometry>
      <pointsMaterial size={0.03} color="white" transparent opacity={0.6} sizeAttenuation />
    </points>
  )
}
