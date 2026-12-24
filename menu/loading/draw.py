# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""python3 menu/loading/draw.py      writes title.svg and the figures *.svg: everything drawn by us, no fonts, no picture from outside."""
import math, pathlib
HERE = pathlib.Path(__file__).parent
INK = '#101315'

# ---------- block letters of our own: polygons in a cell 100 high; the second list of points is the hole
L = {
 'G': (60, [(12,0),(48,0),(60,12),(60,34),(39,34),(39,20),(21,20),(21,80),(39,80),(39,63),(31,63),(31,45),(60,45),(60,88),(48,100),(12,100),(0,88),(0,12)]),
 'R': (60, [(0,0),(48,0),(60,12),(60,46),(51,56),(61,68),(61,100),(40,100),(40,72),(32,63),(21,63),(21,100),(0,100)], [(21,19),(39,19),(39,44),(21,44)]),
 'A': (62, [(15,0),(47,0),(62,100),(41,100),(38.5,81),(23.5,81),(21,100),(0,100)], [(29,27),(33,27),(36.5,62),(25.5,62)]),
 'N': (60, [(0,0),(20,0),(40,47),(40,0),(60,0),(60,100),(41,100),(20,53),(20,100),(0,100)]),
 'D': (60, [(0,0),(46,0),(60,14),(60,86),(46,100),(0,100)], [(21,20),(39,20),(39,80),(21,80)]),
 'E': (50, [(0,0),(50,0),(50,20),(21,20),(21,39),(44,39),(44,58),(21,58),(21,80),(50,80),(50,100),(0,100)]),
 'F': (50, [(0,0),(50,0),(50,20),(21,20),(21,41),(44,41),(44,61),(21,61),(21,100),(0,100)]),
 'T': (56, [(0,0),(56,0),(56,21),(38.5,21),(38.5,100),(17.5,100),(17.5,21),(0,21)]),
 'U': (60, [(0,0),(21,0),(21,80),(39,80),(39,0),(60,0),(60,87),(47,100),(13,100),(0,87)]),
 'I': (22, [(0,0),(22,0),(22,100),(0,100)]),
 'S': (60, [(12,0),(48,0),(60,12),(60,33),(39,33),(39,20),(21,20),(21,38),(49,42),(60,53),(60,88),(48,100),(12,100),(0,88),(0,67),(21,67),(21,80),(39,80),(39,62),(11,58),(0,47),(0,12)]),
 'L': (49, [(0,0),(21,0),(21,80),(49,80),(49,100),(0,100)]),
 'C': (59, [(12,0),(47,0),(59,12),(59,36),(38,36),(38,20),(21,20),(21,80),(38,80),(38,64),(59,64),(59,88),(47,100),(12,100),(0,88),(0,12)]),
 'H': (60, [(0,0),(21,0),(21,39),(39,39),(39,0),(60,0),(60,100),(39,100),(39,60),(21,60),(21,100),(0,100)]),
 'O': (60, [(12,0),(48,0),(60,12),(60,88),(48,100),(12,100),(0,88),(0,12)], [(21,20),(39,20),(39,80),(21,80)]),
}
def word(text, x, y, h, gap=7, warp=lambda x, y: (x, y)):      # one path; warp bends the finished row
    k, d = h / 100, ''
    for c in text:
        if c == ' ': x += 26 * k; continue
        w, *loops = L[c]
        for p in loops:
            q = []
            for (ax, ay), (bx, by) in zip(p, p[1:] + p[:1]): q += [warp(x + (ax + (bx - ax) * i / 4) * k, y + (ay + (by - ay) * i / 4) * k) for i in range(4)]      # fine enough to bend
            d += 'M' + 'L'.join(f'{a:.1f} {b:.1f}' for a, b in q) + 'Z'
        x += (w + gap) * k
    return d, x - gap * k

# ---------- brush letters: a flat brush pushed along curves
def curve(start, *parts, n=22):
    p, out = start, [start]
    for a, b, c in parts:
        out += [tuple((1-t)**3*p[i] + 3*(1-t)**2*t*a[i] + 3*(1-t)*t*t*b[i] + t**3*c[i] for i in (0, 1)) for t in (j / n for j in range(1, n + 1))]; p = c
    return out
def brush(pts, thick, thin, nib=-.75, taper=(.35, .25)):      # width follows the direction, the ends run out
    left, right, n = [], [], len(pts)
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(0, i-1)], pts[min(n-1, i+1)]; t = math.atan2(b[1]-a[1], b[0]-a[0]); u = i / (n - 1)
        w = (thin + (thick - thin) * abs(math.sin(t - nib))) / 2 * min(1, .3 + u / taper[0] * .7 if taper[0] else 1, .15 + (1 - u) / taper[1] * .85 if taper[1] else 1)
        left.append((x - math.sin(t) * w, y + math.cos(t) * w)); right.append((x + math.sin(t) * w, y - math.cos(t) * w))
    return 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in left + right[::-1]) + 'Z'
def lisboa(X, Y, k):
    s = lambda pts: [(X + (x * 1.3 - .22 * (y - 100)) * k, Y + (y - 100) * k) for x, y in pts]
    T, t = 14.5 * k, 5 * k
    return [brush(s(c), T, t, taper=e) for c, e in (
      (curve((60,20), ((58,-6),(30,-8),(28,20)), ((26,50),(36,70),(14,94)), ((4,104),(-10,96),(-2,86)), ((10,74),(34,112),(66,88))), (.1,.1)),
      (curve((68,56), ((66,70),(56,98),(68,99)), ((78,99),(86,84),(98,60))), (.1,.2)),
      (curve((98,55), ((94,72),(116,76),(106,92)), ((100,102),(86,99),(86,90))), (.1,.2)),
      (curve((104,94), ((128,86),(150,30),(146,8)), ((142,-8),(128,20),(124,80)), ((122,104),(150,104),(152,76)), ((152,60),(138,60),(130,74))), (.25,.15)),
      (curve((148,82), ((160,82),(172,70),(180,60)), n=12), (.2,.2)),
      (curve((186,60), ((162,50),(152,99),(172,99)), ((194,99),(198,62),(182,60)), ((184,78),(202,76),(212,68))), (.1,.2)),
      (curve((234,64), ((212,48),(196,99),(214,99)), ((226,99),(234,76),(238,58))), (.1,.1)),
      (curve((238,58), ((232,76),(226,100),(240,99)), ((252,98),(262,86),(272,72))), (.1,.3)),
      (curve((76,26), ((80,28),(84,36),(76,42)), n=8), (.3,.3)))]
def swoosh(X, Y, w):      # the brush runs dry: one body and three hairs
    return [brush(curve((X, Y + 16 + d), ((X + w*.3, Y - 10 + d), (X + w*.7, Y - 14 + d), (X + w*e, Y + 4 + d*1.6))), a, a * .5, taper=(.08, .5)) for d, a, e in ((0, 17, 1), (12, 5, .93), (-10, 4, 1.05), (18, 3, .8))]

def title():
    W, H = 1400, 780; bend = lambda x, y: (x, y + (y - 150) * .16 * ((x - W/2) / (W/2))**2 - 26 * math.sin(math.pi * x / W))      # taller at both ends, arched
    d1, e1 = word('GRANDE TURISTA', 0, 0, 100); s1 = 1240 / e1; d2, e2 = word('ALFACINHA', 0, 0, 100); s2 = 1040 / e2
    a, _ = word('GRANDE TURISTA', 80, 70, 100 * s1, warp=bend); b, _ = word('ALFACINHA', 180, 82 + 100 * s1, 100 * s2, warp=bend); rows = a + b
    y1, y2 = 70 + 62 * s1, 82 + 100 * s1 + 62 * s2; brushy = lisboa(800, 632, 1.3) + swoosh(800, 662, 500)
    all_ = ''.join(brushy)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><defs><clipPath id="t"><path clip-rule="evenodd" d="{rows}"/></clipPath></defs>
<g stroke-linejoin="round"><path d="{rows}" transform="translate(9 14)" fill="{INK}" stroke="{INK}" stroke-width="34"/><path d="{rows}" fill="{INK}" stroke="{INK}" stroke-width="34"/><path d="{rows}" fill="none" stroke="#fff6dc" stroke-width="12"/><path d="{rows}" fill="#f8b90f" fill-rule="evenodd" stroke="{INK}" stroke-width="4"/>
<g clip-path="url(#t)"><path d="M0 {y1:.0f}Q700 {y1-46:.0f} 1400 {y1+8:.0f}V{70+100*s1+4:.0f}Q700 {40+100*s1:.0f} 0 {70+100*s1+10:.0f}Z" fill="#ee6a1c"/><path d="M0 {y2+6:.0f}Q700 {y2-40:.0f} 1400 {y2+6:.0f}V{100+100*(s1+s2):.0f}H0Z" fill="#ee6a1c"/></g>
<path d="{all_}" transform="translate(6 9)" fill="{INK}" stroke="{INK}" stroke-width="24"/><path d="{all_}" fill="{INK}" stroke="{INK}" stroke-width="24"/><path d="{all_}" fill="#fff"/></g></svg>'''

FIGURES = {}
def figure(f): FIGURES[f.__name__] = f; return f

@figure
def pigeon():
    body = 'M486 178C478 118 436 84 388 86C330 89 296 134 298 190C300 252 276 296 232 346C158 432 108 546 92 668L26 868L132 902C214 880 282 862 344 852C500 866 636 776 662 628C682 500 616 408 540 346C506 316 492 282 488 246Z'
    wing = 'M214 392C320 380 438 466 446 604C450 716 330 802 52 872C74 700 116 508 214 392Z'
    chain = 'M246 336C262 430 350 486 430 484C500 480 546 428 544 352'
    chefe, w = word('O CHEFE', 0, 0, 46, gap=9)
    ruff = ''.join(f'<path d="M{x} {y}q14 20 34 16" />' for x, y in ((330,300),(372,322),(418,316),(350,352),(398,364),(446,356),(312,262),(364,276),(410,270),(452,300)))
    nata = ' '.join(f'{452+math.cos(a)*r:.1f},{560+math.sin(a)*r:.1f}' for i in range(40) for a, r in [(i*math.pi/20, 66 if i % 2 else 58)])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 1330" stroke-linejoin="round" stroke-linecap="round"><defs><clipPath id="b"><path d="{body}"/></clipPath><clipPath id="w"><path d="{wing}"/></clipPath></defs>
<g stroke="{INK}" stroke-width="11">
<path d="M196 1090H560L540 1340H216Z" fill="#e9dfc4"/><path d="M430 1090H560L540 1340H452Z" fill="#a99a78" stroke="none"/><path d="M262 1100L270 1340M326 1100L330 1340M392 1100V1340M456 1100L452 1340M514 1100L504 1340" stroke-width="7"/>
<path d="M150 1000C150 1056 190 1092 232 1092H524C566 1092 606 1056 606 1000Z" fill="#e9dfc4"/><path d="M470 1000H606C606 1056 566 1092 524 1092H452C480 1066 480 1030 470 1000Z" fill="#a99a78" stroke="none"/><path d="M150 1000C150 1056 190 1092 232 1092H524C566 1092 606 1056 606 1000Z" fill="none"/>
<path d="M104 912H652V1004H104Z" fill="#f7efd8"/><path d="M104 976H652V1004H104Z" fill="#a99a78" stroke="none"/><path d="M104 912H652V1004H104Z" fill="none"/></g>
<g transform="translate({378-w/2:.0f} 1024)"><path d="{chefe}" fill="{INK}" fill-rule="evenodd"/></g>
<g stroke="{INK}" stroke-width="9" fill="#e8607a"><path d="M352 830V884C330 892 300 900 292 922H322L340 912L346 934H372L374 908L398 926H424C418 900 396 890 382 882V830Z"/><path d="M466 826V880C444 888 414 896 406 920H436L454 910L460 934H486L488 906L514 924H540C534 898 510 888 496 880V826Z"/></g>
<path d="{body}" fill="#8fa3b8" stroke="{INK}" stroke-width="13"/>
<g clip-path="url(#b)"><path d="M700 380C640 560 560 700 380 790C300 830 200 850 60 880V960H720Z" fill="#5d7189"/><path d="M596 420C640 480 652 560 634 640C626 560 610 500 572 436Z" fill="#c9d6e2"/>
<path d="M250 250C330 236 440 232 520 250L600 400C520 470 330 470 200 380Z" fill="#1f8a6b"/><path d="M200 340C300 420 480 430 580 350L600 420C520 500 320 490 190 400Z" fill="#8a3a8f"/><path d="M430 250C452 300 470 360 470 440L620 420L520 240Z" fill="#125443" opacity=".75"/>
<g fill="none" stroke="#7fe0a8" stroke-width="6">{ruff}</g>
<path d="M298 190C300 252 290 270 262 312L240 240L280 90L400 60L360 110C320 130 330 180 330 220Z" fill="#b7c6d5"/></g>
<path d="{wing}" fill="#a9bacb" stroke="{INK}" stroke-width="10"/>
<g clip-path="url(#w)"><path d="M446 560C440 700 320 780 40 850V900L460 860Z" fill="#6c8098"/><path d="M130 540C240 560 340 620 420 700L396 740C310 660 210 604 112 590ZM98 640C200 660 290 710 360 770L326 800C250 744 170 706 84 696Z" fill="#27313d"/><path d="M196 440C250 430 320 460 360 510M176 486C236 478 300 500 346 548" fill="none" stroke="{INK}" stroke-width="6"/></g>
<path d="M92 668L26 868L132 902L330 840M70 740L180 860M52 800L120 878" fill="none" stroke="{INK}" stroke-width="9"/>
<g fill="none"><path d="{chain}" stroke="{INK}" stroke-width="44"/><path d="{chain}" stroke="#c77a06" stroke-width="28"/><path d="{chain}" stroke="#ffce2e" stroke-width="28" stroke-dasharray="5 34"/><path d="{chain}" stroke="{INK}" stroke-width="28" stroke-linecap="butt" stroke-dasharray="5 34" stroke-dashoffset="-19"/><path d="{chain}" stroke="#fff3b0" stroke-width="6" stroke-dasharray="7 32" stroke-dashoffset="2" transform="translate(-3 -6)"/></g>
<g stroke="{INK}"><circle cx="446" cy="492" r="17" fill="#ffce2e" stroke-width="9"/><polygon points="{nata}" fill="#e09a1a" stroke-width="10"/><circle cx="452" cy="560" r="44" fill="#ffd84a" stroke-width="7"/></g><path d="M426 540q14-14 28-4q-6 18-28 4ZM462 566q18-8 22 6q-14 12-22-6ZM432 578q12-4 14 8q-12 6-14-8Z" fill="#7a3208"/><path d="M414 544C422 528 436 520 452 520" fill="none" stroke="#fff" stroke-width="8"/>
<path d="M480 172C522 156 566 180 588 236C566 240 548 236 534 232C520 240 498 246 482 246Z" fill="#3a3f49" stroke="{INK}" stroke-width="10"/><path d="M482 214C512 206 540 214 562 232" fill="none" stroke="{INK}" stroke-width="7"/><path d="M476 176C486 150 520 150 526 176C520 194 494 200 480 196Z" fill="#f4eee0" stroke="{INK}" stroke-width="8"/>
<circle cx="414" cy="176" r="35" fill="#ff7a1f" stroke="{INK}" stroke-width="9"/><circle cx="424" cy="184" r="15" fill="{INK}"/><circle cx="430" cy="178" r="4.5" fill="#fff"/><path d="M374 178C374 138 400 130 420 134C446 140 456 164 452 184C430 174 402 168 374 178Z" fill="#7488a0" stroke="{INK}" stroke-width="9"/><path d="M364 140C392 118 432 122 466 154" fill="none" stroke="{INK}" stroke-width="13"/><path d="M386 220C402 232 426 232 442 220" fill="none" stroke="{INK}" stroke-width="6"/>
</svg>'''

