# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Cuts the filmed shots on the bars of "Sotaque de Mar" and lays titles and music over them. The song's last chord sounds at 28.4 s, over the title.
uv run --with pillow python3 parts/film/cut.py <edit.json> <folder with shots> <out.mp4>      edit.json: {"size": [1920, 1080], "shots": [["fly", 3], ...], "titles": [["1", from, to], ...]}"""
import json, pathlib, subprocess, sys, tempfile
BARS = [149.55, 150.89, 152.23, 153.57, 154.90, 156.24, 157.58, 158.92, 160.26, 161.61, 162.95, 164.29, 165.63, 166.98, 168.33, 169.68, 171.05, 172.42, 173.78, 175.15]
FPS, LENGTH, HERE = 60, 30, pathlib.Path(__file__).parent
def frames(shots):      # how many pictures each shot needs
    at = [round((b - BARS[0]) * FPS) for b in BARS] + [LENGTH * FPS]; out, k = [], 0
    for name, bars in shots: out.append((name, at[k + bars] - at[k])); k += bars
    assert k == len(at) - 1, f'{k} bars instead of {len(at) - 1}'; return out
if __name__ == '__main__':
    edit, src, out = json.loads(pathlib.Path(sys.argv[1]).read_text()), pathlib.Path(sys.argv[2]), sys.argv[3]; W, H = edit['size']; tmp = pathlib.Path(tempfile.mkdtemp()); n = 0
    for name, need in frames(edit['shots']):
        have = sorted((src / name).glob('*.jpg')); assert len(have) >= need, f'{name}: {len(have)} pictures, {need} needed'
        for f in have[:need]: (tmp / f'{n:04d}.jpg').symlink_to(f.resolve()); n += 1
    subprocess.run([sys.executable, HERE / 'titles.py', str(W), str(H), tmp], check=True)
    graph = f'[0]scale={W}:{H}:flags=lanczos[v0]'
    for i, (t, a, b) in enumerate(edit['titles']): graph += f';[{i + 2}]format=rgba,fade=in:st={a}:d=0.25:alpha=1,fade=out:st={b - .3}:d=0.3:alpha=1[t{i}];[v{i}][t{i}]overlay=enable=\'between(t,{a},{b})\'[v{i + 1}]'
    graph += f";[v{len(edit['titles'])}]fade=out:st={LENGTH - .7}:d=0.7,format=yuv420p[v];[1]afade=in:d=0.03,afade=out:st={LENGTH - 1}:d=1,loudnorm=I=-14:TP=-1.5,aresample=48000[a]"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', tmp / '%04d.jpg', '-ss', str(BARS[0] - .02), '-t', str(LENGTH), '-i', HERE.parent.parent / 'menu/music/sotaque-de-mar-1.mp3', *[x for t, *_ in edit['titles'] for x in ('-loop', '1', '-framerate', str(FPS), '-t', str(LENGTH), '-i', tmp / f'{t}.png')], '-filter_complex', graph, '-map', '[v]', '-map', '[a]', '-t', str(LENGTH), '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-profile:v', 'high', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', out], check=True)
    for f in tmp.iterdir(): f.unlink()
    tmp.rmdir(); print(out, n, 'pictures', round(pathlib.Path(out).stat().st_size / 1e6, 1), 'MB')
