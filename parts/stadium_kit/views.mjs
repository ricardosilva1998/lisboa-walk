// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Viewpoints of both stadiums, for shots.mjs (the place alone) and steps.mjs (in its small city)
export const U = { luz: [.0398, .9992], alvalade: [.3184, .9479] };
// own frame: x east across the pitch, y along it, z over the grass; position, look, lens in mm
export const VIEW = { pitch: [[0, -52, 1.65], [0, 60, 15], 20], side: [[-38, 0, 1.65], [60, 0, 17], 20], tunnel: [[-66, 0, 1.65], [0, 0, 5], 20], seats: [[46, 14, 4.2], [20, -60, 3], 24], walkway: [[63.8, 6, 10.6], [62, 60, 10], 20], top: { luz: [[74, -10, 33.5], [-20, 10, 4], 18], alvalade: [[74, -4, 31], [-20, 10, 4], 18] }, corner: [[10, -20, 5], [60, 90, 26], 20],
  out: { luz: [[-84, -83, 5], [-70, 40, 26], 18], alvalade: [[-112, -60, 6], [-60, 30, 24], 18] }, gate: { luz: [[-108, -14, 6], [-86, 10, 12], 20], alvalade: [[-116, 6, 6], [-92, -14, 12], 20] }, near: { luz: [[-112, 30, 4], [-85, -25, 14], 22], alvalade: [[-118, 34, 6], [-92, -20, 15], 22] }, air: [[190, -260, 150], [0, 0, 10], 35],
  // places the review of 25 December named
  south: { alvalade: [[20, -128, 6], [-20, -100, 12], 20] }, west: { alvalade: [[-126, 20, 8], [-96, -60, 10], 18] },
  pier: { luz: [[-92, -116, 4], [-65, -98, 24], 20] },
  halls_west: { luz: [[-34, -121, 4], [30, -116, 8], 20] }, halls_east: { luz: [[92, -46, 4], [70, -96, 8], 20] },
  court: { luz: [[-101, -30, 4], [-78, 20, 9], 20], alvalade: [[-118, -30, 4], [-92, 20, 9], 20] }, block: { luz: [[-88, 74, 4], [-66, 62, 13], 20], alvalade: [[-40, 124, 4], [0, 100, 12], 20] }, shops: { alvalade: [[140, 6, 4], [128, 52, 7], 18] }, north: { luz: [[10, 122, 4], [-40, 96, 14], 20] }, back: { luz: [[-44, 84, 34], [-34, 58, 29], 24], alvalade: [[-50, 80, 26], [-41, 61, 20], 24] },
  hill: { alvalade: [[142, -14, 8], [120, 40, 12], 20] }, front: { luz: [[-78, 92, 9], [-60, 60, 30], 20], alvalade: [[66, 126, 8], [20, 118, 12], 20] }, foot: { luz: [[-150, 200, 14], [-60, 90, 34], 40], alvalade: [[-96, 100, 9], [-50, 85, 40], 20] },
  stair: { alvalade: [[-98, -9, 9], [-80, -9, 11], 20] }, exit: { alvalade: [[-77, -15, 18.5], [-40, -13, 19], 20] }, board: { luz: [[-55, 86, 34], [10, -20, 14], 20], alvalade: [[-52, 82, 26], [10, -20, 12], 20] }, mid: [[-41, -20, 1.65], [50, 60, 16], 22] };
