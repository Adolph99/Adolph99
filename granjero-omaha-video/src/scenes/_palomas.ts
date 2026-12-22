// Palomas 3D sencillas (cuerpo, cabeza, alas festoneadas que baten y cola). Compartido por S21 y S22.
import * as THREE from 'three';
import {mat} from '../kit';

export const palomas = (scene: THREE.Object3D, n: number) => {
  const dm = mat('#f7f3ea', 0.8, {side: THREE.DoubleSide, emissive: '#fff0d8', emissiveIntensity: 0.5});
  const ws = new THREE.Shape(); ws.moveTo(0, 0.045); ws.quadraticCurveTo(0.11, 0.09, 0.27, 0.01); ws.quadraticCurveTo(0.21, -0.005, 0.215, -0.035); ws.quadraticCurveTo(0.165, -0.03, 0.155, -0.065); ws.quadraticCurveTo(0.11, -0.05, 0.085, -0.08); ws.quadraticCurveTo(0.04, -0.055, 0, -0.05);
  const wing = new THREE.ShapeGeometry(ws, 8); wing.rotateX(Math.PI / 2);
  const tail = new THREE.BufferGeometry(); tail.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, -0.07, 0.06, 0.01, -0.17, -0.06, 0.01, -0.17], 3)); tail.computeVertexNormals();
  return Array.from({length: n}, (_, i) => {const body = new THREE.Mesh(new THREE.SphereGeometry(0.05, 10, 8), dm); body.scale.set(0.8, 0.75, 1.8); const head = new THREE.Mesh(new THREE.SphereGeometry(0.033, 8, 6), dm); head.position.set(0, 0.03, 0.095); const L = new THREE.Mesh(wing, dm), R = new THREE.Mesh(wing, dm); R.scale.x = -1; const g = new THREE.Group(); g.add(body, head, L, R, new THREE.Mesh(tail, dm)); scene.add(g); return {g, i, flap: (u: number) => {const f = Math.sin(u * 17 + i * 2) * 0.95; L.rotation.z = f; R.rotation.z = -f;}};});
};
