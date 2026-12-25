// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/windows/sheet.mjs out.jpg a.png b.png [c d ...]      pictures side by side, two a row (before left, after right)
import sharp from 'sharp'; const [out, ...f] = process.argv.slice(2), { width: w, height: h } = await sharp(f[0]).metadata(), G = 10;
await sharp({ create: { width: 2 * w + G, height: Math.ceil(f.length / 2) * (h + G) - G, channels: 3, background: '#000' } }).composite(f.map((input, i) => ({ input, left: i % 2 * (w + G), top: (i >> 1) * (h + G) }))).jpeg({ quality: 86 }).toFile(out);
