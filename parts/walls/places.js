// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Data only. LOOKS: every wall surface with its numbers (formulas.js says what they mean). PLACES: which material of a place wears which look. How to use it: NOTES.md, "Walls by formula"
// as: formula, or number of a tile pattern; colour: paint or stone (left out: the model keeps its own colour or picture, the formula works on top); ink, A, B: more colours; o: numbers of the formula; to: metres above the foot up to which it goes; runs: [black below ledges, runs from the top edge, dark foot, green foot]; rough; times: the model's own colour is baked light and stays on top (paint it white). m: only for next/draw.py
export const LOOKS = {
  church_stone: { as: 'blocks', colour: 'd3cbbf', o: [1.35, .62, .55, .09], A: 'f5f0ec', B: '8a8078', runs: [.95, 0, .25, 0] },
  palace_stone: { as: 'blocks', colour: 'd9d3c5', o: [1.2, .55, .5, .07], A: 'f3eee2', B: '948a7c', runs: [.55, 0, .3, 0] },
  own_stone: { as: 'blocks', o: [1.3, .6, .4, .07], A: 'f5f0ea', B: '8d847a', runs: [.95, .35, .2, 0], m: 4, show: 'd6d0c4' },
  fountain_marble: { as: 'blocks', o: [1.1, .52, .3, .08], A: 'efe6d6', B: '8a7d68', runs: [1, .7, .45, .3], show: 'd2cab8' },
  pale_stone: { as: 'rubble', colour: 'd2c4a9', o: [.36, .016, .85], A: 'b9b1a4', B: 'ae9878' },
  garden_rubble: { as: 'rubble', colour: 'a07d4a', o: [.30, .035, 1], A: '8a7a61', B: '6b5844', runs: [.3, .55, .5, .4] },
  lane_plaster: { as: 'plaster', colour: 'e4dfd3', o: [.55, .3, 1, .9], A: 'c9a9a0', B: '9b8f7e', runs: [.5, 0, .5, .2] },
  church_white: { as: 'plaster', colour: 'e6e2d8', o: [.08, .1, .7, .5], A: 'd2c9ba', B: 'b0a593', runs: [.55, 0, .4, .1] },
  garden_wall: { as: 'plaster', colour: 'd9c9a3', o: [.45, .2, 1, .8], A: 'c3b08a', B: '8c7a60', runs: [.4, .75, .7, .4] },
  brown_wall: { as: 'plaster', colour: '7a4a35', o: [.6, .1, 1, 1], A: '94644a', B: '6b5442', runs: [.4, .6, .6, .3] },
  church_side: { as: 'plaster', colour: 'c9c7c0', o: [.62, .1, 1, .9], A: 'b5b0a4', B: '8f887a', runs: [.7, .6, .85, .9] },
  arch_plaster: { as: 'plaster', colour: 'd3cbbb', o: [.3, .15, 1, .7], A: 'bfb8aa', B: '9a9284', runs: [1, .7, .3, .2] },
  cream_retaining: { as: 'plaster', colour: 'ddd3ba', o: [.35, .25, 1, .8], A: 'c9bc9d', B: '9a8c72', runs: [.5, 1, .5, .5] },
  old_lime: { as: 'plaster', o: [.11, 0, .9, .5], A: 'b8937f', B: '86776a', runs: [.22, 0, .55, .3], show: '8e473a' },
  bairro_garden: { as: 'plaster', o: [.42, .22, 1, .8], A: 'b9ae98', B: '7d7263', runs: [.45, .55, .7, .45], show: 'c8bda6' },
  lavra_garden: { as: 'plaster', colour: 'd9c9a3', o: [.45, .2, 1, .8], A: 'c3b08a', B: '8c7a60', runs: [.12, .15, .7, .4] },
  pink_garden: { as: 'plaster', colour: 'e3b3a8', o: [.10, .10, .6, .6], A: 'ecccc1', B: 'b9a68f', runs: [.6, .55, .5, .4] },
  pink_palace: { as: 'plaster', colour: 'e0a9a4', o: [.12, .1, .6, .7], A: 'eac8bd', B: 'c4a184', runs: [.6, 0, .55, .7] },
  ochre_plaster: { as: 'plaster', colour: 'dcb866', o: [.10, .12, .6, .6], A: 'e6d09a', B: 'c3a57a', runs: [.6, 0, .5, .3] },
  grey_post: { as: 'blocks', colour: 'bdb6a8', o: [9, .8, .5, .08], A: 'ece6da', B: '6f675c', runs: [1, .9, .5, .2] },
  terminal: { as: 'concrete', colour: 'cfc6b5', o: [4.9, 6, 0, .35], runs: [.15, .15, .15, 0] },
  grey_panels: { as: 'concrete', colour: 'b9b6ae', o: [2.4, 1.2, .3, .12], runs: [.4, .6, .6, .1] },
  white_concrete: { as: 'concrete', colour: 'e3e0d6', o: [4, 2.5, .2, .12], runs: [.8, .75, .45, .2] },
  rough_concrete: { as: 'concrete', colour: 'b7b0a2', o: [4, 9, 1, .25], runs: [.6, .5, .3, .1] },
  corner_white: { as: 'blocks', colour: 'e4e0d6', o: [1.15, .5, .6, .06], A: 'f4f0e8', B: '857f74', runs: [.9, 0, .4, 0], rough: .85 },
  office_slabs: { as: 'blocks', o: [1.25, .6, .75, .22], A: 'e9e4da', B: '77736b', runs: [.55, 0, .45, 0], show: 'd6cdbd' },
  own_concrete: { as: 'concrete', o: [4, 2.5, .2, .12], runs: [.8, 0, .3, .2], show: 'e3e0d6' },
  bare_concrete: { as: 'concrete', o: [2.5, 9, 0, .35], runs: [.5, .2, .4, .6], show: 'a39e93' },
  blue_sheet: { as: 'sheet', colour: 'bccad3', o: [.20, 2, 3.2], runs: [.5, .25, .2, 0], rough: .55 },
  climber: { as: 'climber', colour: 'c9bda6', o: [.35], A: '8c5a46', B: '4d6b2a', high: 6, m: 5 },
  basalt: { as: 'rock', colour: '6b655c', o: [1.3, .8], A: '857660', B: '4b5a2c', m: 6 },
  moorish: { as: 'star', times: 1, o: [1.5], show: '8a4a2e', m: 2, rough: .3 },
  passage: { as: 'fields', times: 1, o: [1.2, 2.55, 5], show: 'a08a5c', m: 4, rough: .3 },
  scrawls: { as: 'scrawl', o: [.8], show: 'd8cfc0', m: 9 },
  stop_tiles: { as: 22, colour: 'dfe3e8', ink: '5a78b8', m: 1, to: 2.3, rough: .3 },
  t_lavra: { as: 21, colour: 'e9e6da', ink: '3f5f8f', m: 1 }, t_green_brick: { as: 23, colour: '1f7a45', ink: '0b2a1a', m: 1.4 }, t_blue_house: { as: 24, colour: '3f6fb5', ink: 'dfe6ee', m: 1 }, t_ochre: { as: 25, colour: 'd9b04f', ink: '7a4a22', m: 1 },
  t_pink: { as: 26, colour: 'ead3cc', ink: 'b0555a', m: 1 }, t_blue_net: { as: 27, colour: '6f8fc0', ink: 'e6ebf0', m: 1 }, t_slant: { as: 28, colour: '1d5a5e', ink: 'dfe6dd', m: 1 }, t_dark_green: { as: 28, colour: '2f6b3f', ink: '9fc08a', m: 1 },
};
// Rows: material name (or /pattern/), look (or null: only the shared dirt), then: much and kind as in wear.js, foot: height of the ground (number, [z, slope east, slope north] or a function of x and y); mine: the material is on no other mesh and is changed itself, not a copy; edges: foot and top edge come from the wall itself (for walls that are simple upright strips); sunk: metres of the wall below the ground; top: height of the top edge, when it is straight; box: [x0, x1, y0, y1, z0, z1] in project metres, only this piece; tone: only these corner colours of the model; round: [x, y, radius], only the walls within 5 m of this circle
export const PLACES = {
  bairro_alto: [{ of: 'bairro_oldwall', look: 'bairro_garden', edges: true, mine: true, much: 1.1, calm: 1 }],      // walls of courts, gardens and low houses (oldwall.py): each keeps its own dull colour
  bairro_back: [{ of: 'bairro_back_wall', look: 'bairro_garden', edges: true, mine: true, much: 1, calm: .7 }],      // houses inside the blocks
  duque: [{ of: /^duque_plaster_\d$/, look: 'old_lime', edges: true, much: 1, calm: 1 }],      // red garden wall, white foot, pale and yellow side walls: all keep their own colour
  lavra: [
    { of: 'lv_plaster', look: 'brown_wall', edges: true, sunk: 1, much: 1.2, box: [61.4, 73, 496, 504] },
    { of: 'lv_plaster', look: 'lavra_garden', edges: true, sunk: 1, much: .9, calm: .7 },
    { of: 'lv_stop', look: 'stop_tiles', edges: true, sunk: 1.5, kind: 'tiles', much: .8 },
  ],
  cross_vitoria: [{ of: 'cross_vitoria_shell', look: null, kind: 'plaster', much: 1.1, foot: -3, box: [-66.4, -56, -334.6, -332.4, -2, 16] }],
  martim_moniz: [{ of: 'mm_render', look: 'grey_panels', foot: 4, top: 29, much: .9, tone: [[.86, .84, .79]], box: [413, 419, 152.5, 155.5] }, { of: 'mm_render', look: 'grey_panels', foot: 4.6, top: 25.6, much: .9, tone: [[.86, .84, .79]], box: [430, 436, 168, 170.5] }],
  terreiro_do_trigo: [
    { of: 'trigo_blocks', look: 'fountain_marble', kind: 'stone', much: 1.5, foot: -7.4, box: [664, 690, -706, -691] },
    { of: 'trigo_plain', look: 'terminal', much: .35, foot: -7.3, tone: [[.72, .69, .62]], box: [885, 1010, -777, -682, -9, 8] },
  ],
  panteao: [{ of: 'panteao_wall', look: 'climber', edges: true, much: .4 }, { of: 'panteao_stone', look: 'own_stone', kind: 'stone', much: .8, foot: 32.5 }],
  sao_carlos: [{ of: 'sc_stone', look: null, kind: 'stone', much: .3, foot: 18 }],
  sao_vicente: [
    { of: /plaster$/, look: 'church_side', edges: true, much: 1.2, box: [966, 1059, -209, -185] },
    { of: /plaster$/, look: 'arch_plaster', edges: true, much: 1.2, box: [1054, 1068, -203, -188] },
    { of: 'sao_vicente_rubble', look: 'garden_rubble', edges: true, much: 1 },
  ],
  santo_antao: [{ of: 'sa_tiles', look: 'moorish', kind: 'tiles', much: .3, foot: 4.4 }, { of: 'sa_fields', look: 'passage', kind: 'tiles', much: .6, edges: true, sunk: -1.2 }],
  estrela: [{ of: 'estrela_stone', look: 'church_stone', kind: 'stone', much: .8, foot: 64.3, box: [-1800, -1738, 470, 545, 60, 130] }],
  restelo: [
    { of: 'rs_rubble', look: 'pale_stone', edges: true, kind: 'stone', much: .6, round: [-6048, 700, 90] }, { of: 'rs_rubble', look: 'pale_stone', edges: true, kind: 'stone', much: .6 },
    { of: 'rs_paint', look: null, much: .6, foot: [-146.686, -.019664, .091998], box: [-6103, -6008, 551, 588] }, { of: 'rs_paint', look: null, much: .6, foot: [834.199, .145199, .107775], box: [-6008, -5990, 551, 588] },      // south wall: the ground bends, 23.0 in the middle, 27.35 at the ends
    { of: 'rs_paint', look: null, much: .6, foot: 24, box: [-6145, -5955, 550, 802] }, { of: 'rs_floor_concrete', look: 'bare_concrete', much: 1.2, foot: 24 },
  ],
  'restauradores/condes.glb': [
    { of: 'rest_condes_plaster', look: null, much: .8, foot: [-2.45, -.0631, .0031] }, { of: 'rest_condes_relief', look: null, much: .5, foot: [-2.45, -.0631, .0031] },
    { of: /^rest_(ashlar|dressed)$/, look: null, kind: 'stone', much: .7, foot: [-2.45, -.0631, .0031] },
  ],
  'restauradores/north.glb': [{ of: 'rest_foz_stone', look: null, kind: 'stone', much: .8, foot: [-12.55, -.1457, -.0252] }, { of: 'rest_foz_pink', look: null, much: 1, foot: [-12.55, -.1457, -.0252] }, { of: 'rest_nor_concrete', look: null, much: .8, foot: [-12.55, -.1457, -.0252] }],
  'restauradores/east.glb': [      // the white corner house with the dome stands in this file
    { of: /^rest_(foz_stone|eden_cream)$/, look: 'corner_white', kind: 'stone', much: 1, foot: [6.03, -.0619, -.02055], box: [-103.2, -88, 334.9, 350.6] },
    { of: 'rest_foz_stone', look: null, kind: 'stone', much: .8, foot: [.435, -.0219, .00827] }, { of: 'rest_eden_cream', look: null, much: .9, foot: [.435, -.0219, .00827] },
  ],
  // places whose walls are not built yet: these are the material names to use
  sao_bento: [{ of: 'saob_stone', look: 'palace_stone', kind: 'stone', much: .5, foot: 30 }],
  belem_palace: [{ of: 'belemp_garden_plaster', look: 'pink_garden', edges: true, much: .9 }, { of: 'belemp_garden_post', look: 'grey_post', edges: true, kind: 'stone', much: 1.4 }, { of: 'belemp_annex', look: 'rough_concrete', edges: true, much: .6 }],
  arte_antiga: [{ of: 'riv_plaster', look: 'ochre_plaster', much: 1, foot: 12 }, { of: 'riv_stone', look: null, kind: 'stone', much: 1, foot: 12 }, { of: 'riv_cliff', look: 'cream_retaining', edges: true, much: 1.2 }],
  necessidades: [{ of: 'riv_plaster', look: 'pink_palace', much: 1, foot: 17 }, { of: 'riv_stone', look: null, kind: 'stone', much: 1, foot: 17 }, { of: 'riv_cliff', look: 'cream_retaining', edges: true, much: 1.4 }],
  congressos: [{ of: 'riv_white', look: 'white_concrete', much: 1, foot: -6.3 }, { of: 'riv_canopy', look: 'rough_concrete', much: 1, foot: -6.3 }, { of: 'riv_sheet', look: 'blue_sheet', much: .5, foot: -1 }],
  parque: [{ of: 'parque_quarry', look: 'basalt', edges: true, kind: 'stone', much: .3 }],
};
