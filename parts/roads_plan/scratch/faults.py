# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""cache/why6.txt (reach.mjs with WHY=all) as a list for city: python3 faults.py <why.txt> <out.md>"""
import re,sys
L=open(sys.argv[1]).read().split('\n'); rows=[]
for a,b in zip(L,L[1:]):
    m=re.match(r'\s+(\d+) spots: (.*)',b)
    if m: h=re.match(r'(\d+) (.*?) (\S+) (-?\d+),(-?\d+) to',a); rows.append((int(m[1]),h[1],h[2],h[3],m[2].split(' | ')))
big=[r for r in rows if r[3]!='service']; bad=[r for r in big if any(re.search(r'step|slope',q) for q in r[4])]; wall=[r for r in big if r not in bad]
t=lambda l: '\n'.join(f"| {r[1]} | {r[2]} | {r[3]} | {r[0]*.6:.0f} m | {'; '.join(r[4][:3])} |" for r in sorted(l,key=lambda r:-r[0]))
head='| Way | Name | Kind | Length | First spots (x,y: fault) |\n|---|---|---|---|---|\n'
open(sys.argv[2],'w').write(f"""# Road faults along the middle line, all 13 pieces, final build (from places, 26 December)

Driven along each mapped middle line with the car's own rules (step up or down over 0.3 m, slope over 50 %, a wall within 95 cm). The car often gets past beside it; what is really cut off stands in the message. Heights in our metres. Service roads: {len(rows)-len(big)} more in parts/roads_plan/cache/why13.txt.

## Steps and steep spots in the road ({len(bad)})
{head}{t(bad)}

## Walls and parapets in or beside the lane ({len(wall)})
{head}{t(wall)}
"""); print(len(bad),len(wall))
