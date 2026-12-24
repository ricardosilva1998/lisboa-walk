// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// keeps Rua de Santa Justa in its simple form, as when two other places are nearer: ONLY=j_aurea,j_corner node parts/baixa_cross/walkview.mjs --eval parts/baixa_cross/simple.js --out <folder> --root <package>      (e: metres to the place; 260: open, but too far to be shown in full, app/places.js)
Object.defineProperty(city.square.town.spots.all.find(p => p.folder === 'cross_justa'), 'e', { get: () => 260, set() {} }); 'cross_justa stays simple';
