import React, { Suspense, useRef } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import {
  Float,
  Environment,
  Lightformer,
  ContactShadows,
  MeshTransmissionMaterial,
} from '@react-three/drei';
import * as THREE from 'three';

function ScanRing({ radius = 2.1, speed = 0.6, tilt = 0 }) {
  const ref = useRef();
  useFrame((_, d) => {
    if (ref.current) ref.current.rotation.z += d * speed;
  });
  return (
    <mesh ref={ref} rotation={[Math.PI / 2.4, 0, tilt]}>
      <torusGeometry args={[radius, 0.012, 16, 160]} />
      <meshStandardMaterial color="#1e5fd8" metalness={0.4} roughness={0.25} />
    </mesh>
  );
}

function ScanLine() {
  const ref = useRef();
  useFrame((state) => {
    const t = state.clock.elapsedTime;
    if (ref.current) ref.current.position.y = Math.sin(t * 1.1) * 1.15;
  });
  return (
    <mesh ref={ref} rotation={[-Math.PI / 2, 0, 0]}>
      <planeGeometry args={[3.2, 3.2]} />
      <meshBasicMaterial
        color="#2f7cf6"
        transparent
        opacity={0.14}
        side={THREE.DoubleSide}
        depthWrite={false}
      />
    </mesh>
  );
}

function VerifiedCore() {
  const ref = useRef();
  useFrame((_, d) => {
    if (ref.current) ref.current.rotation.y += d * 0.35;
  });
  return (
    <group ref={ref}>
      {/* Glass shield */}
      <mesh castShadow>
        <icosahedronGeometry args={[1.25, 1]} />
        <MeshTransmissionMaterial
          thickness={0.9}
          roughness={0.08}
          transmission={1}
          ior={1.35}
          chromaticAberration={0.03}
          backside
          color="#dbe8ff"
        />
      </mesh>
      {/* Inner node cluster */}
      {[...Array(14)].map((_, i) => {
        const a = (i / 14) * Math.PI * 2;
        const r = 1.75;
        return (
          <mesh key={i} position={[Math.cos(a) * r, Math.sin(a * 2) * 0.5, Math.sin(a) * r]}>
            <sphereGeometry args={[0.055, 16, 16]} />
            <meshStandardMaterial
              color={i % 3 === 0 ? '#1e5fd8' : '#94a9c9'}
              metalness={0.6}
              roughness={0.2}
            />
          </mesh>
        );
      })}
    </group>
  );
}

function Scene() {
  return (
    <>
      <ambientLight intensity={0.65} />
      <directionalLight
        position={[6, 9, 5]}
        intensity={1.6}
        castShadow
        shadow-mapSize-width={1024}
        shadow-mapSize-height={1024}
      />

      <Float speed={1.2} rotationIntensity={0.3} floatIntensity={0.6}>
        <VerifiedCore />
        <ScanRing radius={2.1} speed={0.5} />
        <ScanRing radius={2.55} speed={-0.32} tilt={0.7} />
        <ScanLine />
      </Float>

      <ContactShadows position={[0, -2.2, 0]} opacity={0.28} scale={12} blur={2.6} far={5} />

      {/* Local IBL — no external CDN dependency */}
      <Environment resolution={256}>
        <Lightformer intensity={2.2} position={[0, 5, 0]} scale={[10, 10, 1]} />
        <Lightformer
          intensity={1.1}
          color="#cddcf7"
          position={[-5, 1, -1]}
          rotation-y={Math.PI / 2}
          scale={[20, 1, 1]}
        />
        <Lightformer
          intensity={1}
          color="#ffffff"
          position={[5, 0, 2]}
          rotation-y={-Math.PI / 2}
          scale={[20, 2, 1]}
        />
      </Environment>
    </>
  );
}

export default function ThreeScene() {
  return (
    <div style={{ width: '100%', height: '100%', minHeight: '380px' }}>
      <Canvas shadows dpr={[1, 2]} camera={{ position: [0, 1.2, 7.5], fov: 45 }}>
        <Suspense fallback={null}>
          <Scene />
        </Suspense>
      </Canvas>
    </div>
  );
}
