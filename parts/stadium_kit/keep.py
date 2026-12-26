# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures from inside the small city -> parts/<place>/shots/*.jpg (what the owner sees).   uv run -q --with pillow python parts/stadium_kit/keep.py"""
import pathlib
from PIL import Image
R = pathlib.Path(__file__).resolve().parents[1]
LIST = dict(luz='pitch side top tunnel out gate corner air court block back near north halls_west s_west s_south s_north s_east s_yard s_yard2', alvalade='pitch side top tunnel out gate corner air court block back near shops south s_west s_south s_north s_mall s_street gate0 e_out e_in')
for p, names in LIST.items():
    for old in (R/p/'shots').glob('[0-9][0-9]-*.jpg'): old.unlink()          # our own, made anew here
    for i, n in enumerate(names.split(), 1): Image.open(R/p/'cache/city'/f'{n}.png').convert('RGB').save(R/p/'shots'/f'{i:02d}-{n}.jpg', quality=88)
    print(p, len(names.split()))