@figure
def driver():      # not shown, see waiter
    face = 'M304 190C296 330 304 408 338 462C368 508 410 532 452 532C500 530 546 502 572 454C600 402 604 320 594 190Z'
    crown = 'M264 176C236 116 262 60 336 40C420 20 530 24 598 52C656 78 664 132 628 184C520 150 370 148 264 176Z'
    coat = 'M20 760C34 640 96 566 214 536L360 486H544L690 540C796 580 846 660 856 760Z'
    tache = 'M448 404C420 384 376 392 346 424C330 442 312 448 296 444C314 480 362 492 402 474C424 464 440 456 450 446C462 456 478 464 500 472C542 486 590 470 604 436C590 442 570 438 554 422C522 390 478 384 448 404Z'
    hair = ''.join(f'<path d="{d}"/>' for d in ('M432 412C404 410 378 424 360 444','M438 428C414 434 396 450 380 460','M466 412C494 408 520 420 540 440','M462 428C486 434 504 448 520 458'))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -10 900 870" stroke-linejoin="round" stroke-linecap="round"><defs><clipPath id="f"><path d="{face}"/></clipPath><clipPath id="c"><path d="{coat}"/></clipPath><clipPath id="h"><path d="{crown}"/></clipPath><clipPath id="m"><path d="{tache}"/></clipPath></defs>
<path d="{coat}" fill="#23407c" stroke="{INK}" stroke-width="13"/><g clip-path="url(#c)"><path d="M560 480L900 560V800H600C640 700 620 580 560 480Z" fill="#142650"/><path d="M80 640C120 590 170 566 230 552C180 590 140 640 124 700Z" fill="#4a74c4"/></g>
<path d="M352 470L332 540L452 690L574 540L556 470Z" fill="#dfeaf5" stroke="{INK}" stroke-width="10"/><path d="M470 560L560 470L574 540L452 690Z" fill="#9db4cc"/><path d="M424 590L452 566L482 590L470 622L500 760H408L436 622Z" fill="#b3221f" stroke="{INK}" stroke-width="9"/><path d="M470 622L500 760H462L452 622Z" fill="#6d1014"/>
<path d="M340 500L290 560L330 600L300 640L436 770L452 690L332 540ZM566 500L616 560L576 600L606 640L470 770L452 690L574 540Z" fill="#23407c" stroke="{INK}" stroke-width="10"/><path d="M566 500L616 560L576 600L606 640L470 770L452 690L574 540Z" fill="#142650" stroke="{INK}" stroke-width="10"/>
<path d="M356 440V508C390 566 440 588 454 590C480 580 524 556 552 506V440Z" fill="#c9764a" stroke="{INK}" stroke-width="10"/>
<path d="M306 268C276 244 250 262 256 304C262 348 284 376 312 372Z" fill="#e79a68" stroke="{INK}" stroke-width="10"/><path d="M276 288C290 290 298 304 296 336" fill="none" stroke="{INK}" stroke-width="6"/><path d="M594 268C626 244 650 262 644 304C638 348 616 376 588 372Z" fill="#a9552f" stroke="{INK}" stroke-width="10"/><path d="M624 288C610 290 602 304 604 336" fill="none" stroke="{INK}" stroke-width="6"/>
<path d="{face}" fill="#f0a876" stroke="{INK}" stroke-width="12"/>
<g clip-path="url(#f)"><path d="M640 200H514C540 260 556 300 548 350C540 400 560 430 540 470C520 510 480 530 440 540H640Z" fill="#c9693c"/><path d="M290 180H610V250C560 232 500 226 452 236C400 226 340 230 290 252Z" fill="#a34f2a"/><path d="M296 230H322C328 280 326 340 340 396C318 372 304 330 296 230ZM602 230H576C570 280 572 340 558 396C580 372 594 330 602 230Z" fill="#aab1b8" stroke="{INK}" stroke-width="6"/><path d="M318 470C350 450 380 480 450 484C520 480 560 450 590 440L560 560H340Z" fill="#b98a78" opacity=".55"/><path d="M322 340C334 372 356 380 380 370C366 390 338 392 318 380Z" fill="#e0764e"/></g>
<g fill="none" stroke="{INK}" stroke-width="6"><path d="M372 384C354 392 342 404 336 420M530 384C548 392 560 404 566 420"/><path d="M356 338C374 350 400 350 416 340M490 340C508 350 534 350 550 336"/></g>
<path d="M342 312C358 292 398 290 420 314C402 330 362 332 342 312Z" fill="#fff" stroke="{INK}" stroke-width="7"/><circle cx="390" cy="311" r="12" fill="#3c2a17" stroke="{INK}" stroke-width="5"/><path d="M336 308C356 284 402 284 426 314" fill="none" stroke="{INK}" stroke-width="11"/>
<path d="M486 312C504 282 546 282 564 306C546 330 508 332 486 312Z" fill="#fff" stroke="{INK}" stroke-width="7"/><circle cx="532" cy="306" r="13" fill="#3c2a17" stroke="{INK}" stroke-width="5"/><path d="M480 312C500 276 548 274 570 302" fill="none" stroke="{INK}" stroke-width="11"/>
<path d="M326 276C352 264 396 268 426 290L420 304C392 290 354 288 330 298Z" fill="#8d949c" stroke="{INK}" stroke-width="7"/><path d="M482 262C506 232 556 230 584 258L578 272C550 254 514 258 490 278Z" fill="#6b727b" stroke="{INK}" stroke-width="7"/>
<path d="M432 306C428 340 412 358 402 376C396 398 416 410 432 404C444 416 466 416 476 404C494 410 512 396 504 374C494 356 480 340 478 306" fill="#f0a876" stroke="none"/><path d="M462 300C484 340 500 356 504 376C508 398 490 408 476 404C466 416 450 414 446 410C480 396 478 350 462 300Z" fill="#c9693c"/><path d="M430 326C426 346 410 358 402 376C396 398 416 410 432 404C444 416 466 416 476 404C494 410 512 396 504 374" fill="none" stroke="{INK}" stroke-width="8"/><path d="M416 372C420 364 428 362 434 364" stroke="#ffd9b4" stroke-width="8" fill="none"/>
<path d="M418 484C440 496 466 496 488 482" fill="none" stroke="{INK}" stroke-width="8"/><path d="{tache}" fill="#d5dade" stroke="{INK}" stroke-width="10"/><g clip-path="url(#m)"><path d="M452 440C500 470 560 470 610 430V500H300C340 486 420 480 452 440Z" fill="#8d949c"/></g><g fill="none" stroke="{INK}" stroke-width="5">{hair}</g>
<g transform="translate(0 -28)"><path d="{crown}" fill="#23407c" stroke="{INK}" stroke-width="12"/><g clip-path="url(#h)"><path d="M520 10H700V220H540C580 150 570 70 520 10Z" fill="#142650"/><path d="M276 110C290 76 330 62 380 54C340 76 312 96 300 132Z" fill="#4a74c4"/></g>
<path d="M272 172C380 142 520 144 626 178L616 236C520 206 380 206 284 236Z" fill="#142650" stroke="{INK}" stroke-width="10"/><path d="M280 196C384 168 516 168 620 200" fill="none" stroke="#f8b90f" stroke-width="9"/>
<path d="M280 232C380 200 520 200 620 232C614 262 580 270 548 262C490 248 412 248 352 264C318 272 288 262 280 232Z" fill="#191d24" stroke="{INK}" stroke-width="10"/><path d="M318 240C366 226 420 222 462 224" fill="none" stroke="#8fa8cc" stroke-width="8"/>
<path d="M450 94L484 110V146C484 168 466 180 450 186C434 180 416 168 416 146V110Z" fill="#f8b90f" stroke="{INK}" stroke-width="8"/><path d="M434 128H466V152H434ZM440 160H460" fill="none" stroke="{INK}" stroke-width="6"/></g>
<g stroke="{INK}" stroke-width="7" fill="#f8b90f"><circle cx="392" cy="776" r="13"/><circle cx="262" cy="640" r="11"/><circle cx="642" cy="640" r="11"/></g>
<path d="M-20 752H920V880H-20Z" fill="#f8b90f" stroke="{INK}" stroke-width="13"/><path d="M-20 752H920V782H-20Z" fill="#fff0d2" stroke="{INK}" stroke-width="10"/><path d="M-20 834H920V880H-20Z" fill="#d98304"/>
<path d="M96 744C90 700 130 668 190 664C300 656 420 668 520 690L540 756H120Z" fill="#23407c" stroke="{INK}" stroke-width="12"/><path d="M110 744C170 722 380 730 534 742L538 752H116Z" fill="#142650"/><path d="M500 676L556 688L568 756H516Z" fill="#dfeaf5" stroke="{INK}" stroke-width="9"/>
<path d="M556 690C600 664 660 670 700 692C716 702 722 714 720 734L584 748L566 752Z" fill="#f0a876" stroke="{INK}" stroke-width="10"/><g fill="#f0a876" stroke="{INK}" stroke-width="8"><path d="M584 716C586 696 614 696 618 716V781C618 803 586 803 585 781Z"/><path d="M618 712C620 692 648 692 652 712V784C652 806 620 806 619 784Z"/><path d="M652 716C654 696 682 696 686 716V781C686 803 654 803 653 781Z"/><path d="M685 726C687 706 715 706 719 726V784C719 806 687 806 686 784Z"/></g><g fill="#ffd9b4" stroke="{INK}" stroke-width="4"><path d="M593 775h16v8q-8 9 -16 0Z"/><path d="M627 778h16v8q-8 9 -16 0Z"/><path d="M661 775h16v8q-8 9 -16 0Z"/><path d="M694 778h16v8q-8 9 -16 0Z"/></g><path d="M604 698q12-8 24-2M646 694q12-4 22 4" fill="none" stroke="{INK}" stroke-width="5"/>
</svg>'''

@figure
def bridge():      # the red bridge from the side: two towers, the cable with its hangers, a lattice under the road
    W, A, B, TOP, DECK = 1500, 430, 1070, 40, 300
    sag = lambda x: (TOP + 14 + 236 * (1 - ((x - 750) / 320) ** 2)) if A <= x <= B else TOP + 14 + (DECK - TOP - 30) * (((A - x) if x < A else (x - B)) / 430) ** .85
    cable = 'M' + 'L'.join(f'{x} {sag(x):.1f}' for x in range(0, W + 1, 10)); hang = ''.join(f'M{x} {sag(x):.0f}V{DECK}' for x in range(22, W, 32) if sag(x) < DECK - 12 and min(abs(x - A), abs(x - B)) > 24)
    zig = 'M0 336' + ''.join(f'L{x + 16} 304L{x + 32} 336' for x in range(0, W, 32))
    def tower(x):
        legs = f'M{x-26} {TOP}H{x-10}L{x-14} 452H{x-38}ZM{x+10} {TOP}H{x+26}L{x+38} 452H{x+14}Z'; bars = ''.join(f'M{x-22-i*2} {y}L{x+22+i*2} {y+58}M{x+22+i*2} {y}L{x-22-i*2} {y+58}' for i, y in enumerate((60, 124, 188, 352)))
        return f'<path d="{bars}" stroke="{INK}" stroke-width="13"/><path d="{bars}" stroke="#e8482c" stroke-width="6"/><path d="{legs}" fill="#e8482c" stroke="{INK}" stroke-width="8"/><path d="M{x+18} {TOP}H{x+26}L{x+38} 452H{x+27}Z" fill="#9c2414"/><path d="M{x-54} 446H{x+54}V500H{x-54}Z" fill="#f0e2c4" stroke="{INK}" stroke-width="8"/><path d="M{x+20} 450H{x+50}V496H{x+20}Z" fill="#a99a78"/>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} 520" fill="none" stroke-linejoin="round"><path d="{hang}" stroke="{INK}" stroke-width="4"/>{tower(A)}{tower(B)}
<path d="{cable}" stroke="{INK}" stroke-width="17"/><path d="{cable}" stroke="#e8482c" stroke-width="7"/>
<path d="M-20 {DECK}H1520V340H-20Z" fill="#9c2414" stroke="{INK}" stroke-width="9"/><path d="{zig}" stroke="{INK}" stroke-width="9"/><path d="{zig}" stroke="#ff7a52" stroke-width="4"/><path d="M-20 {DECK-4}H1520V{DECK+9}H-20Z" fill="#ffb08a" stroke="{INK}" stroke-width="6"/></svg>'''

