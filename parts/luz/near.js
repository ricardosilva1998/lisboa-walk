// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
import { addStadium } from '../stadium_kit/near.js';
export const addLuz = (scene, kit) => addStadium(scene, kit, 'luz', import.meta.url, { cars: true });
