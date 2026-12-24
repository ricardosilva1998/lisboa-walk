# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Takes the two fronts on Rua Áurea (95417323 and 97035280) out of data/houses.json: Rua Áurea south shows them (its data/houses_r34.json), because a front belongs to the street it faces (main, 24 December). Body, roof and walls stay here. Only together with that street; without it leave this step out (a6d526b76b08, 30 fronts). Last step of run.sh."""
import hashlib, json, pathlib
p = pathlib.Path(__file__).resolve().parent / 'data/houses.json'; F = [f for f in json.loads(p.read_text()) if f['id'] not in ('w95417323_0', 'w97035280_1')]; assert len(F) == 28, len(F)
p.write_text(json.dumps(F, ensure_ascii=False, separators=(',', ':'))); print(len(F), 'fronts', hashlib.sha256(p.read_bytes()).hexdigest()[:12])
