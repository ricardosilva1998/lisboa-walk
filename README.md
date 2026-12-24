# Lisboa, a walk in your browser

Walk through Lisbon in your browser. Nothing to install.

**[Start walking](https://lisboa-walk-production.up.railway.app)** · [How it was built](docs/how-it-was-built.md) · [Road map](ROADMAP.md) · [Credits](CREDITS.md)

![Praça do Comércio with the Rua Augusta arch](menu/landing/pic/hero-1280.webp)

The project began on 22 December 2026 as an empty folder. Two days later you can start in Rossio and walk up to Chiado, along the Avenida da Liberdade or down to the river. The focus is realism first. New features come as we go.

| | |
|---|---|
| ![Fountain and wave paving in Rossio](menu/landing/pic/hero-waves-1280.webp) | ![Tram in Rua da Prata](menu/landing/pic/hero-tram-1280.webp) |
| Rossio, with its wave paving | The old tram in Rua da Prata |
| ![Tiled houses in the Baixa](menu/landing/pic/hero-tiles-1280.webp) | ![The ruined nave of the Carmo church](menu/landing/pic/hero-nave-1280.webp) |
| Tiled houses in the Baixa | The open nave of the Carmo church |

All four pictures come from the walk itself. Best on a computer, in Chrome, with a mouse and keyboard.

## How it works

- **Open data** gives the position of the houses, the slope of the streets and the height of the roofs.
- **Blender** builds the places. Nobody drags a mouse: Python scripts make the shapes, paint the surfaces and work out the soft shade.
- **three.js** draws everything in the browser. Detailed places load when you come near, and about 22,900 plain houses fill the city around them.
- **About 60 Claude sessions** work side by side, each on one street or one topic. One person decides what gets built and has the last word.

[How it was built](docs/how-it-was-built.md) tells the whole story, mistakes included.

## What is in this repository

| Folder | What it holds |
|---|---|
| `parts/` | One folder for each place or kit: the Blender scripts, and the code that puts the result into the walk |
| `app/` | The walk: moving, loading places, light and shaders |
| `city/`, `far/` | Streets built by rules, and the simple city around the detailed places |
| `drive/` | Cars, and the streets' calculated ways |
| `menu/` | Landing page, start screen, map and loading screen |
| `publish/` | Packs everything into an online version and checks it |
| `tools/` | Tests that look for holes, steps and closed streets, and other helpers |

**This is the code to read, not a ready-made copy of the city.** The 3D models, the surfaces and the raw map data are not included, because they are large and made by the scripts or downloaded from the sources in the [credits](CREDITS.md). We also left out the car, the music and the scripts that paint the signs and logos of real companies. So `npm start` alone will not show you the city: use the [online version](https://lisboa-walk-production.up.railway.app) for that.

The scripts don't run from this repository alone either. Most of them read map data, measurements or results of an earlier step that stay on our side. If you want to see how something is made, good places to start are:

- `parts/fountain/` for the south fountain in Rossio, water basins, bronze and all
- `parts/torre_belem/` for a landmark built from measurements
- `city/street.py` for house rows written from a list
- `app/walk.js` for walking, and `app/places.js` for loading places on the way
- `tools/waysout.mjs` for the test that tries to get stuck

## Follow

[X](https://x.com/R1C4RD098) · [Instagram](https://www.instagram.com/r1card0s98/) · [Reddit](https://www.reddit.com/user/R1C4RD0R6/submitted/) · [LinkedIn](https://www.linkedin.com/feed/update/urn:li:activity:7541817948861091840/) · [GitHub](https://github.com/ricardosilva1998)

## Licence

Open source under the [Apache License 2.0](LICENSE). Use it, change it and build your own city with it.

**Keep the credit.** If you share this work or something built from it, keep the [NOTICE](NOTICE) file and the copyright line in each file. They say that Lisboa was originally made by [ricardosilva1998](https://github.com/ricardosilva1998). The licence requires it.

If you put your own version online, a visible line such as "Based on Lisboa by ricardosilva1998", with a link to this repository, would be very kind.

Map data, free materials and the logos of other projects keep the licences of their makers, listed in the [credits](CREDITS.md).
