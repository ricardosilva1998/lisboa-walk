// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Rossio station, below ground. It stands off the map, far east: E at the stair on the square takes you there (parts/metro_trial/next/app/metro.js).
import { makeStation } from '../metro/kit.js';
export async function addMetroRossio(scene) { return makeStation(scene, 10000, 'Rossio', ['Cais do Sodré', 'Telheiras']); }
