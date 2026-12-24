# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Reads places off the photos with the cameras of cams.json: on(photo, px, py, u=6.8) crosses the sight line with a wall (u, v or z given)."""
import json, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from solve import HERE, project
CAMS = json.loads((HERE/'cams.json').read_text())['cams']
def ray(photo, px, py):
    """Eye and direction of the sight line through a pixel."""
    c = CAMS[str(photo)]; cam, wh = np.array(c['cam']), c['wh']; f = np.exp(cam[6]); X, Y = (px - wh[0]/2 - cam[7])/f, (wh[1]/2 + cam[8] - py)/f; a, b = X, Y
    for _ in range(30): k = 1 + cam[9]*(a*a + b*b); a, b = X/k, Y/k
    cr, sr, cy, sy, ct, st = np.cos(cam[5]), np.sin(cam[5]), np.cos(cam[3]), np.sin(cam[3]), np.cos(cam[4]), np.sin(cam[4]); a, b = a*cr - b*sr, a*sr + b*cr
    return cam[:3], np.array([cy*ct, sy*ct, st]) + a*np.array([sy, -cy, 0]) + b*np.array([-cy*st, -sy*st, ct])
def on(photo, px, py, **plane): (k, val), = plane.items(); i = 'uvz'.index(k); e, d = ray(photo, px, py); return e + d*(val - e[i])/d[i]
def show(photo, plane, pts):
    for n, (x, y) in pts.items(): print(photo, plane, n, on(photo, x, y, **plane).round(2))
def to(photo, u, v, z): c = CAMS[str(photo)]; return project(np.array(c['cam']), (u, v, z), c['wh']).round(1)
if __name__ == '__main__':
    show(104, dict(u=6.8), dict(corner_under_corbel=(1147, 580), wallfoot_S=(1300, 1210), rope=(1500, 1212), low_win_sill_L=(1395, 1065), low_win_sill_R=(1458, 1062), low_win_top=(1427, 966), low_frame_top=(1424, 950), twin_L_sill=(1376, 655), twin_R_sill=(1470, 648), twin_top=(1424, 553), twin_open_top=(1405, 568), balc_foot_corbel=(1420, 930), balc_roof=(1420, 700), stat_top=(1727, 620), stat_foot=(1732, 778)))
    show(104, dict(u=7.75), dict(balu_bl=(1367, 875), balu_br=(1470, 875), balu_tl=(1365, 835), balu_tr=(1470, 826), eave_l=(1358, 745), eave_r=(1478, 735)))
    show(104, dict(u=7.5), dict(corb_low=(1430, 545), rope=(1430, 493), par_top=(1460, 450), m1=(1193, 432), m2=(1267, 420), m4=(1420, 402), m7=(1658, 372), m7bot=(1660, 440), m4l=(1395, 404), m4r=(1445, 400)))
    show(104, dict(u=6.0), dict(corner_low=(1193, 415), corner_N=(1697, 380), rope=(1450, 243), par=(1470, 210), mer1=(1288, 195), mer4=(1416, 172), mer8=(1597, 142), win_l=(1407, 420), win_r=(1467, 410), win_top=(1435, 374), frame=(1430, 356), tur_foot=(1205, 350), tur_foot_N=(1690, 285)))
    show(104, dict(u=12.5), dict(foot_S=(145, 1447), foot_N=(1155, 1470), rope_S=(300, 1200), rope_N=(1050, 1193), par_S=(600, 1142), par_N=(1040, 1132), m1=(273, 1088), m1b=(273, 1168), m10=(1013, 1068), m10b=(1013, 1160), e1l=(262, 1330), e1r=(321, 1330), e1b=(262, 1400), e2l=(411, 1330), e3l=(565, 1330), e4l=(728, 1334), e5l=(902, 1337), e5r=(972, 1335), e5b=(902, 1413), e5br=(972, 1418), tur=(1150, 1390)))
    show(104, dict(u=12.8), dict(m2=(349, 1086), m3=(425, 1085), m4=(510, 1082), m5=(588, 1080), m6=(666, 1078), m7=(750, 1075), m8=(836, 1072), m9=(922, 1070)))
    show(29, dict(v=6.8), dict(cornerE=(705, 1060), foot_corb=(1628, 1090), twin_l=(1105, 1240), twin_r=(1262, 1238), twin_top=(1180, 1085), low_l=(1132, 1875), low_r=(1228, 1875), low_top=(1180, 1727), knot=(1190, 2090), rope=(1000, 2085), base=(1200, 2382), base2=(1200, 2420), block_top=(480, 2190), block_l=(248, 2230)))
    show(29, dict(v=6.0), dict(cL=(765, 780), cR=(1550, 800), rope=(1100, 575), win=(1140, 890), wintop=(1140, 780), arch=(1175, 695), arch_l=(1085, 780), arch_r=(1265, 790), m1=(933, 405), m4=(1163, 433), m7=(1387, 457)))
    show(101, dict(u=-6.8), dict(corner=(262, 740), twin=(520, 840), twin_top=(520, 755), stair=(650, 780), stair2=(652, 905), stair3=(654, 1020), rope=(500, 1320), foot=(500, 1500), SWcorner=(818, 740)))
    show(101, dict(u=-7.75), dict(bl=(488, 1055), br=(585, 1055), eave=(478, 935)))
    show(101, dict(u=-12.5), dict(rope=(900, 1303), par=(1000, 1247), m1=(850, 1195), m2=(938, 1193), m3=(1023, 1192), m4=(1108, 1190), m5=(1192, 1189), m6=(1276, 1187), m7=(1360, 1186), m8=(1441, 1184), m9=(1521, 1181), m10=(1605, 1180), e1=(895, 1415), e1b=(955, 1465), e2=(1060, 1410), e3=(1226, 1405), e4=(1400, 1398), e5=(1567, 1394), foot=(1000, 1480), waterline=(700, 1610)))
    show(151, dict(v=-7.9), dict(l=(541, 1290), rope=(700, 1283), arch1=(655, 1115), a1l=(620, 1150), a1r=(692, 1150), a2l=(716, 1150), a2r=(785, 1150), a4l=(1006, 1150), a6r=(1264, 1150), bal_top=(655, 1218), top_rope=(700, 1070), roof=(700, 1045), l2=(1343, 1290), corb=(700, 1350)))
    show(151, dict(v=-6.8), dict(l=(551, 1450), r=(1328, 1450), foot=(560, 1580), win1l=(782, 1015), win1r=(853, 1015), win1t=(817, 908), win2l=(1040, 1010), win2r=(1115, 1010), frame_l=(757, 1035), frame_r=(872, 1035), frame_t=(815, 878), arms_top=(950, 842), arms_l=(895, 900), arms_r=(1010, 900), arms_b=(955, 1012), sph=(664, 935), sph2=(1231, 935), roof=(700, 1045), corb=(700, 848), rope=(700, 775)))
    show(151, dict(v=-22.6), dict(foot_l=(404, 1776), foot_r=(1423, 1774), top=(600, 1625), nl=(865, 1640), nr=(975, 1640), fig_b=(925, 1620), fig_t=(930, 1295), can=(930, 940), post_t=(490, 1277), con1=(628, 1362), con1b=(628, 1600)))
