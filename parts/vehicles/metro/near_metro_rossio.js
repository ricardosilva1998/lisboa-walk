// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Rossio station, below ground. It stands off the map, far east: E at the stair on the square takes you there (parts/metro_trial/next/app/metro.js).
import { makeStation } from '../metro/kit.js';
import { addMetroTrains } from '../vehicles/metro/train.js';
import { addMetroRide } from '../vehicles/metro/ride.js';
export async function addMetroRossio(scene) {
  const ends = ['Cais do Sodré', 'Telheiras'], station = await makeStation(scene, 10000, 'Rossio', ends); await new Promise(f => setTimeout(f));      // the trains in a picture of their own: both together stopped it for 350 ms
  const trains = addMetroTrains(scene, 10000, ends, { boards: [72, 121] }), ride = addMetroRide(globalThis.window?.walk, scene, 10000, trains, ends[0]);
  if (typeof window !== 'undefined') window.metroTrains = trains;
  return { ...station, get mover() { return trains.mover; }, get moving() { return trains.moving; },      // while a train or a door moves the page must not average its pictures, or a ghost of the train stays behind
    update(eye, dt) { station.update(eye, dt); trains.update(eye); }, dispose() { ride.dispose(); station.dispose(); trains.dispose(); } };
}