def tart(x, y, w=118, turn=0):      # a pastel de nata, x and y the middle of its foot
    h, r = w * .42, w / 2; flute = ''.join(f'M{r*q:.0f} {-h+4:.0f}L{r*q*.78:.0f} -3' for q in (-.7, -.42, -.14, .14, .42, .7))
    return f'<g transform="translate({x} {y}) rotate({turn})" stroke="{INK}"><path d="M{-r:.0f} {-h:.0f}L{-r*.76:.0f} 0H{r*.76:.0f}L{r:.0f} {-h:.0f}Z" fill="#e8a13a" stroke-width="7"/><path d="M{r*.3:.0f} {-h:.0f}L{r*.22:.0f} 0H{r*.76:.0f}L{r:.0f} {-h:.0f}Z" fill="#b8661a" stroke="none"/><path d="{flute}" stroke-width="4"/><path d="M{-r:.0f} {-h:.0f}L{-r*.76:.0f} 0H{r*.76:.0f}L{r:.0f} {-h:.0f}" fill="none" stroke-width="7"/><ellipse cy="{-h:.0f}" rx="{r:.0f}" ry="{w*.13:.0f}" fill="#ffd84a" stroke-width="7"/><path d="M{-r*.5:.0f} {-h-3:.0f}q{r*.2:.0f} -8 {r*.42:.0f} 0q-{r*.2:.0f} 9 -{r*.42:.0f} 0ZM{r*.15:.0f} {-h+4:.0f}q{r*.2:.0f} -9 {r*.5:.0f} -2q-{r*.2:.0f} 9 -{r*.5:.0f} 2Z" fill="#7a3208" stroke="none"/></g>'

@figure
def tower():      # the boss guards a tower of custard tarts
    all_ = pigeon(); bird = all_[all_.index('<defs>'):all_.index('<g stroke=')] + all_[all_.index('</g>', all_.index('transform="translate(')) + 4:-6]
    pile = ''.join(tart(350 + 26 * math.sin(i * .95), 1160 - i * 76, 196 - i * 3, 5 * math.sin(i * 1.4)) for i in range(10))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 1330" stroke-linejoin="round" stroke-linecap="round"><path d="M330 1230H400L420 1340H310Z" fill="#3a3f49" stroke="{INK}" stroke-width="11"/><path d="M40 1196H680C680 1228 640 1240 600 1240H120C80 1240 40 1228 40 1196Z" fill="#f7efd8" stroke="{INK}" stroke-width="12"/><path d="M470 1204H672C666 1224 636 1234 600 1234H430Z" fill="#a99a78"/><path d="M150 1160H560C552 1186 520 1196 490 1196H220C190 1196 158 1186 150 1160Z" fill="#fff" stroke="{INK}" stroke-width="10"/><path d="M400 1166H552C544 1184 516 1190 490 1190H370Z" fill="#9db4cc"/>{pile}<g transform="translate(188 14) scale(.42)">{bird}</g></svg>'''

@figure
def nata():      # the big one
    rim = lambda k, w=0: 'M' + 'L'.join(f'{450 + (350*k + 9*math.sin(i*.9*2)) * math.cos(i*math.pi/60):.1f} {250 + (128*k + 6*math.sin(i*.9*2)) * math.sin(i*math.pi/60):.1f}' for i in range(120)) + 'Z'
    folds = ''.join(f'M{450+348*c:.0f} {258+126*math.sqrt(1-c*c):.0f}Q{450+300*c:.0f} {400+70*math.sqrt(1-c*c):.0f} {450+238*c:.0f} {472+62*math.sqrt(1-c*c):.0f}' for c in [math.sin(a * .175) for a in range(-8, 9)])
    cup = 'M100 250C112 360 176 440 210 474C270 556 630 556 690 474C724 440 788 360 800 250Z'
    burnt = ('M262 226C250 196 300 176 336 184C372 178 396 200 380 222C356 232 340 250 306 244C286 246 268 242 262 226Z','M470 172C500 158 536 170 560 166C596 170 604 192 584 206C556 204 540 222 508 212C480 212 456 190 470 172Z','M428 284C430 258 480 262 502 252C540 250 580 262 574 288C556 306 520 298 500 312C468 314 430 306 428 284Z','M636 250C640 230 684 226 706 238C716 256 690 272 668 268C652 272 634 266 636 250Z','M312 300C320 282 356 286 366 298C362 314 326 316 312 300Z','M404 214q14 -10 26 2q-6 14 -26 -2Z','M600 226q10 -8 18 2q-6 10 -18 -2Z','M232 262q12 -8 22 2q-8 12 -22 -2Z')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 640" stroke-linejoin="round" stroke-linecap="round"><defs><clipPath id="u"><path d="{cup}"/></clipPath><clipPath id="v"><path d="{rim(.86)}"/></clipPath></defs>
<ellipse cx="450" cy="540" rx="420" ry="86" fill="#fff" stroke="{INK}" stroke-width="13"/><path d="M450 620C680 622 866 590 866 540C866 520 840 504 800 492C820 560 640 600 450 600Z" fill="#9db4cc"/><ellipse cx="450" cy="534" rx="330" ry="58" fill="none" stroke="#2f66b8" stroke-width="10"/>
<path d="{cup}" fill="#eda83e" stroke="{INK}" stroke-width="13"/><g clip-path="url(#u)"><path d="M800 230C790 380 720 500 560 560H760L860 240Z" fill="#a9561a"/><path d="M690 300C690 400 640 490 540 550L700 520L790 300Z" fill="#c97a26"/><path d="M130 300C150 390 200 450 240 480" fill="none" stroke="#ffd98a" stroke-width="16"/></g><path d="{folds}" fill="none" stroke="{INK}" stroke-width="7"/>
<path d="{rim(1)}" fill="#f6bf5a" stroke="{INK}" stroke-width="13"/><path d="{rim(.93)}" fill="none" stroke="#b8661a" stroke-width="6"/><path d="{rim(.86)}" fill="#ffd84a" stroke="{INK}" stroke-width="9"/>
<g clip-path="url(#v)"><path d="M150 250C160 330 300 366 450 366C620 366 750 330 752 250C740 310 600 340 450 340C300 340 170 310 150 250Z" fill="#f2a71c"/><g fill="#8a3a0a">{''.join(f'<path d="{d}"/>' for d in burnt)}</g><g fill="#5a2206"><path d="M290 220C300 200 330 198 350 204C344 222 318 232 290 220ZM500 186C520 178 550 184 566 180C566 196 530 204 500 186ZM462 288C484 268 524 270 548 276C536 294 490 302 462 288Z"/></g><path d="M196 226C214 186 280 160 350 152" fill="none" stroke="#fff6c8" stroke-width="13"/></g>
<g fill="none" stroke-linecap="round"><path d="M330 116C290 84 370 62 330 20M450 104C410 70 494 48 450 4M570 116C530 84 610 62 570 20" stroke="{INK}" stroke-width="22"/><path d="M330 116C290 84 370 62 330 20M450 104C410 70 494 48 450 4M570 116C530 84 610 62 570 20" stroke="#fff" stroke-width="10"/></g></svg>'''

def rays(light, dark):      # behind the tarts
    n = 18; fan = ''.join(f'M500 560L{500+1400*math.cos(2*math.pi*(i-.25)/n):.0f} {560+1400*math.sin(2*math.pi*(i-.25)/n):.0f}L{500+1400*math.cos(2*math.pi*(i+.25)/n):.0f} {560+1400*math.sin(2*math.pi*(i+.25)/n):.0f}Z' for i in range(n))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000" preserveAspectRatio="xMidYMid slice"><path d="M0 0H1000V1000H0Z" fill="{dark}"/><path d="{fan}" fill="{light}"/></svg>'
FIGURES['rays-red'] = lambda: rays('#d8402f', '#a81f24')
FIGURES['rays-pink'] = lambda: rays('#f0659a', '#c92f76')

@figure
def rails():      # paving with tram rails, to stand a tram on
    row = lambda y: f'M-20 {y}Q700 {y-70-(y-120)*.05:.0f} 1420 {y-96:.0f}'
    stones = ''.join(row(y) for y in (150, 182, 220, 266, 322, 390, 470, 566)); cross = ''.join(f'M{x} {y0-(x/1400)*88:.0f}l{-(y1-y0)*.35:.0f} {y1-y0-3}' for n, (y0, y1) in enumerate(zip((150,182,220,266,322,390,470), (182,220,266,322,390,470,566))) for x in range(40 + n * 37 % 90, 1400, 74 + n * 16))
    rail = ''.join(f'<path d="{row(y)}" stroke="{INK}" stroke-width="{w+16}"/><path d="{row(y)}" stroke="#dfe6ee" stroke-width="{w}"/><path d="{row(y+w*.3)}" stroke="#7d8a9a" stroke-width="{w*.35:.0f}"/>' for y, w in ((236, 13), (420, 20)))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 560" fill="none" stroke-linecap="round"><path d="{row(130)}V600H-20Z" fill="#b9b2a2" stroke="{INK}" stroke-width="12"/><path d="{row(330)}V600H-20Z" fill="#a39b8a"/><path d="{stones}{cross}" stroke="#6f685a" stroke-width="5"/>{rail}</svg>'''

