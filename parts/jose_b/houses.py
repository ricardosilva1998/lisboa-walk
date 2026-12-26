# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The 17 fronts of the piece (15 houses, two with a side in Rua do Carriao) -> data/houses.json for parts/chiado/rows.js. Called by build.py, which knows the ground.
Corners, eaves: docs/study/test/jose_two.md, eaves checked against the laser 26 December (all within .4 m). Floors, colours, openings: photos jose-06, 07 (west row, 126-132), 08, 09 (138-140, 134-136), 10 (149-159); what no photo shows is by rule and marked (rule)."""
E, FR, RE, LO, SG = 'e', 'fr', 're', 'lo', 'sg'
def even(L, n): return [round((i + .5)*L/n, 2) for i in range(n)]
def S(y, w, h, kind, *more): return [y, w, h, kind, *more]
# id: a, b (left and right end seen from the street), eave, base (level of the ground floor), the rest as in parts/chiado/NOTES.md
FRONTS = {
 # ---- west, from the south
 'W1': dict(a=[-144.1, 721.9], b=[-150.8, 737.6], top=24.8, base=10.98, band=4.0, bays=even(17.07, 6), floors=[[4.3, FR, 'low', 'bars'], [7.75, FR, 'c', 'bars'], [11.2, RE, None, 'bars'], [.95, RE, None, 'bars', None, [4.27, 9.96, 12.8]]],
            plaster='f0dfae', stone='cfc6b2', joinery='white', ground='plaster', head='straight', ledge=1, run=[.05, 17.02], shops=[S(1.42, 1.3, 2.9, 'house'), S(7.11, 1.5, 2.9, 'house'), S(15.65, 2.1, 2.9, 'shutter')], doors=['brown', 'green'], pipe=1, age='streaks', no=131, ac=0),
 'W2': dict(a=[-150.8, 737.6], b=[-156.25, 750.5], top=25.4, base=11.2, band=4.0, bays=even(14.0, 5), floors=[[4.3, FR, 'low', 'bars'], [7.75, FR, 'e', 'bars'], [11.3, RE, None, 'bars'], [.95, RE, None, 'bars', None, [1.4, 7.0, 9.8]]],
            plaster='f1e0b0', stone='cfc6b2', joinery='white', ground='plaster', head='straight', shops=[S(4.2, 1.3, 2.9, 'house'), S(12.6, 1.3, 2.9, 'house')], doors=['brown'], pipe=0, age='streaks', no=141, ac=0),
 'W3': dict(a=[-156.25, 750.5], b=[-160.9, 763.2], top=28.9, base=11.48, band=4.0, bays=[1.75, 5.0, 8.25, 11.5], floors=[[4.95, RE, None, 'bars'], [7.95, FR, E, 'bars'], [11.2, FR, E, 'bars'], [14.75, SG, None, 'bars']],
            plaster='eceae2', stone='d8d3c6', joinery='green', ground='', head='straight', shops=[S(12.4, .9, 2.6, 'house')], open=[.7, 11.4, 14.6], tiles=[7, '3f6fae'], pipe=1, age='fresh', no=149, ac=0),
 'W4': dict(a=[-160.5, 763.3], b=[-163.7, 772.5], top=27.9, base=11.78, band=3.7, bays=even(9.74, 3), floors=[[4.55, RE, None, 'bars'], [7.2, FR, E, 'bars'], [10.4, FR, E, 'bars'], [13.85, LO, None, 'bars']],
            plaster='d9bd86', stone='c4b99f', joinery='white', shops=[S(1.62, 1.3, 2.8, 'house'), S(4.87, 1.9, 2.8, 'cafe', 'PETISCOS', 'board'), S(8.1, 1.7, 2.8, 'shutter')], flowers=[1, 2], pipe=2, age='patches', no=163, ac=1),
 'W5': dict(a=[-163.7, 772.5], b=[-167.0, 782.3], top=28.8, base=12.0, band=3.7, bays=even(10.34, 3), floors=[[4.6, RE, None, 'bars'], [7.4, FR, E, 'lace'], [10.8, FR, E, 'lace'], [14.45, LO, None, 'bars']],
            plaster='cfc0a0', stone='c2b8a2', joinery='green', shops=[S(1.72, 1.8, 2.8, 'shutter'), S(5.17, 1.3, 2.8, 'house'), S(8.6, 1.9, 2.8, 'display', 'ESCRITÓRIO', 'stone')], flowers=[1, 2], dorm=[0, 1, 2], pipe=1, age='streaks', no=171, ac=1),
 'W6': dict(a=[-167.0, 782.3], b=[-168.3, 791.9], top=28.0, base=12.25, band=3.7, bays=even(9.69, 4), floors=[[4.6, RE, None, 'bars'], [7.35, FR, 'c', 'bars'], [10.95, RE, None, 'bars'], [13.7, SG, None, 'bars']],
            plaster='e0cfc8', stone='d5cfc3', joinery='white', ground='plaster', shops=[S(1.9, 2.5, 2.8, 'shutter'), S(4.85, 1.2, 2.8, 'house'), S(7.7, 2.0, 2.8, 'shutter')], strings=[[13.2, 13.4]], tiles=[2, 'b99a98'], pipe=1, age='fresh', no=179, ac=0),
 'W7': dict(a=[-168.3, 791.9], b=[-171.1, 811.6], top=26.8, base=12.72, band=3.6, bays=even(19.9, 7), floors=[[4.4, LO, None, 'bars'], [7.15, FR, E, 'bars'], [10.45, FR, E, 'bars']],
            plaster='d98a7c', stone='d2c9b8', joinery='brown', shops=[S(1.42, 1.5, 2.8, 'house'), S(4.26, 1.9, 2.8, 'shutter'), S(7.1, 1.5, 2.8, 'shutter'), S(9.95, 1.3, 2.8, 'house'), S(12.8, 1.9, 2.8, 'display'), S(15.6, 1.9, 2.8, 'clothes', 'ROUPA', 'board'), S(18.4, 1.7, 2.8, 'clothes')], arch=.55, pipe=2, age='patches', no=181, ac=1),
 # ---- east, from the south
 'E0': dict(a=[-138.7, 729.9], b=[-136.6, 725.9], top=25.6, base=10.95, band=3.5, bays=[1.3, 3.3], floors=[[3.9, FR, E, 'bars'], [7.1, FR, E, 'bars'], [10.6, RE, None, 'bars']],
            plaster='e9e6dc', stone='d0c8b6', joinery='white', ground='plaster', shops=[S(1.3, 1.1, 2.6, 'house'), S(3.3, 1.5, 2.6, 'shutter')], deep=2.6, pipe=0, age='damp', no=110, ac=0),      # closes the slit to the simple city's 108-110, which stands 2.5 m too far south
 'E1': dict(a=[-142.9, 740.3], b=[-138.7, 729.9], top=24.2, base=11.05, band=3.5, bays=even(11.2, 4), floors=[[3.8, FR, E, 'bars'], [6.9, FR, E, 'bars'], [10.1, RE, None, 'bars']],
            plaster='e8e1cf', stone='c9c0ad', joinery='white', shops=[S(1.4, 1.8, 2.6, 'shutter'), S(4.2, 1.2, 2.7, 'house'), S(7.0, 2.0, 2.6, 'cafe', 'SNACK BAR', 'board'), S(9.8, 1.8, 2.6, 'empty')], wash=[[1, 0], [1, 2]], pipe=1, age='damp', no=114, ac=1),      # upper floors (rule)
 'E2': dict(a=[-145.2, 745.1], b=[-142.9, 740.3], top=23.2, base=11.15, band=3.2, bays=[1.35, 3.95], floors=[[3.5, FR, E, 'bars'], [6.45, FR, E, 'bars'], [9.3, RE, None, 'bars']],
            plaster='e6c488', stone='c9c0ad', joinery='white', ground='plaster', shops=[S(1.35, 1.7, 2.5, 'shutter'), S(3.95, 1.1, 2.6, 'house')], flowers=[0], wash=[[1, 1]], pipe=2, age='patches', no=122, ac=0),
 'E3': dict(a=[-149.6, 754.2], b=[-145.2, 745.1], top=19.4, base=11.25, band=2.85, bays=[1.9, 4.1, 6.6, 8.8], floors=[[3.05, RE, E, 'lace', 'shut', [1.9, 6.6]], [5.6, RE, E, 'lace', 'shut', [1.9, 6.6]], [3.55, SG, None, 'bars', 'shut', [4.1, 8.8]], [6.0, SG, None, 'bars', 'shut', [4.1, 8.8]]],
            plaster='e3d3ae', stone='c0b59d', joinery='white', ground='plaster', shops=[S(2.15, 3.3, 2.45, 'display'), S(4.75, .95, 2.45, 'house'), S(6.45, 1.2, 2.4, 'display'), S(8.2, 1.2, 2.2, 'shutter'), S(9.5, .8, 2.4, 'house')], pipe=2, age='damp', no=130, ac=0),
 'E4': dict(a=[-152.2, 759.6], b=[-149.6, 754.2], top=24.1, base=11.5, band=3.4, bays=[1.75, 4.45], floors=[[3.7, FR, E, 'bars'], [6.7, FR, E, 'bars'], [9.75, RE, None, 'bars']],
            plaster='f2dfa6', stone='c9bfa8', joinery='white', ground='plaster', shops=[S(1.95, 1.9, 2.6, 'display', 'RETROSARIA', 'board'), S(4.55, 1.2, 2.6, 'house')], corner=[True, False], deep=5.8, dorm=[], pipe=0, age='patches', no=134, ac=1),
 'E4n': dict(a=[-140.1, 767.1], b=[-152.2, 759.6], top=24.1, base=11.5, band=3.4, bays=even(14.24, 5), floors=[[3.95, LO, None, 'bars'], [6.7, RE, None, 'bars', None, [1.42, 4.27, 7.12, [9.97, FR], 12.2]], [9.75, RE, None, 'bars']],
            plaster='f2dfa6', stone='c9bfa8', joinery='white', ground='plaster', shops=[S(10.3, 1.05, 2.3, 'house'), S(8.1, .9, 2.2, 'house')], corner=[False, True], deep=5.6, lane=True, pipe=0, age='patches', no=66, ac=0),
 'E5': dict(a=[-156.9, 767.8], b=[-154.2, 762.3], top=23.1, base=11.62, band=3.02, bays=[.95, 3.2], floors=[[3.2, FR, None, 'lace', None, [3.2]], [6.15, FR, E, 'bars'], [9.05, SG, None, 'bars']],
            plaster='e3c0a4', stone='c8bda8', joinery='white', ground='plaster', shops=[], open=[.3, 6.13, 14.6], corner=[False, True], deep=7, pipe=0, age='patches', no=140, ac=0),
 'E5s': dict(a=[-154.2, 762.3], b=[-146.92, 766.81], top=23.1, base=11.62, band=3.02, bays=[1.9, 4.6, 7.2], floors=[[3.9, LO, None, 'bars', None, [1.9, 4.6, 7.2]], [6.6, RE, None, 'bars'], [9.05, SG, None, 'bars']],
            plaster='e3c0a4', stone='c8bda8', joinery='white', ground='plaster', shops=[S(3.4, .95, 2.2, 'house')], corner=[True, False], deep=5, lane=True, pipe=0, age='patches', no=35, ac=0),
 'E5t': dict(a=[-146.92, 766.81], b=[-142.16, 769.85], top=23.1, base=12.35, band=2.9, bays=[1.4, 4.2], floors=[[3.3, FR, E, 'bars'], [6.2, RE, None, 'bars'], [8.4, SG, None, 'bars']],
            plaster='e6e2da', stone='cfc8ba', joinery='white', ground='plaster', shops=[S(1.4, .95, 2.2, 'house')], deep=4, lane=True, pipe=1, age='fresh', no=33, ac=0),      # the white house of photo 10; closes the lane's north side
 'E6': dict(a=[-161.3, 781.4], b=[-156.9, 767.8], top=26.2, base=11.88, band=3.9, bays=even(14.29, 5), floors=[[4.2, FR, E, 'bars'], [7.5, FR, E, 'bars'], [11.2, RE, None, 'bars']],
            plaster='ebe3d0', stone='cfc6b2', joinery='brown', shops=[S(1.43, 1.9, 2.9, 'shutter'), S(4.29, 1.3, 3.0, 'house'), S(7.15, 2.0, 2.9, 'souvenir', 'AZULEJOS', 'board'), S(10.0, 2.0, 2.9, 'cafe', 'ADEGA', 'board'), S(12.86, 1.8, 2.9, 'shutter')], dorm=[1, 3], tiles=[1, '7a4a2c'], pipe=2, age='fresh', no=146, ac=1),
 'E7': dict(a=[-162.3, 788.6], b=[-161.3, 781.4], top=25.4, base=12.08, band=3.6, bays=even(7.27, 3), floors=[[3.95, FR, 'c', 'bars'], [7.0, FR, E, 'bars'], [10.2, RE, None, 'bars']],
            plaster='cdd6da', stone='cfc8ba', joinery='white', ground='plaster', shops=[S(1.21, 1.6, 2.7, 'shutter'), S(3.63, 1.2, 2.8, 'house'), S(6.06, 1.6, 2.7, 'display')], wash=[[1, 2]], pipe=1, age='damp', no=156, ac=1),      # (rule)
 'E8': dict(a=[-165.4, 811.6], b=[-162.3, 788.6], top=25.4, base=12.65, band=3.5, bays=even(23.2, 8), floors=[[3.85, FR, E, 'bars'], [7.5, RE, None, 'bars'], [10.2, RE, None, 'bars']],
            plaster='efe3c2', stone='d0c8b6', joinery='green', shops=[S(1.45, 2.0, 2.7, 'cafe', 'PASTELARIA', 'awning', .9, 'd9cfb4'), S(4.35, 2.0, 2.7, 'cakes', None, 'awning', .9, 'd9cfb4'), S(7.25, 1.3, 2.7, 'house'), S(10.15, 1.8, 2.7, 'shutter'), S(13.05, 1.8, 2.7, 'display', 'LAVANDARIA', 'stone'), S(15.95, 1.3, 2.7, 'house'), S(18.85, 1.9, 2.7, 'shutter'), S(21.75, 1.9, 2.7, 'empty')], dorm=[1, 4, 6], pipe=2, age='streaks', no=160, ac=1),      # (rule)
}
def rows(ground):      # ground(x, y): the pavement
    out = []
    for i, (k, f) in enumerate(FRONTS.items()):
        (ax, ay), (bx, by) = f['a'], f['b']; L = ((bx - ax)**2 + (by - ay)**2)**.5; ux, uy = (bx - ax)/L, (by - ay)/L
        pts = [(ax + ux*L*t/8 + uy*.12, ay + uy*L*t/8 - ux*.12) for t in range(9)]
        g = dict(f); g.setdefault('wear', .12); g.setdefault('rail', 'iron'); g.setdefault('roof', 'tile')
        out.append(dict(id=f'jose_{k}', z=[round(float(z), 3) for z in ground(pts)], n=i*7 + 3, **g))
    return out
