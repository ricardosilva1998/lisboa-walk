// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The eyes of all test pictures, for test.js (own page) and shared.mjs (the shared walk). Heights are true.
export const VIEWS = {
  // place, looking at, degrees from bottom to top, the photo it stands beside
  arch: [[25, -648, 28], [22, -900, -30], 47], // 618
  west: [[25, -648, 28], [-66, -725, 4], 47], // 142
  front: [[22, -765, -4.7], [-72.5, -768, 6], 40], // 99
  tower: [[6, -767, -4.7], [111, -797, 7], 55], // 89
  north: [[12, -712, -4.7], [20, -640, 6], 55], // 480
  corner: [[-8, -770, -4.8], [-60, -648, 6], 40], // 1240
  arcade: [[-74.6, -700, -4.75], [-75.1, -760, -4], 60], // 268
  cais: [[21, -838, -5.7], [21, -880, -8.6], 50], // 538
  bay: [[-52, -668, -4.75], [-76, -678, 2.5], 50],
  rails: [[12, -659.5, -4.7], [-30, -663, -6.6], 45],
  through: [[2, -634.05, -4.7], [60, -635.1, -4.6], 60],
  trophy: [[-40, -790, -5], [-65, -786, 21], 40],
  lamp: [[-14, -775, -4.8], [-7, -767, -1.6], 60],
  shore: [[20, -806, -4.9], [42, -828, -5], 60],
  river: [[10, -960, -7], [24, -640, 6], 40], // 653
  east: [[-64, -735, -4.7], [118, -728, 8], 40], // 116
  eastbay: [[88, -742, -4.7], [117, -716, 6], 60], // 89, 116
  wedge: [[24, -848, -6.4], [31.5, -859, -9.9], 40], // right end of the river steps
  porch: [[92, -790, -5.2], [112, -797, 0], 55], // 89
  behindwest: [[-128, -800, -4.8], [-97, -772, 4], 60], // from the street behind the west wing: does a house miss there?
  behindwesthigh: [[-150, -850, 40], [-90, -745, 0], 50],
  behindeast: [[182, -800, -4.8], [158, -775, 4], 60],
  behindeasthigh: [[215, -850, 40], [150, -745, 0], 50],
  sky: [[390, -1540, 330], [20, -740, -6], 55], // the menu's first view
  air: [[20, -1000, 130], [22, -720, -6], 50],
  plates: [[-12, -775, -4.75], [40, -700, -4.9], 50], // the floor at eye height
  feet: [[-8, -700, -4.75], [-4, -706, -6.4], 60],
  join: [[-52, -828, -6.3], [-100, -826, -7.5], 60], // foot of the quay wall and the beach towards Cais do Sodre
  joineast: [[-30, -834, -6.6], [10, -828, -7.5], 60], // foot of the wall, head of the river steps
  low: [[-35, -885, -8.8], [-35, -840, -8.6], 60], // the beach from the river
  gap: [[-86, -812, -5.2], [-93, -819, -7.2], 60], // west end of the river road
  handle: [[53.6, -634.3, -4.85], [54.2, -632.4, -5.25], 45], // closed door with its two sheets, north wing
  noticewall: [[-0.2, -633.4, -4.75], [-0.2, -631.4, -4.8], 50], // framed sheet beside a door
  handlewest: [[-75.2, -712.0, -4.8], [-77.6, -710.2, -5.2], 45],
  handlestreet: [[92.6, -621.5, -4.75], [91.0, -622.0, -5.2], 45], // door of a side street
  jointeast: [[13.2, -634.6, -4.7], [7.5, -634.6, -5.2], 75], // where our arcade meets the arch, seen from the arch
  slit: [[26.4, -624.4, -4.6], [26.4, -627, -6.25], 70], // where the street ends on our floor, under the arch
  slitclose: [[29, -625.9, -4.9], [29, -626.6, -6.25], 55],
  slitlow: [[26.4, -628.4, -6.0], [26.4, -626, -6.2], 60], // the same from the square, 25 cm above the floor
  caisjoin: [[-60, -816.5, -5.1], [-90, -819.5, -6.7], 60], // the border with Cais do Sodré along the river road
  caisbeach: [[-60, -821.5, -5.2], [-70, -829, -8.5], 65],
  caisroad: [[-82, -812, -5.2], [-93, -815, -7.2], 65],
  stepeast: [[133, -788, -4.6], [139, -783.5, -6.2], 50],
  stepwest: [[-90, -645, -4.7], [-101, -645, -6.3], 50],
  terrace: [[-52, -757, -4.9], [-68, -748, -5], 55],
  terracebehind: [[-70.5, -767, -4.9], [-69.8, -740, -5.2], 60],
  sidewest: [[-97, -639.5, -4.7], [-92.5, -632, -3], 65],
  sidenorth: [[-57.1, -586.2, -4.1], [-64, -596, -3], 65],
  sidenortheast: [[132, -647, -4.6], [127.5, -636, -3], 60],
  alfeast: [[146.6, -647.7, -4.6], [175, -650.5, -3], 75],
  alfwest: [[175, -647, -4.7], [150, -648.5, -3.5], 75],
  alfwall: [[150, -642.5, -4.6], [159, -654, -1], 75],
  sideeast: [[159.3, -646, -4.5], [165, -656, -2.5], 65],
  cornerprata: [[99, -613, -4.4], [91.8, -609.3, -3], 60],
  cornerprata2: [[101, -616, -4.4], [106.7, -619.2, -3], 60],
  cornernorthwest: [[-97.5, -589.5, -4.2], [-93, -594, -2], 65],
  cornernortheast: [[-46, -590, -4.2], [-54, -594, -2], 60],
  slitarcade: [[-75, -643.8, -4.7], [-75.2, -641.73, -6.26], 55],
  slitshade: [[102, -666.5, -4.78], [100.3, -668.9, -6.3], 55],
  jointwall: [[7, -635.4, -4.7], [10.2, -631.9, -4.2], 75],
  jointpier: [[6.5, -633.5, -4.7], [10.2, -638.2, -4.6], 75],
  jointfront: [[8, -646, -4.7], [10, -638, -1.5], 75],
  jointfar: [[8, -745, -4.7], [9.8, -636, 3], 14], // the same from 110 m, where the arch shows its light version
  rail: [[88, -742, -4.7], [121, -716, 3], 20], // balcony rails, photo 116
};