@figure
def waiter():      # not shown: the owner chose monuments, tarts, pigeon, grandmother and trams (23 December)
    face = 'M380 580C368 660 374 722 398 762C420 800 446 818 468 818C494 816 522 792 538 752C554 706 558 650 550 580Z'
    torso = 'M300 900C340 868 390 856 420 842H514C560 856 620 872 656 912C700 980 706 1120 700 1340H270C262 1180 262 1010 300 900Z'
    tower = tart(150, 772) + tart(272, 772) + tart(208, 722, 122, -3) + ''.join(tart(208 + 20 * math.sin(i * .95) + i * 1.5, 672 - i * 49, 116 - i, 6 * math.sin(i * 1.4)) for i in range(12))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 1330" stroke-linejoin="round" stroke-linecap="round"><defs><clipPath id="f"><path d="{face}"/></clipPath><clipPath id="t"><path d="{torso}"/></clipPath></defs>
{tower}
<path d="{torso}" fill="#f7f4ea" stroke="{INK}" stroke-width="13"/><g clip-path="url(#t)"><path d="M600 860C640 980 640 1160 620 1340H720V860Z" fill="#b7bfca"/><path d="M352 868L468 1080L580 868L624 890C606 1000 606 1130 618 1340H318C330 1130 328 1000 312 892Z" fill="#23262e" stroke="{INK}" stroke-width="10"/><path d="M580 868L624 890C606 1000 606 1130 618 1340H540C566 1160 560 1000 536 950Z" fill="#0c0e12"/><path d="M340 900C352 980 356 1060 352 1150" fill="none" stroke="#5a6170" stroke-width="9"/><path d="M468 1080V1340" stroke="#5a6170" stroke-width="5"/><path d="M290 1236H650V1340H290Z" fill="#f7f4ea" stroke="{INK}" stroke-width="10"/><path d="M560 1240H650V1340H560Z" fill="#b7bfca"/></g>
<g fill="#f8b90f" stroke="{INK}" stroke-width="6"><circle cx="490" cy="1116" r="10"/><circle cx="490" cy="1164" r="10"/><circle cx="490" cy="1210" r="10"/></g>
<path d="M418 760V846C436 878 458 888 468 890C482 886 502 874 514 846V760Z" fill="#bd6c40" stroke="{INK}" stroke-width="10"/>
<path d="M418 834L390 862L432 930L468 890L506 930L546 862L514 834L468 890Z" fill="#fff" stroke="{INK}" stroke-width="9"/><path d="M468 896L404 866C396 890 396 916 404 940ZM468 896L532 866C540 890 540 916 532 940Z" fill="#c3271f" stroke="{INK}" stroke-width="9"/><rect x="452" y="878" width="32" height="38" rx="9" fill="#7a1012" stroke="{INK}" stroke-width="8"/>
<path d="M384 644C356 628 340 650 348 684C354 716 368 734 388 732ZM548 644C576 628 590 650 582 684C576 716 562 734 544 732Z" fill="#c9764a" stroke="{INK}" stroke-width="9"/>
<path d="{face}" fill="#e9a273" stroke="{INK}" stroke-width="12"/><g clip-path="url(#f)"><path d="M570 570H500C528 640 534 700 510 760C500 790 480 806 452 830H580Z" fill="#c0683c"/><path d="M384 730C400 790 450 812 468 812C500 808 530 780 544 730L560 840H370Z" fill="#8d6a5c" opacity=".45"/><path d="M370 560H560V606C500 588 430 588 370 606Z" fill="#a9582f"/></g>
<path d="M366 650C340 544 396 488 470 486C548 486 592 548 564 650C556 622 550 600 540 586C500 566 430 566 392 588C380 604 372 626 366 650Z" fill="#1b1d26" stroke="{INK}" stroke-width="10"/><path d="M400 560C412 526 440 508 476 506M436 556C450 532 474 520 508 522M486 556C500 540 518 536 536 542" fill="none" stroke="#6d7a96" stroke-width="8"/>
<g fill="none" stroke="{INK}"><path d="M394 632C408 616 432 616 446 628M490 628C504 616 526 616 540 632" stroke-width="13"/><path d="M396 666C410 680 432 680 446 666M490 666C504 680 526 680 540 666" stroke-width="10"/><path d="M400 676L392 686M412 682L408 694M536 676L544 686M524 682L528 694" stroke-width="6"/><path d="M398 700C408 706 422 706 432 702M504 702C514 706 526 706 536 700" stroke-width="5"/></g>
<path d="M476 640C492 690 500 706 496 722C490 738 476 736 468 734C478 710 478 680 476 640Z" fill="#c0683c"/><path d="M456 640C450 680 440 700 438 716C440 734 456 736 464 730C472 738 492 736 496 718" fill="none" stroke="{INK}" stroke-width="8"/>
<path d="M466 748C446 742 424 750 412 764C432 764 452 762 466 758C482 762 502 764 522 764C510 750 488 742 466 748Z" fill="#1b1d26" stroke="{INK}" stroke-width="6"/><path d="M438 780C454 790 482 790 500 776" fill="none" stroke="{INK}" stroke-width="8"/>
<path d="M330 884C284 896 226 950 172 1010L246 850L176 826C132 880 74 990 74 1044C80 1100 140 1112 190 1084C250 1050 300 1010 334 976Z" fill="#f7f4ea" stroke="{INK}" stroke-width="12"/><path d="M90 1064C110 1090 150 1090 186 1066C240 1034 290 996 326 960L334 976C300 1010 250 1050 190 1084C146 1108 104 1100 90 1064Z" fill="#b7bfca"/><path d="M172 1010C164 1020 150 1030 136 1030" fill="none" stroke="{INK}" stroke-width="8"/>
<path d="M170 822L252 850L240 884L156 852Z" fill="#fff" stroke="{INK}" stroke-width="9"/><path d="M178 824C160 806 150 796 146 782H280C276 812 262 830 244 848Z" fill="#e9a273" stroke="{INK}" stroke-width="10"/><path d="M178 784V800M208 784V804M240 784V802" stroke="{INK}" stroke-width="6"/>
<path d="M22 764H398C396 784 370 794 330 794H90C50 794 24 784 22 764Z" fill="#dfe6ee" stroke="{INK}" stroke-width="10"/><path d="M250 770H392C386 782 366 788 330 788H230Z" fill="#8b98a8"/>
</svg>'''

@figure
def grandmother():
    face = 'M322 300C312 380 326 448 362 490C398 528 436 540 470 540C508 540 548 524 580 486C614 444 626 376 616 300C606 220 548 176 470 176C392 176 332 220 322 300Z'
    coat = 'M120 770C116 660 176 582 292 552L400 520H544L650 552C766 584 824 660 822 770Z'
    pegs = ''.join(f'<path d="M{x-6} {y-16}h12v34h-12Z" fill="#e8c07a" stroke="{INK}" stroke-width="5"/>' for x, y in ((44,52),(170,64),(700,60),(752,56),(800,52),(866,46)))
    leaf = ''.join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y, r in ((744,640,34),(790,622,38),(836,642,34),(766,600,32),(812,592,34)))
    tiles = ''.join(f'<g transform="translate({x} {y})"><path d="M0 0H92V92H0Z" fill="#f4f8ff" stroke="{INK}" stroke-width="5"/><path d="M46 10L82 46L46 82L10 46Z" fill="#2f66b8"/><circle cx="46" cy="46" r="13" fill="#f8d24a"/><path d="M0 22L22 0H0ZM70 0L92 22V0ZM0 70L22 92H0ZM92 70L70 92H92Z" fill="#7fb0e6"/></g>' for y in (838, 930) for x in range(-144, 1040, 92))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="-80 -10 1060 1000" overflow="visible" stroke-linejoin="round" stroke-linecap="round"><defs><clipPath id="f"><path d="{face}"/></clipPath><clipPath id="c"><path d="{coat}"/></clipPath></defs>
<path d="M-100 14C220 88 680 88 1000 14" fill="none" stroke="{INK}" stroke-width="7"/>
<path d="M22 50L190 66L196 236L118 228L20 218Z" fill="#e8f0f8" stroke="{INK}" stroke-width="9"/><path d="M130 62L190 66L196 236L134 230Z" fill="#a9bccd"/><path d="M30 104L192 118M28 150L194 164" stroke="#c3271f" stroke-width="13"/>
<path d="M684 62H768L764 130L796 176C806 196 788 214 768 208L706 172L690 128Z" fill="#f8b90f" stroke="{INK}" stroke-width="9"/><path d="M690 106H766" stroke="{INK}" stroke-width="6"/><path d="M784 54H880L876 118L912 164C920 184 902 202 882 194L806 158L790 118Z" fill="#c3271f" stroke="{INK}" stroke-width="9"/>{pegs}
<path d="M350 210C330 120 390 60 470 60C552 60 610 120 590 210Z" fill="#c9ced4" stroke="{INK}" stroke-width="12"/><path d="M520 74C580 96 604 150 590 210H540C556 160 550 110 520 74Z" fill="#858d97"/><path d="M400 120C420 90 456 80 490 86M396 156C420 120 470 106 520 120" fill="none" stroke="{INK}" stroke-width="6"/>
<path d="{coat}" fill="#2b2733" stroke="{INK}" stroke-width="13"/><g clip-path="url(#c)"><path d="M610 540L860 600V800H660C680 700 660 610 610 540Z" fill="#141219"/><path d="M160 690C180 640 220 610 280 594C236 630 208 670 200 730Z" fill="#574f66"/></g>
<path d="M388 516L470 660L556 516L590 540L520 780H416L352 540Z" fill="#7fb8e0" stroke="{INK}" stroke-width="10"/><path d="M556 516L590 540L520 780H470V660Z" fill="#3f7bab"/><g fill="#fff"><circle cx="420" cy="620" r="6"/><circle cx="440" cy="680" r="6"/><circle cx="410" cy="576" r="6"/><circle cx="448" cy="730" r="6"/><circle cx="500" cy="690" r="6"/><circle cx="530" cy="620" r="6"/><circle cx="556" cy="566" r="6"/></g>
<path d="M326 330C296 316 280 340 290 376C298 408 314 424 336 420ZM614 330C644 316 660 340 650 376C642 408 626 424 604 420Z" fill="#d98f62" stroke="{INK}" stroke-width="10"/><g fill="#f8b90f" stroke="{INK}" stroke-width="6"><circle cx="306" cy="432" r="11"/><circle cx="634" cy="432" r="11"/></g>
<path d="{face}" fill="#f2b68c" stroke="{INK}" stroke-width="12"/><g clip-path="url(#f)"><path d="M640 200H556C590 280 590 380 562 440C540 490 500 520 450 550H640Z" fill="#cf7d50"/><path d="M340 430C350 410 390 410 402 432C392 456 356 456 340 430ZM548 432C560 412 594 412 604 430C592 456 560 456 548 432Z" fill="#e0765a" opacity=".8"/></g>
<path d="M318 316C300 210 380 140 470 140C562 140 640 210 622 316C600 262 556 226 474 214C392 222 344 262 318 316Z" fill="#c9ced4" stroke="{INK}" stroke-width="11"/><path d="M540 160C600 190 634 250 622 316C606 270 576 244 540 228C552 206 550 180 540 160Z" fill="#858d97"/><path d="M474 146C452 166 420 184 372 236M474 146C440 160 388 180 346 250M474 146C500 170 540 190 580 236" fill="none" stroke="{INK}" stroke-width="6"/>
<g fill="none" stroke="{INK}" stroke-width="5"><path d="M420 246C450 238 490 238 520 246M430 264C454 258 486 258 510 264"/><path d="M400 462C388 474 384 488 386 500M542 462C554 474 558 488 556 500M340 390L324 384M342 404L328 404M600 390L616 384M598 404L612 404"/><path d="M448 512C460 518 484 518 494 512"/></g>
<path d="M354 296C376 286 412 296 436 314L432 328C408 314 380 306 358 312ZM588 296C566 286 530 296 504 314L508 328C532 314 560 306 584 312Z" fill="#9aa1aa" stroke="{INK}" stroke-width="7"/>
<g stroke="{INK}"><circle cx="394" cy="362" r="50" fill="#eef6ff" stroke-width="11"/><circle cx="546" cy="362" r="50" fill="#dbe7f2" stroke-width="11"/><path d="M444 356C458 346 482 346 496 356M344 352L324 344M596 352L616 344" fill="none" stroke-width="10"/></g>
<circle cx="376" cy="370" r="14" fill="#3b2a1a" stroke="{INK}" stroke-width="5"/><circle cx="528" cy="370" r="14" fill="#3b2a1a" stroke="{INK}" stroke-width="5"/><path d="M346 362C348 336 368 318 394 318C420 318 440 336 442 362C410 352 378 352 346 362ZM498 362C500 336 520 318 546 318C572 318 592 336 594 362C562 352 530 352 498 362Z" fill="#e9a57a" stroke="{INK}" stroke-width="8"/><path d="M352 388C376 398 410 398 436 388M504 388C530 398 564 398 588 388" fill="none" stroke="{INK}" stroke-width="5"/>
<path d="M486 366C500 410 508 420 504 440C496 456 480 454 470 452C484 430 486 400 486 366Z" fill="#cf7d50"/><path d="M456 370C454 402 438 416 436 434C438 452 456 454 466 448C476 456 500 454 504 436C504 424 498 416 492 408" fill="none" stroke="{INK}" stroke-width="8"/>
<path d="M412 492C434 474 454 472 470 476C488 472 510 476 530 494" fill="none" stroke="{INK}" stroke-width="10"/>
{tiles}<path d="M-100 752H1000V838H-100Z" fill="#f1e8d2" stroke="{INK}" stroke-width="13"/><path d="M-100 752H1000V784H-100Z" fill="#fffaf0" stroke="{INK}" stroke-width="10"/><path d="M-100 816H1000V834H-100Z" fill="#b5a888"/>
<path d="M176 744C166 690 220 652 300 650C400 646 520 668 610 700L604 760H200Z" fill="#2b2733" stroke="{INK}" stroke-width="12"/><path d="M196 744C270 722 480 734 604 748V758H200Z" fill="#141219"/><path d="M690 744C704 700 660 672 590 664C520 660 440 676 372 702L360 758H680Z" fill="#2b2733" stroke="{INK}" stroke-width="12"/><path d="M560 744C620 736 660 720 690 716L682 756H500Z" fill="#141219"/>
<path d="M378 700C346 694 306 704 292 722C286 740 300 754 322 754L366 758C380 744 384 718 378 700Z" fill="#f2b68c" stroke="{INK}" stroke-width="10"/><path d="M296 728C312 722 330 720 346 722M300 742C316 736 332 736 346 738" fill="none" stroke="{INK}" stroke-width="6"/>
<path d="M724 672H856L842 756H738Z" fill="#c8562a" stroke="{INK}" stroke-width="10"/><path d="M806 676H852L840 752H800Z" fill="#8a3214"/><g fill="#3f9a3c" stroke="{INK}" stroke-width="9">{leaf}</g><g fill="#3f9a3c">{leaf}</g><path d="M738 634q12-14 26-6M784 612q14-14 28-4M762 598q10-10 22-4M812 640q12-10 24-2M780 648q12-8 22 0" fill="none" stroke="#a5dd72" stroke-width="7"/>
<g transform="translate(30 -58)"><g fill="none"><path d="M150 690C178 702 186 760 186 850" stroke="{INK}" stroke-width="13"/><path d="M150 690C178 702 186 760 186 850" stroke="#e0b878" stroke-width="6"/><path d="M116 918C116 836 256 836 256 918" stroke="{INK}" stroke-width="17"/><path d="M116 918C116 836 256 836 256 918" stroke="#c58a42" stroke-width="8"/></g>{tart(152, 926, 76, -8)}{tart(218, 926, 76, 8)}<path d="M96 912H276L254 1000H118Z" fill="#c58a42" stroke="{INK}" stroke-width="10"/><path d="M216 916H270L250 996H204Z" fill="#8a5a24"/><path d="M104 940H268M112 968H260M140 916L148 996M186 916V996M232 916L224 996" stroke="{INK}" stroke-width="5"/></g>
</svg>'''

# ---------- trams and monuments, by hand from our own models: bold ink, three or four flat tones, light from the left
L['2'] = (60, [(12,0),(48,0),(60,12),(60,46),(23,80),(60,80),(60,100),(0,100),(0,72),(39,38),(39,20),(21,20),(21,32),(0,32),(0,12)])
L['8'] = (60, [(12,0),(48,0),(60,12),(60,40),(52,49),(60,58),(60,88),(48,100),(12,100),(0,88),(0,58),(8,49),(0,40),(0,12)], [(21,18),(39,18),(39,41),(21,41)], [(21,58),(39,58),(39,82),(21,82)])
P = lambda *q: 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in q) + 'Z'
ink = lambda d, fill, w=9: f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="{w}"/>'
flat = lambda d, fill: f'<path d="{d}" fill="{fill}"/>'
line = lambda d, w=6, c=INK: f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}"/>'
svg = lambda box, *body: f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}" fill-rule="evenodd" stroke-linejoin="round" stroke-linecap="round">{"".join(body)}</svg>'

@figure
def tram():      # number 28, traced over our own model (parts/vehicles/shots/62)
    Y, YD, W, WD, WOOD, GL, GD, ROOF, RD, RED = '#f8b90f', '#d98a0c', '#fff6e2', '#cfc6b4', '#a5522a', '#5fa6bd', '#1d3347', '#6b727f', '#434955', '#7a2023'
    wood = lambda d: ink(d, WOOD, 6)
    side = lambda x, up: (up + (x - 582) * {265: .155, 467: -.108, 602: -.196}[up])      # the long side runs away to the right: roof edge, waist and foot
    mix = lambda x, t: side(x, 265) + (side(x, 467) - side(x, 265)) * t
    out = [line('M716 196L838 22', 17), line('M716 196L838 22', 8, '#c9ced4'), f'<circle cx="840" cy="18" r="9" fill="{RED}" stroke="{INK}" stroke-width="5"/>', line('M836 26L862 240', 4)]
    # underneath
    out += [ink('M500 620L900 548V572L640 640L520 650Z', '#2b2733', 8)] + [f'<circle cx="{x}" cy="{y}" r="{r}" fill="#434955" stroke="{INK}" stroke-width="8"/><circle cx="{x}" cy="{y}" r="{r*.4:.0f}" fill="#9aa1aa" stroke="{INK}" stroke-width="4"/>' for x, y, r in ((645, 628, 29), (768, 600, 24), (540, 632, 22))]
    out += [ink('M490 236L600 240L925 296V330L582 300V600H498Z', W, 8), flat('M494 596H580V628L494 640Z', RED)]
    # roof
    out += [ink('M236 262C250 214 330 196 420 194C480 194 540 204 600 218L880 270C916 278 930 288 930 302L582 258L498 250Z', ROOF), flat('M480 204C540 204 600 218 640 226L880 272C912 280 926 288 926 298L582 254L498 246C520 232 510 214 480 204Z', RD), line('M262 240C300 222 340 214 392 214M420 212C440 211 456 212 470 214', 7, '#a9b0bb')]
    out += [ink(f'M{x-32*k:.0f} {y}C{x-28*k:.0f} {y-34*k:.0f} {x+28*k:.0f} {y-30*k:.0f} {x+34*k:.0f} {y+10*k:.0f}Z', RD, 7) for x, y, k in ((618, 220, 1), (706, 236, .86), (778, 250, .8), (838, 260, .74))]
    out += [ink('M500 192L546 152L618 158V196L560 204Z', ROOF, 7), line('M506 136L700 150C730 150 744 160 748 184M620 158L716 186', 12), line('M506 136L700 150C730 150 744 160 748 184M620 158L716 186', 5, RED), ink('M846 240L904 236V276L870 268Z', ROOF, 7)]
    # line sign
    n28, w28 = word('28', 0, 0, 30); gr, wg = word('GRACA', 0, 0, 19, gap=12)
    out += [ink('M274 152L478 134L526 192L470 206L274 214Z', ROOF), flat('M480 142L516 190L476 200Z', RD), ink('M288 166L392 157V186L288 194ZM402 156L462 151V180L402 185Z', '#101315', 5),
      f'<g transform="translate(293 170) skewY(-5)"><path d="{gr}" fill="#fff6e2"/><path d="M{wg*.7:.0f} 20q5 1 2 5" fill="none" stroke="#fff6e2" stroke-width="2.5"/></g><g transform="translate(413 157) skewY(-5) scale(.8)"><path d="{n28}" fill="#ffd84a"/></g>']
    # long side
    x0, x1 = 582, 925
    out += [ink(P((x0, side(x0, 265)), (x1, side(x1, 265)), (x1, side(x1, 602)), (x0, 602)), W), flat(P((x0, 467), (x1, side(x1, 467)), (x1, side(x1, 602)), (x0, 602)), YD), flat(P((x0, 536), (x1, 483), (x1, side(x1, 602)), (x0, 602)), '#b86d08'), flat(P((x0, 266), (x1, side(x1, 265)), (x1, side(x1, 265) + 16), (x0, 290)), WD)]
    xs = [622, 684, 738, 786, 830, 868, 902]
    for a, b in zip(xs, xs[1:]):
        b -= 7; m = (a + b) / 2; pane = lambda i, t, u: f'M{a+i} {mix(a, t)+6:.0f}Q{m} {mix(m, t)-8:.0f} {b-i} {mix(b, t)+6:.0f}V{mix(b, u):.0f}L{a+i} {mix(a, u):.0f}Z'
        out += [wood(pane(0, .2, .93)), flat(pane(7, .27, .87), GD), flat(P((a + 8, mix(a, .74)), (b - 10, mix(b, .34)), (b - 10, mix(b, .52)), (a + 8, mix(a, .9))), GL), line(f'M{a+4} {mix(a, .5):.0f}L{b-4} {mix(b, .5):.0f}', 7, WOOD)]
    out += [line(P((x0, side(x0, 265)), (x1, side(x1, 265)), (x1, side(x1, 602)), (x0, 602))), line(f'M{x0} 467L{x1} {side(x1, 467):.0f}', 9), line(f'M{x0} 536L{x1} 483M738 451V572M828 441V554', 4), line('M902 305V536', 5)]
    # front
    out += [ink('M244 262C300 246 420 240 498 250V636C420 648 300 636 240 616Z', W), flat('M244 446C300 442 420 444 498 452V634C420 646 300 634 240 614Z', Y), flat('M404 448C440 448 470 449 498 452V634C470 640 430 640 392 638C420 580 416 500 404 448Z', YD), flat('M440 246L498 252V452L470 450C480 380 470 300 440 246Z', WD),
      line('M244 446C300 442 420 444 498 452', 10), line('M242 574C310 588 420 590 496 580', 5)]
    out += [wood('M250 290Q262 282 272 286V438L250 438Z'), wood('M282 286Q320 274 360 280V441H282Z'), wood('M374 280Q424 272 476 284V444L374 442Z'), flat('M256 298L267 294V430H256Z', GD), flat('M291 294Q320 286 350 290V432H291Z', GD), flat('M385 292Q424 284 465 294V434L385 432Z', GD),
      flat('M291 400L350 306V360L304 432H291ZM385 404L452 291L465 294V320L398 433H385Z', GL), flat('M330 432L350 402V432ZM430 433L465 376V400L446 434Z', GL)]
    out += [f'<circle cx="311" cy="548" r="24" fill="{RED}" stroke="{INK}" stroke-width="9"/><circle cx="309" cy="547" r="13" fill="#fff6c8" stroke="{INK}" stroke-width="4"/>', *(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="12" fill="#fff6c8" stroke="{INK}" stroke-width="6"/>' for x, y, r in ((252, 588, 8), (396, 600, 12)))]
    # door
    out += [ink('M498 290L582 296V592L498 602Z', Y, 8), flat('M501 293L579 299V456L501 450Z', W), wood('M506 316Q520 306 540 314V432H506Z'), wood('M554 316Q564 308 574 316V432H554Z'), flat('M513 324L533 322V424H513ZM559 324L569 323V424H559Z', GD), flat('M513 400L533 350V380L516 424H513Z', GL), ink('M506 460H537V560L506 564ZM554 460H573V554L554 556Z', GD, 6), line('M547 292V596', 9), line('M500 452L580 458', 6)]
    # skirt, bumper, cowcatcher, mirror
    out += [ink('M234 608C300 630 420 640 498 628L582 610V624L494 644C400 654 290 646 232 628Z', RED, 8), ink('M284 618H320V640H284Z', '#2b2733', 5), ink('M250 648L382 650L398 708L230 686Z', RED, 7), flat('M250 660L383 665L385 672L248 667ZM242 674L389 684L391 692L240 681Z', INK), line('M290 650L280 692M340 650L344 700', 6), ink('M846 566L908 552L912 574L858 572Z', RED, 6),
      line('M242 316C210 296 186 304 188 340V368C190 384 212 382 240 380', 11), line('M242 316C210 296 186 304 188 340V368C190 384 212 382 240 380', 4, '#c9ced4'), ink('M194 318H216V368H194Z', '#2b2733', 6)]
    return svg('170 0 780 720', *out)

@figure
def lift():      # Elevador de Santa Justa from below, with its walkway to the left
    A, B, C, D, HOLE = '#ffd27a', '#f0962e', '#b5501f', '#6b2a24', '#1d2440'; H, X = 1130, 470
    R = lambda x, y: (X + (x - X), H + (y - H) * (1 - .0006 * (x - X)))      # the right side runs away
    Q = lambda x, y: (x, H + (y - H) * (1 - .00028 * (250 - x)))      # so does the walkway, to the left
    box = lambda x0, x1, y0, y1: P((x0, y0), (x1, y0), (x1, y1), (x0, y1)); sideb = lambda a, b, y0, y1: P(R(a, y0), R(b, y0), R(b, y1), R(a, y1)); left = lambda a, b, y0, y1: P(Q(a, y0), Q(b, y0), Q(b, y1), Q(a, y1))
    arch = lambda x, w, y0, y1, f=lambda x, y: (x, y): 'M' + 'L'.join(f'{a:.1f} {b:.1f}' for a, b in [f(*p) for p in [(x, y1), (x, y0 + w * .9), (x + w * .14, y0 + w * .42), (x + w / 2, y0), (x + w * .86, y0 + w * .42), (x + w, y0 + w * .9), (x + w, y1)]]) + 'Z'
    out = []
    # pillar and walkway
    out += [ink(P((66, 350), (128, 350), (136, 1210), (58, 1210)), A), flat(P((108, 354), (124, 354), (132, 1210), (112, 1210)), B)] + [ink(f'M84 {y+18}a13 13 0 0 1 26 0v40a13 13 0 0 1 -26 0Z', HOLE, 6) for y in range(400, 1100, 98)]
    out += [ink(left(-60, 200, 338, 372), C), ink(left(-60, 200, 292, 340), B), ink(left(-60, 200, 246, 294), HOLE), ink(left(-60, 200, 226, 248), A)] + [line('M%.0f %.0fL%.0f %.0f' % (*Q(x, 246), *Q(x, 340)), 6) for x in range(-40, 190, 38)] + [line(''.join('M%.0f %.0fL%.0f %.0fM%.0f %.0fL%.0f %.0f' % (*Q(x, 300), *Q(x + 38, 334), *Q(x + 38, 300), *Q(x, 334)) for x in range(-40, 190, 38)), 4)]
    # tower: front and side, six floors
    out += [ink(sideb(X, 556, 330, 1160), C), ink(box(250, X, 330, 1160), B), flat(box(254, 284, 330, 1156), A), flat(box(446, 466, 330, 1156), '#d9742a')]
    for i in range(6):
        y = 352 + i * 132
        out += [ink(box(286, 434, y + 14, y + 104), HOLE, 7)] + [ink(arch(288 + k * 37, 34, y + 18, y + 108), HOLE, 5) for k in range(4)] + [flat(arch(293 + k * 37, 10, y + 40, y + 100), '#4a5a8a') for k in range(4)]
        out += [flat(P((286, y + 10), (434, y + 10), (434, y + 26), *[(434 - 37 * k - d, y + (52 if d in (0, 37) else 22)) for k in range(4) for d in (0, 18.5, 37)], (286, y + 26)), B), line('M' + 'L'.join(f'{286 + 18.5 * k:.1f} {y + (22 if k % 2 else 52)}' for k in range(9)), 5)]
        out += [ink(arch(a, 26, y + 26, y + 100, R), HOLE, 5) for a in (484, 520)]
        out += [ink(sideb(X, 562, y + 104, y + 128), D, 7), ink(box(240, X + 6, y + 104, y + 128), A, 7), line('M' + 'M'.join(f'{x} {y+110}v12' for x in range(262, 462, 20)), 4, C)]
    # brackets and platform
    out += [ink('M250 470C246 410 214 372 168 356V336H250Z', C, 8), line('M250 430C238 396 214 376 186 366M250 400C240 380 224 366 206 358', 5), ink('M556 480C566 430 594 404 634 392L636 360H540Z', D, 8)]
    out += [ink(sideb(530, 640, 318, 342), D), ink(sideb(530, 640, 270, 320), C), ink(sideb(530, 640, 216, 272), HOLE), ink(sideb(530, 646, 194, 218), C)]
    out += [ink(box(160, 532, 318, 342), C), ink(box(166, 530, 268, 320), B), ink(box(166, 530, 214, 270), HOLE), flat('M170 266L214 218H244L196 266ZM330 266L374 218H388L344 266Z', '#4a5a8a'), ink(box(152, 536, 192, 218), A)]
    out += [line('M' + 'M'.join(f'{x} 214V320' for x in (228, 288, 348, 408, 468)), 7), line(''.join(f'M{x} 278L{x+30} 312M{x+30} 278L{x} 312' for x in range(168, 528, 30)), 4), line(''.join('M%.0f %.0fL%.0f %.0f' % (*R(x, 214), *R(x, 320)) for x in (566, 602)), 6)]
    # house and lookout on top
    out += [ink(sideb(X, 540, 104, 192), C), ink(box(236, X, 104, 192), B), flat(box(240, 262, 108, 188), A)] + [ink(arch(272 + k * 48, 36, 114, 190), HOLE, 6) for k in range(4)] + [flat(arch(278 + k * 48, 11, 130, 184), '#4a5a8a') for k in range(4)] + [ink(arch(492, 28, 122, 190, R), HOLE, 5)]
    out += [ink(sideb(484, 566, 82, 106), D, 8), ink(box(206, 488, 80, 106), A, 8)]
    out += [line('M212 80V26M488 80V26M212 28H488M212 52H488' + ''.join(f'M{x} 28V80' for x in range(235, 488, 23)), 6), line('M%.0f %.0fL%.0f %.0fM%.0f %.0fL%.0f %.0f' % (*R(488, 28), *R(562, 28), *R(562, 28), *R(562, 82)) + ''.join('M%.0f %.0fL%.0f %.0f' % (*R(x, 28), *R(x, 82)) for x in (512, 537)), 6)]
    # foot
    out += [ink('M556 1130L640 1180V1260H470V1130Z', D), ink('M214 1120H484V1260H214Z', B), flat('M218 1124H250V1256H218Z', A), ink('M226 1100H492V1126H226Z', A), ink('M270 1260V1176Q350 1118 430 1176V1260Z', HOLE)]
    return svg('-20 0 680 1240', *out)

def sky(a, b, c, d, water=None):      # one colour in four tones: bands of cloud, and the river if asked (y of the shore)
    puff = lambda x, y, k: f'M{x} {y}c{30*k:.0f} {-34*k:.0f} {84*k:.0f} {-30*k:.0f} {104*k:.0f} {-6*k:.0f}c{26*k:.0f} {-22*k:.0f} {74*k:.0f} {-14*k:.0f} {80*k:.0f} {8*k:.0f}c{40*k:.0f} {-8*k:.0f} {66*k:.0f} {4*k:.0f} {76*k:.0f} {18*k:.0f}H{x-60*k:.0f}c{8*k:.0f} {-16*k:.0f} {34*k:.0f} {-24*k:.0f} {60*k:.0f} {-20*k:.0f}Z'
    out = [flat('M0 0H1000V1000H0Z', b), flat('M0 0H1000V190C760 250 560 120 330 190C200 230 90 230 0 200Z', a), flat('M0 640C200 560 420 640 620 590C780 550 900 570 1000 540V1000H0Z', c), flat(puff(120, 330, 1.3) + puff(620, 440, 1.6) + puff(560, 210, .8) + puff(60, 560, 1), d)]
    if water: out += [flat(f'M0 {water}H1000V1000H0Z', a), line(f'M0 {water}H1000', 8), line(''.join(f'M{x} {y}q{w/4:.0f} -9 {w/2:.0f} 0t{w/2:.0f} 0' for x, y, w in ((60, water + 50, 120), (300, water + 90, 180), (620, water + 44, 150), (820, water + 100, 130), (120, water + 140, 160), (520, water + 150, 200))), 7, c)]
    return svg('0 0 1000 1000', *out).replace('<svg ', '<svg preserveAspectRatio="xMidYMid slice" ', 1)
SKIES = {'green': ('#0f5a40', '#18784f', '#1f9464', '#3bb07a'), 'blue': ('#1448a8', '#1f63cf', '#3b8ae6', '#8cc4ff'), 'pink': ('#c92f76', '#ec5a93', '#f77fad', '#ffb7cf'), 'teal': ('#0f7f86', '#1f9f9c', '#35bcb4', '#93e2d2'), 'orange': ('#c2500f', '#ec7420', '#ff9a45', '#ffc98c'), 'violet': ('#4a2a9a', '#6a43c4', '#8a63e0', '#c3a8ff'), 'red': ('#a81f24', '#d8402f', '#ee6148', '#ffa286')}
for name, tones in SKIES.items(): FIGURES['sky-' + name] = lambda t=tones: sky(*t)
FIGURES['river-orange'] = lambda: sky(*SKIES['orange'], water=760)

def houses(a, b, c, d):      # Baixa house fronts in one colour, seen square on
    out = [flat('M0 0H1000V1000H0Z', b)]
    for i, (x, w, tone) in enumerate(((0, 340, b), (340, 320, c), (660, 340, b))):
        out += [flat(f'M{x} 0h{w}v1000h{-w}Z', tone)]
        for y in range(-40, 1000, 250): out += [flat(f'M{x} {y+222}h{w}v14h{-w}Z', a)] + [flat(f'M{x+28+k*(w-40)/3:.0f} {y+46}h62v132h-62Z', d) + flat(f'M{x+37+k*(w-40)/3:.0f} {y+56}h44v116h-44Z', a) + flat(f'M{x+18+k*(w-40)/3:.0f} {y+178}h82v10h-82Z', a) for k in range(3)]
        out += [line(f'M{x} 0V1000', 10, a)]
    return svg('0 0 1000 1000', *out).replace('<svg ', '<svg preserveAspectRatio="xMidYMid slice" ', 1)
FIGURES['houses-pink'] = lambda: houses('#b32468', '#ec5a93', '#f77fad', '#ffb7cf')
FIGURES['river-blue'] = lambda: sky(*SKIES['blue'], water=520)

def roofs(a, b, c, d):      # Alfama's roofs climbing a hill, behind the grandmother
    out = [sky(a, b, c, d).split('stroke-linecap="round">')[1][:-6], flat('M0 560C200 420 380 400 560 440C740 470 860 400 1000 420V1000H0Z', a)]
    for i, (x, y, w, h) in enumerate(((-30, 520, 170, 300), (120, 470, 150, 300), (250, 520, 190, 300), (420, 480, 150, 300), (560, 530, 180, 300), (720, 470, 160, 300), (860, 510, 180, 300), (-60, 680, 200, 400), (130, 640, 180, 400), (300, 700, 210, 400), (500, 650, 180, 400), (670, 700, 190, 400), (850, 660, 190, 400))):
        out += [flat(f'M{x} {y}h{w}v{h}h{-w}Z', c if i % 2 else d), flat(f'M{x-12} {y}L{x+w*.24:.0f} {y-52}H{x+w*.76:.0f}L{x+w+12} {y}Z', a if i % 3 else b)] + [flat(f'M{x+w*q:.0f} {y+36}h24v40h-24Z', a) for q in (.2, .62)]
    return svg('0 0 1000 1000', *out).replace('<svg ', '<svg preserveAspectRatio="xMidYMid slice" ', 1)
FIGURES['roofs-violet'] = lambda: roofs(*SKIES['violet'])

STONE, SAND, SHADE, DEEP = '#fff0d2', '#ecc994', '#b9824f', '#6e4430'

@figure
def fountain():      # Rossio's fountain from the front
    G, GD, GL, SEA, WHITE = '#1f7a63', '#0f4a41', '#59b795', '#4fb3d9', '#f2fbff'; m = lambda d: f'<g transform="matrix(-1 0 0 1 1000 0)">{d}</g>'
    jet = lambda d, w: line(d, w + 12) + line(d, w, WHITE)
    out = [ink('M40 640C40 590 260 566 500 566C740 566 960 590 960 640V700C960 752 740 780 500 780C260 780 40 752 40 700Z', SAND), flat('M700 572C860 586 960 606 960 640V700C960 744 800 774 600 778C700 740 740 640 700 572Z', SHADE), ink('M84 640C84 610 280 594 500 594C720 594 916 610 916 640C916 672 720 690 500 690C280 690 84 672 84 640Z', SEA), flat('M160 650C240 676 380 684 500 684C620 684 760 676 850 650C760 664 620 668 500 668C380 668 250 664 160 650Z', '#2f86b8'), line('M40 640C40 690 260 712 500 712C740 712 960 690 960 640M200 700V764M340 712V776M500 714V780M660 712V776M800 700V764', 6)]
    out += [ink('M430 650L446 520H554L570 650Z', G), flat('M520 524H550L566 646H530Z', GD), ink('M400 640H600V664H400Z', G)]
    out += [ink('M470 380C452 420 452 470 470 500L462 524H538L530 500C548 470 548 420 530 380Z', G), flat('M508 384H528C546 422 546 470 526 500L532 520H510Z', GD)]
    out += [ink('M250 402H750C742 450 640 470 580 476H420C360 470 258 450 250 402Z', G), flat('M560 408H742C730 448 640 464 576 470H520Z', GD), line('M330 410Q360 440 400 462M420 410Q436 440 460 470M580 410Q564 440 540 470M670 410Q640 440 600 462', 5), ink('M236 380H764V406H236Z', GL, 8), flat('M560 384H760V402H560Z', G)]
    out += [ink('M484 230C470 270 470 330 484 384H516C530 330 530 270 516 230Z', G), flat('M504 234H514C526 272 526 330 512 380H502Z', GD), ink('M372 226H628C622 262 560 276 500 276C440 276 378 262 372 226Z', G), flat('M540 230H622C612 256 566 268 520 270Z', GD), ink('M360 206H640V228H360Z', GL, 8), ink('M488 206L482 150H518L512 206ZM470 150C470 126 530 126 530 150Z', G, 7), ink('M500 62C520 90 520 112 500 132C480 112 480 90 500 62Z', GL, 7)]
    fall = ''.join(f'M{x} {y}V{y+h}' for x, y, h in ((262, 408, 150), (302, 430, 170), (346, 452, 150), (654, 452, 150), (698, 430, 170), (738, 408, 150), (386, 232, 130), (426, 262, 100), (574, 262, 100), (614, 232, 130)))
    out += [jet(fall, 8)]
    girl = ink('M150 640C140 600 160 566 186 560C180 540 184 520 200 516C218 514 226 530 222 548C246 556 252 580 246 604L262 640Z', G, 8) + flat('M210 556C240 562 246 584 240 606L254 636H214C226 610 224 580 210 556Z', GD) + ink('M222 566C250 556 262 536 262 520L284 512L280 534C270 562 250 582 230 588Z', GL, 6)
    out += [jet('M276 512C330 380 390 400 420 560M724 512C670 380 610 400 580 560', 11), girl, m(girl)]
    return svg('20 40 960 760', *out)

@figure
def cristo():      # Cristo Rei seen from the front, near: open arms, long robe (parts/cristo_rei/shots/17)
    m = lambda d: f'<g transform="matrix(-1 0 0 1 1000 0)">{d}</g>'
    arm = 'M440 196C400 188 360 196 320 204L176 214L150 236L166 352C176 368 216 372 232 356L236 300C300 330 360 338 420 350Z'
    hand = ink('M160 226L92 222C60 212 30 210 16 222C8 232 20 242 40 246C26 250 20 262 34 268L92 278L160 274Z', SAND, 9)
    out = [hand, m(hand), ink(arm, STONE), m(ink(arm, SAND)), line('M196 226C200 270 206 310 212 352M300 220C290 250 270 276 244 296M360 208C350 260 320 300 286 318', 6), m(line('M196 226C200 270 206 310 212 352M300 220C290 250 270 276 244 296M360 208C350 260 320 300 286 318', 6))]
    out += [ink('M390 210C430 180 570 180 610 210C628 260 624 320 606 362L620 900H380L394 362C376 320 372 260 390 210Z', STONE), flat('M560 190C590 196 604 204 608 214C624 262 620 320 602 362L614 896H520C540 700 548 400 560 190Z', SAND), line('M430 420L420 900M470 430L466 900M510 430V900M550 420L560 900M590 400L596 900M394 362C440 400 560 400 606 362', 7), line('M398 366C450 420 560 410 602 368', 9)]
    out += [line(''.join(f'M{500+34*math.cos(a):.0f} {282+34*math.sin(a):.0f}L{500+(66 if i%2 else 56)*math.cos(a):.0f} {282+(66 if i%2 else 56)*math.sin(a):.0f}' for i in range(20) for a in [i*math.pi/10]), 6, SHADE), ink('M500 312C470 290 466 262 484 260C494 260 500 270 500 274C500 270 506 260 516 260C534 262 530 290 500 312Z', '#e8482c', 7)]
    out += [ink('M438 190C420 140 432 60 500 54C568 60 580 140 562 190C552 204 536 196 534 180H466C464 196 448 204 438 190Z', SHADE), ink('M462 110C462 84 480 72 500 72C520 72 538 84 538 110C540 150 528 186 500 194C472 186 460 150 462 110Z', STONE, 7), flat('M506 76C524 78 534 90 534 110C536 146 524 178 506 188C514 150 514 110 506 76Z', SAND), flat('M468 146C480 160 490 152 500 152C510 152 520 160 532 146C530 172 520 188 500 194C480 188 470 172 468 146Z', SHADE), line('M474 118q8 6 16 0M510 118q8 6 16 0M500 122V142M490 164q10 6 20 0', 5)]
    return svg('0 40 1000 860', *out)

@figure
def torre():      # Torre de Belem from the shore, traced over our own model (parts/torre_belem/shots/04)
    WIN = '#3a2a3a'
    def turret(x, y, w, h, body=STONE, foot=1):
        r = w / 2; o = [ink(f'M{x-r} {y+h}L{x-r*.3:.0f} {y+h+w*.9:.0f}H{x+r*.3:.0f}L{x+r} {y+h}Z', SHADE, 6)] if foot else []
        o += [ink(f'M{x-r} {y}H{x+r}V{y+h}H{x-r}Z', body, 7), flat(f'M{x+r*.25:.0f} {y+3}H{x+r-3}V{y+h-3}H{x+r*.25:.0f}Z', SAND), flat(f'M{x-r*.3:.0f} {y+h*.3:.0f}h{w*.24:.0f}v{h*.4:.0f}h{-w*.24:.0f}Z', WIN)]
        o += [ink(f'M{x-r*1.2:.0f} {y}C{x-r*1.1:.0f} {y-w*.5:.0f} {x-r*.4:.0f} {y-w*.7:.0f} {x} {y-w}C{x+r*.4:.0f} {y-w*.7:.0f} {x+r*1.1:.0f} {y-w*.5:.0f} {x+r*1.2:.0f} {y}Z', SAND, 7), line(f'M{x-r*.45:.0f} {y-2}Q{x-r*.4:.0f} {y-w*.5:.0f} {x} {y-w*.9:.0f}Q{x+r*.4:.0f} {y-w*.5:.0f} {x+r*.45:.0f} {y-2}', 4), f'<circle cx="{x}" cy="{y-w*1.12:.0f}" r="{w*.14:.1f}" fill="{STONE}" stroke="{INK}" stroke-width="5"/>']
        return ''.join(o)
    def teeth(x0, y0, x1, y1, n, h, fill):      # merlons with a round shield, along a line
        o = ''; dx, dy = (x1 - x0) / n, (y1 - y0) / n
        for i in range(n): a, b = x0 + dx * (i + .1), y0 + dy * (i + .1); c, e = x0 + dx * (i + .74), y0 + dy * (i + .74); o += ink(P((a, b), (a, b - h * .75), ((a + c) / 2, (b + e) / 2 - h), (c, e - h * .75), (c, e)), fill, 5)
        return o
    out = [turret(100, 100, 24, 46, SAND), turret(300, 118, 26, 46)]
    out += [turret(48, 330, 26, 40, SAND)]
    # upper room
    out += [teeth(86, 122, 160, 92, 4, 18, SAND), teeth(160, 92, 300, 128, 7, 18, STONE), ink('M80 122L160 90V160H80Z', SHADE), ink('M160 90L302 126V190H160Z', STONE), flat('M250 114L299 127V186H250Z', SAND)]
    # tower
    out += [ink('M58 190L156 170L152 486L46 462Z', SHADE), ink('M156 170L326 196V484L152 486Z', STONE), flat('M262 190L322 199V480H262Z', SAND), line('M156 170V486', 6)]
    out += [ink('M44 186L160 146V176L48 212Z', SAND, 8), ink('M160 146L338 182V210L160 176Z', STONE, 8), teeth(46, 186, 160, 146, 5, 24, SAND), teeth(160, 146, 338, 182, 8, 24, STONE), turret(166, 46, 30, 62)]
    # balcony and windows
    out += [ink('M212 286L246 262L284 290Z', SAND, 6), ink('M216 288H280V318H216Z', WIN, 6), line('M232 288V318M248 288V318M264 288V318', 6, STONE), ink('M206 316H290V336H206Z', STONE, 6), flat('M220 340H276L262 354H234Z', DEEP), ink('M226 212q10 -14 20 0v26h-20ZM250 216q10 -14 20 0v26h-20Z', WIN, 5), ink('M276 380h18v24h-18ZM214 398q10 -14 20 0v28h-20Z', WIN, 5), ink('M84 246q12 -16 24 -4v34l-24 4ZM86 354q12 -16 24 -4v32l-24 2Z', WIN, 5), turret(158, 316, 40, 64)]
    # bastion
    out += [teeth(292, 384, 580, 398, 13, 24, STONE), ink('M288 384L584 398V486H288Z', STONE), flat('M288 440H580V482H288Z', SAND), line('M288 410L584 420', 5)] + [ink(f'M{x} 438h24v22h-24Z', WIN, 5) for x in (396, 436, 476, 516)] + [line(''.join(f'M{x} {y}h22' for x, y in ((180, 230), (196, 256), (176, 380), (240, 452), (184, 440), (300, 300), (296, 340), (420, 474), (320, 428))), 4, SHADE)]
    out += [turret(352, 352, 46, 62), turret(540, 352, 26, 34, foot=0), turret(582, 374, 36, 54), ink('M20 484C120 470 220 494 320 480C420 470 520 494 640 478V512H20Z', DEEP, 8)]
    return svg('10 -4 630 520', *out)

@figure
def carmo():      # the church without a roof: pointed arches against the sky
    out = []
    def bay(x, w, top, foot, tone, dark):      # pillar left of an arch, and the arch itself with its thick rim
        r = w / 2; return ink(f'M{x} {foot}V{top+w*.62:.0f}C{x} {top+w*.3:.0f} {x+r*.6:.0f} {top+w*.06:.0f} {x+r} {top}C{x+w-r*.6:.0f} {top+w*.06:.0f} {x+w} {top+w*.3:.0f} {x+w} {top+w*.62:.0f}V{foot}H{x+w-w*.13:.0f}V{top+w*.66:.0f}C{x+w-w*.13:.0f} {top+w*.42:.0f} {x+w-r*.7:.0f} {top+w*.24:.0f} {x+r} {top+w*.17:.0f}C{x+r*.7:.0f} {top+w*.24:.0f} {x+w*.13:.0f} {top+w*.42:.0f} {x+w*.13:.0f} {top+w*.66:.0f}V{foot}Z', tone, 8) + flat(f'M{x+w-w*.09:.0f} {foot-4}V{top+w*.64:.0f}C{x+w-w*.09:.0f} {top+w*.36:.0f} {x+w-r*.7:.0f} {top+w*.18:.0f} {x+r} {top+w*.1:.0f}C{x+w-r*.6:.0f} {top+w*.1:.0f} {x+w-5} {top+w*.32:.0f} {x+w-5} {top+w*.62:.0f}V{foot-4}Z', dark)
    # side wall with small windows, broken at the top
    wall = lambda s: ink('M-160 130L-90 70L-20 104L60 60L96 92L150 70L196 120L240 104V620H-160Z', SHADE) + ''.join(ink(f'M{x} 330V230q26 -54 52 0v100Z', DEEP, 7) for x in (-76, 24, 120)) + line('M-150 380H236M20 150h40M130 170h50M70 420h60', 5, DEEP)
    out += [wall(0), f'<g transform="matrix(-1 0 0 1 1000 0)">{wall(1)}</g>']
    for x, w, t, tone, dark in ((330, 340, 170, SAND, SHADE), (250, 500, 90, STONE, SAND), (130, 740, -20, STONE, SAND)): out += [bay(x, w, t, 620, tone, dark)]
    for x in (130, 250, 330): 
        w = {130: 740, 250: 500, 330: 340}[x]; k = w * .13
        for a in (x, x + w - k): out += [ink(f'M{a-7:.0f} {[0,430,452,466][[0,130,250,330].index(x)]}h{k+14:.0f}v{20 if x == 130 else 14}h{-k-14:.0f}Z', STONE, 6), ink(f'M{a-9:.0f} 590h{k+18:.0f}v34h{-k-18:.0f}Z', SAND, 7)]
    out += [ink('M-160 612H1160V680H-160Z', '#3f9a3c'), line('M60 640h60M300 652h80M560 640h70M820 650h60', 6, '#a5dd72')]
    return svg('-130 -40 1260 700', *out)

def person(x, y, h, robe, dark, hat=0, holds=''):      # a stone figure seen from the side, looking right; y is where it stands
    k = h / 100; t = f'<g transform="translate({x} {y}) scale({k:.2f})">'
    t += ink('M-24 0C-26 -30 -24 -58 -12 -76H10C20 -62 22 -30 26 0Z', robe, 7/k*.8) + flat('M4 -70H9C18 -58 20 -30 23 -3H4Z', dark) + line('M-10 -8V-44M-2 -4V-36', 4)
    t += f'<circle cx="2" cy="-88" r="12" fill="{STONE}" stroke="{INK}" stroke-width="{7/k*.8:.1f}"/>' + (ink('M-16 -92C-14 -112 16 -112 18 -92Z', dark, 6/k*.8) if hat == 1 else ink('M-12 -86C-18 -104 8 -112 14 -96C4 -100 -4 -96 -6 -80Z', dark, 5/k*.8) if hat == 2 else '')
    return t + ink('M-2 -66C8 -62 18 -58 32 -60L34 -50C18 -46 4 -48 -6 -52Z', robe, 6/k*.8) + holds + '</g>'

@figure
def padrao():      # Padrao dos Descobrimentos from the side: the sail and the row of people climbing to the bow (parts/padrao/shots/far-west)
    ship = ink('M26 -78H64L56 -62H34Z', DEEP, 5) + ink('M44 -80V-112L62 -86Z', STONE, 5); flag = line('M30 -30V-150', 6) + ink('M30 -148H70L58 -134L70 -120H30Z', '#e8482c', 5)
    out = [ink('M250 30L268 24V200L250 220Z', SHADE), ink('M268 24L588 96V300C650 350 690 440 690 560V760H120L236 470C300 380 330 300 262 214L268 200Z', STONE), flat('M470 72L584 98V302C646 352 686 440 686 560V756H560C600 560 560 380 470 320Z', SAND), ink('M262 214C330 300 300 380 236 470L120 760H70L206 440C250 360 280 290 246 218Z', SHADE)]
    out += [line('M290 90L560 150M290 130L400 154M330 380H470M300 450H420M560 440H660M250 560H360M600 520H680', 5, SHADE), ink('M352 150H430V228C430 262 412 280 391 290C370 280 352 262 352 228Z', '#e8482c', 7), ink('M391 150H430V228C430 262 412 280 391 290Z', '#b5301c', 7)] + [ink(f'M{x} {y}h14v16h-14Z', STONE, 4) for x, y in ((364, 164), (404, 164), (364, 226), (404, 226), (384, 194))]
    row = [(330 + i * 57, 716 - i * 31) for i in range(10)]
    out += [ink('M20 760V712H300L880 410L812 800H20Z', SAND), flat('M700 508L874 418L808 794H640Z', SHADE), line('M20 712H300L880 410', 11)]
    for i, (x, y) in enumerate(row): out += [person(x, y + 2, 118 + (i % 3) * 6, STONE if i % 2 else SAND, SHADE, i % 3, flag if i == 5 else line('M30 -20V-116M20 -98H40', 7) if i == 2 else '')]
    out += [person(858, 424, 158, STONE, SHADE, 1, ship), ink('M-240 796H1240V1000H-240Z', '#1f63cf', 9), line('M20 826q30 -12 60 0t60 0M420 834q30 -12 60 0t60 0M760 826q30 -12 60 0t60 0', 6, '#8cc4ff')]
    return svg('-150 0 1300 850', *out)

@figure
def arch():      # Arco da Rua Augusta from the square, traced over our own model (parts/arch/shots/37)
    m = lambda d: f'<g transform="matrix(-1 0 0 1 0 0)">{d}</g>'; both = lambda f: f(SAND, SHADE) + m(f(STONE, SAND))
    wing = lambda a, b: ink('M150 540H400V1010H150Z', a) + ink('M150 520H412V552H150Z', b, 8) + ink('M288 1010V880C288 820 372 820 372 880V1010Z', DEEP, 8) + ink('M304 716H352V796H304Z', '#3a2a3a', 7) + line('M328 716V796', 4, a) + ink('M290 796H366V812H290Z', b, 6) + ink('M286 640H396V662H286Z', b, 7) + ink('M388 700H410V1010H388Z', b, 7)
    attic = lambda a, b: ink('M0 250H262V540H0Z', a) + ink('M200 300H252V480H200Z', b, 7) + ink('M-4 224H280V256H-4Z', b, 8)
    man = ink('M-20 60C-24 20 -18 -10 0 -22C18 -10 24 20 20 60Z', STONE, 7) + flat('M4 -14C16 -4 20 20 16 56H4Z', SAND) + f'<circle cx="0" cy="-34" r="13" fill="{STONE}" stroke="{INK}" stroke-width="7"/>' + ink('M-28 60H28V74H-28Z', SAND, 6)
    column = lambda x: ink(f'M{x-17} 664H{x+17}V940H{x-17}Z', STONE, 7) + flat(f'M{x+3} 668H{x+14}V936H{x+3}Z', SAND) + ink(f'M{x-25} 640H{x+25}L{x+17} 672H{x-17}Z', SAND, 6) + ink(f'M{x-25} 936H{x+25}V952H{x-25}Z', SAND, 6)
    river = ink('M290 520C300 470 330 440 356 452C372 430 398 446 392 470C420 476 440 500 440 522Z', STONE, 8) + flat('M360 458C376 480 400 486 434 516H340Z', SAND)
    sit = ink('M40 206C40 160 56 130 80 128C100 130 104 150 100 164C130 170 142 190 146 206Z', STONE, 7) + f'<circle cx="82" cy="116" r="14" fill="{STONE}" stroke="{INK}" stroke-width="7"/>'
    out = [ink('M-300 500H300V1010H-300Z', SAND), both(wing), both(lambda a, b: river), both(attic), flat('M-8 262H8V536H-8Z', STONE)]
    out += ['@HOLE@', ink('M-140 1010V650C-140 470 140 470 140 650V1010H96V660C96 540 -96 540 -96 660V1010Z', SAND), flat('M60 520C120 550 137 600 137 650V1006H100V660C98 600 90 570 60 548Z', SHADE), ink('M-26 500H26L18 566H-18Z', STONE, 8)]
    out += [ink('M-96 296H96V420C96 456 40 470 0 486C-40 470 -96 456 -96 420Z', SAND, 7), ink('M-40 340H40V404C40 432 20 446 0 456C-20 446 -40 432 -40 404Z', STONE, 7), ink('M-36 336L-44 304L-20 318L0 296L20 318L44 304L36 336Z', '#f8b90f', 6), line('M-84 320C-60 350 -84 380 -56 410M84 320C60 350 84 380 56 410M-24 366H24M-24 390H24M-18 414H18', 6, SHADE)]
    out += [both(lambda a, b: ink('M144 600H292V642H144Z', b, 8) + ink('M144 950H292V1010H144Z', a, 8)), *(column(x) for x in (-262, -218, -174, 174, 218, 262)), *(f'<g transform="translate({x} 400)">{man}</g>' for x in (-226, -170, 170, 226))]
    out += [ink('M-130 200H130V228H-130Z', SAND, 8), ink('M-60 150H60V204H-60Z', STONE, 8), sit, m(sit), ink('M-34 156C-40 110 -30 70 0 52C30 70 40 110 34 156Z', STONE, 8), flat('M6 60C28 74 36 112 30 152H8Z', SAND), f'<circle cx="0" cy="34" r="16" fill="{STONE}" stroke="{INK}" stroke-width="8"/>', both(lambda a, b: ink('M18 76C44 78 58 72 76 66L80 78C60 90 40 96 22 94Z', a, 7)), f'<circle cx="-92" cy="72" r="17" fill="none" stroke="#3f9a3c" stroke-width="9"/><circle cx="92" cy="72" r="17" fill="none" stroke="#3f9a3c" stroke-width="9"/>']
    out += [ink('M-430 1004H430V1034H-430Z', SAND)]
    out[out.index('@HOLE@')] = flat('M-118 1010V655C-118 505 118 505 118 655V1010Z', '#8cc4ff') + ink('M-118 1010V760L-62 800V1010ZM118 1010V760L62 800V1010Z', '#e8b04a', 6) + line('M-100 810v40M-82 822v36M-100 890v40M-82 896v36M100 810v40M82 822v36M100 890v40M82 896v36', 9, '#6e4430') + flat('M-62 960H62V1010H-62Z', '#b9b2a2')      # Rua Augusta behind it
    return svg('-440 6 880 1034', *out)

@figure
def column():      # Rossio's column with King Pedro IV
    G, GD, GL = '#2f6f5e', '#163f38', '#6fbf9d'; b = lambda x0, x1, y0, y1, c=STONE, d=SAND, w=9: ink(f'M{x0} {y0}H{x1}V{y1}H{x0}Z', c, w) + flat(f'M{x0+(x1-x0)*.66:.0f} {y0+4}H{x1-4}V{y1-4}H{x0+(x1-x0)*.66:.0f}Z', d)
    out = [b(20, 620, 1130, 1260, '#a9c3d8', '#7d9ab5'), b(90, 550, 1010, 1130), b(74, 566, 990, 1016, SAND, SHADE), b(134, 506, 850, 990), b(116, 524, 826, 854, SAND, SHADE)]
    out += [ink('M196 884H444V956H196Z', SAND, 7), line('M220 908H420M240 932H400', 6, DEEP)] + [f'<circle cx="{x}" cy="1070" r="26" fill="{SAND}" stroke="{INK}" stroke-width="7"/><circle cx="{x}" cy="1070" r="10" fill="{SHADE}"/>' for x in (160, 266, 374, 480)]
    out += [ink('M214 826C214 790 236 780 240 760H400C404 780 426 790 426 826Z', STONE), b(240, 400, 620, 766)]
    lady = ink('M-24 70C-26 20 -20 -10 0 -20C20 -10 26 20 24 70Z', STONE, 7) + flat('M4 -14C18 -4 22 20 20 66H4Z', SAND) + f'<circle cx="0" cy="-32" r="13" fill="{STONE}" stroke="{INK}" stroke-width="7"/>'
    out += [f'<g transform="translate({x} 690)">{lady}</g>' for x in (272, 368)] + [f'<g transform="translate(320 688) scale(1.1)">{lady}</g>', b(228, 412, 604, 628, SAND, SHADE)]
    out += [ink('M250 604L258 330H382L390 604Z', STONE), flat('M340 334H378L386 600H342Z', SAND), line('M278 340L272 598M300 340L297 598M322 340V598M344 340L347 598M364 340L369 598', 6)]
    out += [ink('M258 330C250 310 226 300 222 268L250 280L262 246L290 272L320 240L350 272L378 246L390 280L418 268C414 300 390 310 382 330Z', STONE), flat('M350 274L377 252L388 284L414 272C408 298 388 308 380 326H344Z', SAND), b(216, 424, 226, 250, SAND, SHADE), ink('M268 226C268 206 372 206 372 226Z', G, 8)]
    out += [ink('M250 214C262 150 256 110 282 84H362C392 110 386 160 396 214C370 224 352 206 346 190H300C294 206 276 222 250 214Z', GD), ink('M296 214L300 150H344L350 214H326L322 166L318 214Z', G, 8), ink('M286 88C300 74 344 74 358 88L352 160H292Z', G, 8), flat('M330 84L354 90L349 156H330Z', GD), ink('M290 92C262 104 262 134 276 150L300 140L286 126L302 108ZM356 92C392 88 402 70 414 58L400 48C388 60 372 66 350 72Z', GL, 7), ink('M404 30L428 40L416 74L392 64Z', STONE, 6), line('M300 96C316 112 330 112 344 96', 5, '#f8b90f')]
    out += [ink('M302 48C300 20 344 20 342 48C342 70 332 80 322 80C312 80 302 70 302 48Z', GL, 8), flat('M324 30C340 32 340 44 338 52C338 66 330 74 324 76Z', G), line('M298 40C300 12 346 10 346 42', 11, GD)]
    return svg('0 -4 640 1264', *out)

@figure
def castle():      # Castelo de Sao Jorge on its hill, for the low panel under the sky
    def keep(x, y, w, h, a=STONE, b=SAND): 
        n = max(3, round(w / 30)); q = w / n; top = 'M' + f'{x} {y+h}V{y}' + ''.join(f'h{q*.6:.1f}v18h{q*.4:.1f}v-18' for _ in range(n - 1)) + f'h{q*.6:.1f}V{y+h}Z'
        return ink(top, a) + flat(f'M{x+w*.62:.0f} {y+26}H{x+w-q*.4-5:.0f}V{y+h-4}H{x+w*.62:.0f}Z', b) + ink(f'M{x+w*.4:.0f} {y+52}h12v34h-12Z', '#3a2a3a', 5)
    flag = lambda x, y: line(f'M{x} {y}V{y-74}', 8) + ink(f'M{x} {y-72}C{x+20} {y-84} {x+30} {y-60} {x+58} {y-70}V{y-36}C{x+30} {y-26} {x+20} {y-50} {x} {y-38}Z', '#d8402f', 6) + flat(f'M{x+3} {y-70}C{x+10} {y-74} {x+16} {y-74} {x+22} {y-70}V{y-42}C{x+16} {y-46} {x+10} {y-44} {x+3} {y-41}Z', '#2f8a45')
    tree = lambda x, y, r: ink(f'M{x-r} {y}C{x-r*1.4:.0f} {y-r*.8:.0f} {x-r*.5:.0f} {y-r*1.6:.0f} {x} {y-r*1.3:.0f}C{x+r*.6:.0f} {y-r*1.6:.0f} {x+r*1.4:.0f} {y-r*.7:.0f} {x+r} {y}Z', '#2f8a45', 7) + line(f'M{x-r*.5:.0f} {y-r*.7:.0f}q{r*.3:.0f} {-r*.3:.0f} {r*.6:.0f} 0', 5, '#8fd07a')
    out = [flag(250, 104), flag(748, 84), keep(560, 150, 170, 200, SAND, SHADE), keep(330, 160, 150, 190, SAND, SHADE), keep(60, 210, 880, 170), keep(190, 104, 130, 270), keep(690, 84, 126, 290), keep(456, 150, 100, 224), keep(-10, 190, 110, 190, SAND, SHADE), keep(890, 184, 120, 190)]
    out += [line('M120 300h40M360 310h36M600 290h40M850 320h36M236 250h30M734 240h30M410 340h30', 5, SHADE), ink('M-40 372C120 340 260 380 420 356C600 336 760 380 1040 344V760H-40Z', '#1f6b3a')]
    out += [tree(x, y, r) for x, y, r in ((40, 390, 40), (150, 384, 34), (330, 396, 44), (470, 386, 34), (610, 392, 40), (820, 392, 44), (950, 380, 38))]
    return svg('0 0 1000 690', *out)

@figure
def cais():      # Cais das Colunas: two pillars where the steps go down into the river
    def pillar(x): return ink(f'M{x-46} 560H{x+46}V640H{x-46}Z', SAND) + ink(f'M{x-34} 250H{x+34}L{x+38} 560H{x-38}Z', STONE) + flat(f'M{x+8} 254H{x+30}L{x+34} 556H{x+8}Z', SAND) + line(f'M{x-36} 330h72M{x-36} 410h73M{x-37} 490h74', 6) + ink(f'M{x-48} 226H{x+48}V254H{x-48}Z', SAND) + ink(f'M{x-30} 226C{x-30} 206 {x+30} 206 {x+30} 226Z', STONE, 8) + f'<circle cx="{x}" cy="184" r="30" fill="{STONE}" stroke="{INK}" stroke-width="9"/>' + flat(f'M{x+6} 160A26 26 0 0 1 {x+6} 208Q{x+20} 184 {x+6} 160Z', SAND)
    out = [f'<circle cx="500" cy="470" r="120" fill="#ffd84a" stroke="{INK}" stroke-width="9"/>', ink('M-60 520H1060V800H-60Z', '#1f63cf')] + [line(''.join(f'M{x} {y}q{w/4:.0f} -11 {w/2:.0f} 0t{w/2:.0f} 0' for x, y, w in ((420, 552, 160), (380, 588, 240), (60, 560, 120), (820, 564, 130), (440, 622, 120))), 8, '#8cc4ff')]
    out += [ink('M560 498L620 430V498ZM626 498V416L668 498ZM548 506H676L656 530H568Z', STONE, 7), pillar(250), pillar(750)]
    out += [ink(f'M{170-i*60} {636+i*34}H{830+i*60}V{672+i*34}H{170-i*60}Z', STONE if i % 2 else SAND) for i in range(4)]
    return svg('0 100 1000 660', *out)

@figure
def aqueduct():      # Aqueduto das Aguas Livres: pointed arches across the valley
    out = []; xs = [-60, 130, 350, 640, 860, 1060]
    d = 'M-60 60H1060V700H-60Z' + ''.join(f'M{a+26} 700V{t+(b-a)*.5:.0f}C{a+30} {t+(b-a)*.22:.0f} {(a+b)/2-20:.0f} {t+12} {(a+b)/2:.0f} {t}C{(a+b)/2+20:.0f} {t+12} {b-30} {t+(b-a)*.22:.0f} {b-26} {t+(b-a)*.5:.0f}V700Z' for a, b, t in zip(xs, xs[1:], (170, 140, 120, 140, 170)))
    out += [ink(d, STONE)] + [flat(f'M{x-22} 120H{x+22}V700H{x+2}V160Z', SAND) for x in xs[1:-1]] + [ink('M-60 40H1060V84H-60Z', SAND), line(''.join(f'M{x} 40V84' for x in range(-20, 1060, 60)), 5, SHADE)]
    for x in (240, 495, 750): out += [ink(f'M{x-30} 40V-14H{x+30}V40Z', STONE), ink(f'M{x-42} -14L{x} -56L{x+42} -14Z', '#d8402f', 8), ink(f'M{x-9} 40V6q9 -12 18 0V40Z', '#3a2a3a', 5)]
    return svg('0 -70 1000 690', *out)

@figure
def climb():      # tram 28 from the front, coming down a steep street
    Y, YD, W, WD, WOOD, GL, GD, ROOF, RD, RED = '#f8b90f', '#d98a0c', '#fff6e2', '#cfc6b4', '#a5522a', '#5fa6bd', '#1d3347', '#6b727f', '#434955', '#7a2023'
    n, w = word('28', 0, 0, 62)
    out = [ink('M-60 1000L380 560H620L1060 1000Z', '#a39b8a')] + [line(d, 16) + line(d, 6, '#dfe6ee') for d in ('M400 560L250 1000', 'M600 560L750 1000', 'M440 560L372 1000', 'M560 560L628 1000')]
    out += [line('M640 180L700 -10', 16), line('M640 180L700 -10', 7, '#c9ced4'), ink('M300 178H700V250H300Z', '#2b2733'), ink('M356 98H644L660 190H340Z', ROOF), ink('M380 112H620V176H380Z', '#101315', 6), f'<g transform="translate({500-w/2:.0f} 114) scale(1)"><path d="{n}" fill="#ffd84a" fill-rule="evenodd"/></g>']
    out += [ink('M236 262C250 200 380 184 500 184C620 184 750 200 764 262Z', ROOF), flat('M560 188C660 194 748 212 758 258H620C640 230 620 200 560 188Z', RD), ink('M250 262H750L760 800H240Z', W), flat('M244 540H756L760 796H240Z', Y), flat('M640 262H746L756 796H600C680 700 690 420 640 262Z', '#0000'), flat('M650 540H753L757 796H590C640 720 655 640 650 540Z', YD), flat('M690 266H746L751 536H690Z', WD), line('M244 540H756', 12), line('M242 740H758', 6)]
    for x, u in ((272, 118), (410, 180), (610, 118)): out += [ink(f'M{x} 306Q{x+u/2:.0f} 286 {x+u} 306V520H{x}Z', WOOD, 7), flat(f'M{x+13} 320Q{x+u/2:.0f} 302 {x+u-13} 320V506H{x+13}Z', GD), flat(f'M{x+13} 470L{x+u-13} {max(330, 470-u*1.1):.0f}V{max(376, 510-u*.9):.0f}L{x+13} 506Z', GL)]
    out += [f'<circle cx="500" cy="640" r="44" fill="{RED}" stroke="{INK}" stroke-width="11"/><circle cx="500" cy="640" r="26" fill="#fff6c8" stroke="{INK}" stroke-width="6"/>', *(f'<circle cx="{x}" cy="768" r="18" fill="#fff6c8" stroke="{INK}" stroke-width="7"/>' for x in (290, 710)), ink('M226 794H774V836H226Z', RED), ink('M300 846H700L740 930H260Z', RED), line('M290 872H710M276 900H724M400 846L380 930M500 846V930M600 846L620 930', 8), line('M236 330C196 330 190 350 190 372V420M764 330C804 330 810 350 810 372V420', 9), ink('M172 360H206V446H172ZM794 360H828V446H794Z', '#2b2733', 7)]
    return svg('0 -10 1000 1010', *out)

def bird(x, y, k, flip=False):      # the pigeon without its pillar
    a = pigeon(); b = a[a.index('<defs>'):a.index('<g stroke=')] + a[a.index('</g>', a.index('transform="translate(')) + 4:-6]
    return f'<g transform="translate({x} {y}) scale({-k if flip else k} {k})">{b}</g>'

@figure
def flock():      # pigeons round a lost tart, on Rossio's waves
    wave = ''.join(f'M-60 {y}' + ''.join(f'q60 {-h} 120 0t120 0' for _ in range(5)) + f'V{y+t}' + ''.join(f'q-60 {h} -120 0t-120 0' for _ in range(5)) + 'Z' for y, h, t in ((450, 26, 16), (510, 34, 24), (584, 44, 32), (676, 56, 42)))
    return svg('0 0 1000 760', ink('M-60 420H1060V800H-60Z', STONE), flat(wave, '#3a3f49'), bird(60, 330, .36), bird(930, 340, .34, True), tart(500, 690, 200, -6), line('M400 700h10M660 690h12M690 716h8M372 676h8', 9, '#a9561a'))

@figure
def tray():      # a pyramid of tarts
    return svg('0 0 1000 640', ink('M60 560H940C930 604 880 620 830 620H170C120 620 70 604 60 560Z', '#e6edf4'), flat('M640 566H932C920 600 878 614 830 614H560Z', '#9db4cc'), *(tart(500 + (i - (n - 1) / 2) * 212, 566 - r * 118, 206, 0) for r, n in enumerate((4, 3, 2, 1)) for i in range(n)))

if __name__ == '__main__':
    for name, draw in {'title': title, **FIGURES}.items(): (HERE / f'{name}.svg').write_text(draw()); print(name, (HERE / f'{name}.svg').stat().st_size // 1000, 'kB')
