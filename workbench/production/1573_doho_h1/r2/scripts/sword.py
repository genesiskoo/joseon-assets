"""도호 G 원화용 검과 칼집. 손바닥 중심에 기준축을 잡아 장식을 함께 배치한다."""

from math import sin, cos, pi, tau

import numpy as np


def _unit(v):
    return np.asarray(v, dtype=float) / np.linalg.norm(v)


def _surface(m, rows, mat, wrap=False, flip=False):
    # 원화 좌표에서 Blender 좌표로 옮길 때 축의 손잡이가 바뀐다.
    # Workshop.tube는 단면을 직접 뒤집으므로 여기서는 직접 그린 면만 바꾼다.
    m.grid(rows, mat, wrap=wrap, flip=not flip)


class _Axis:
    """거리 a는 자루 방향, b는 화면 아래쪽 단면, c는 관객 쪽 단면이다."""

    def __init__(self, point, direction, across=None):
        self.p = np.asarray(point, dtype=float)
        self.d = _unit(direction)
        if across is None:
            across = np.cross((0, 0, 1), self.d)
        self.v = _unit(np.cross(self.d, across))
        self.u = np.cross(self.v, self.d)

    def __call__(self, a, b=0, c=0):
        return self.p + a * self.d + b * self.u + c * self.v

    def polar(self, a, angle, width, depth=None):
        return self(a, width * sin(angle), (width if depth is None else depth) * cos(angle))


def _turn(m, axis, at, profile, n=16):
    """금속 테두리의 단면을 회전한다. 각 행의 재질이 그 다음 행까지 이어진다."""
    previous = None
    for a, width, depth, material in profile:
        row = [axis.polar(at + a, tau * j / n, width, depth) for j in range(n)]
        if previous is not None:
            _surface(m, [previous, row], last_material, wrap=True)
        previous, last_material = row, material


def _gem(m, p, u, v, normal, a, b, high, mat):
    """넓은 능선이 빛을 받는 마름모꼴 금속 조각."""
    _surface(m, [[p - u * a, p + v * b + high * normal],
                 [p - v * b + high * normal, p + u * a]], mat)


def _flower(m, p, u, v, normal, radius, petals):
    # 바깥 꽃잎은 놋쇠, 접힌 속잎은 옅은 금색. 각 잎을 네 개의 작은 면으로 나눈다.
    for i in range(petals):
        t = tau * i / petals
        outward = u * cos(t) + v * sin(t)
        tangent = -u * sin(t) + v * cos(t)
        for layer in range(2):
            base = p + normal * radius * (.02 + .055 * layer)
            length = radius * (1 - .12 * layer)
            breadth = length * (.77 - .31 * layer) * sin(pi / petals)
            rows = []
            for d, w, h in [(.12, .10, .02), (.54, .97, .082),
                            (.80, 1, .067), (1, .16, .02)]:
                c = base + d * outward * length
                rows.append([c - tangent * breadth * w, c + normal * length * h,
                             c + tangent * breadth * w])
            _surface(m, rows, 'gold' if layer else 'brass')
    _gem(m, p + normal * radius * .15, u, v, normal,
         radius * .25, radius * .25, radius * .12, 'gold')


def _pommel(m, shaft, at):
    # G의 꽃새김 원판은 검자루의 축 끝을 감싸고, 그 앞뒷면이 손의 양옆을 향한다.
    coin = _Axis(shaft(at), .40 * shaft.v + np.array((0, 0, .60)), shaft.u)
    _turn(m, coin, 0, [
        (-8, .35, .35, 'coal'), (-8, 10.2, 10.2, 'brass'),
        (-9.1, 11, 11, 'gold'), (-9, 12, 12, 'brass'),
        (-8, 13.1, 13.1, 'ink'), (-7, 14.3, 14.3, 'brass'),
        (-5, 15.2, 15.2, 'leather'), (5, 15.2, 15.2, 'brass'),
        (7, 14.3, 14.3, 'ink'), (8, 13.1, 13.1, 'brass'),
        (9, 12, 12, 'gold'), (9.1, 11, 11, 'brass'),
        (8, 10.2, 10.2, 'coal'), (8, .35, .35, None)
    ], 20)
    m.tube([coin(-8.6), coin(8.6)], .66, 'brass', n=6, caps=True, ref=coin.v)
    for side in (-1, 1):
        normal = coin.d * side
        center = coin(8.12 * side)
        _flower(m, center, coin.u, coin.v * side, normal, 8.8, 6)
        for k in range(6):
            a = tau * (k + .5) / 6
            _gem(m, coin.polar(8.22 * side, a, 9.2),
                 coin.u, coin.v * side, normal, .8, .8, .4, 'gold')
    m.tube([shaft(at - 18.8), shaft(at - 17), shaft(at - 14.4)],
           [1.8, 3.15, 3.4], 'gold', n=8, caps=True, ref=shaft.v)


def _grip(m, axis, start, finish):
    # 감은 끈이 오른손의 마디를 뚫지 않게 손바닥 안에서는 자루를 조금 가늘게 만든다.
    def radius(x):
        return 8.7 + min(1, max(0, (abs(x) - 27) / 11)) * 1.25

    xs = [start - 6, start, -71, -38, -27, 27, 38, finish + 6]
    m.tube([axis(a) for a in xs], [(radius(a), radius(a) * .94) for a in xs],
           'coal', n=14, ref=axis.v)
    turns = 10
    for sign in (-1, 1):
        rows = []
        for j in range(10 * turns + 1):
            t = j / (10 * turns)
            a = start + t * (finish - start)
            theta = sign * tau * t
            r = radius(a) + .45 + .19 * sign * cos(2 * theta)
            row = [axis.polar(a + w * sign, theta, r + lift, r * .94 + lift)
                   for w, lift in [(-2.5, 0), (0, .34), (2.5, 0)]]
            rows.append(row)
        _surface(m, rows, 'leather' if sign > 0 else 'black', flip=True)
    for i in range(turns):
        a = start + (i + .5) * (finish - start) / turns
        if abs(a) < 34:
            continue
        for sign in (-1, 1):
            p = axis(a, 0, sign * (.94 * radius(a) + .35))
            _gem(m, p, axis.d, sign * axis.u, sign * axis.v, 4.6, 4.3, .45, 'brass')
            _gem(m, p + sign * axis.v * .44, axis.d, sign * axis.u, sign * axis.v,
                 3.9, 3.65, 1.15, 'gold')
    for a in (start, finish):
        _turn(m, axis, a, [
            (-2.5, 10.7, 10.1, 'ink'), (-1.7, 11.0, 10.6, 'brass'),
            (-.8, 11.2, 10.8, 'ink'), (1.6, 11.2, 10.8, 'leather'),
            (2.5, 10.7, 10.1, None)
        ], 12)


def _guard(m, axis, at):
    # 두 줄의 얇은 유기 테와 안쪽의 반쯤 묻힌 꽃못.
    _turn(m, axis, at, [
        (-9, 9, 9, 'brass'), (-8, 12.0, 12.0, 'gold'),
        (-6.5, 13.3, 13.3, 'brass'), (-3.4, 14, 14, 'leather'),
        (-3.2, 21, 21, 'brass'), (-4, 22.2, 22.2, 'gold'),
        (-4, 23.5, 23.5, 'brass'), (-3.5, 24.6, 24.6, 'ink'),
        (-2.4, 25.8, 25.8, 'brass'), (2.4, 25.8, 25.8, 'ink'),
        (3.5, 24.6, 24.6, 'brass'), (4, 23.5, 23.5, 'gold'),
        (4, 22.2, 22.2, 'brass'), (3.2, 21, 21, 'leather'),
        (3.4, 14, 14, 'brass'), (6, 12.5, 10.3, None)
    ], 24)
    for side in (-1, 1):
        for i in range(14):
            angle = tau * i / 14
            radial = axis.u * sin(angle) + axis.v * cos(angle)
            tang = (axis.v * sin(angle) - axis.u * cos(angle)) * side
            p = axis.polar(at + side * 3.58, angle, 17.5)
            _gem(m, p, radial, tang, axis.d * side, 2.4, 1.4, .72,
                 'gold' if i % 2 else 'brass')
    # 둥근 코등이에서 칼날의 폭으로 줄어드는 목 부분.
    _turn(m, axis, at, [
        (5, 13.3, 11.8, 'brass'), (7, 13, 10.1, 'ink'),
        (8, 12.8, 9.6, 'gold'), (9, 12.8, 9.6, 'brass'),
        (17, 11.9, 6.2, 'gold'), (18.5, 12.4, 6.4, 'brass'),
        (21, 12.0, 5.1, 'iron'), (21, 8.5, 2.1, None),
    ], 16)
    for i in (10.6, 13.1, 15.6):
        u = 12.9 - (i - 9) * .105
        v = 9.8 - (i - 9) * .425
        _turn(m, axis, at + i, [(-.45, u, v + .2, 'gold'), (.45, u, v, None)], 12)


def _blade(m, axis, first, end):
    # 날, 맺힌 빛, 중앙 능선이 별개의 면이다. 끝까지 실제 두께를 남긴다.
    sections = [(0, 11.2, 2.85, 0), (.07, 11.0, 2.70, .2),
                (.32, 10.3, 2.50, .5), (.58, 9.9, 2.25, .6),
                (.80, 9.35, 2.0, .3), (.909, 8.75, 1.75, 0),
                (.948, 6.9, 1.42, -.65), (.982, 3.5, .9, -1.8),
                (1, .16, .13, -2.7)]
    stations = [(first + f * (end - first), w, r, lift) for f, w, r, lift in sections]
    perimeter = [(-1, .075, 'edge'), (-.90, .31, 'steel'), (-.032, 1, 'edge'),
                 (.028, 1, 'steel'), (.79, .38, 'edge'), (1, .045, 'iron'),
                 (1, -.045, 'edge'), (.79, -.38, 'steel'), (0, -1, 'steel'),
                 (-.90, -.31, 'edge'), (-1, -.075, 'iron')]
    for j, (b, c, mat) in enumerate(perimeter):
        b1, c1, _ = perimeter[(j + 1) % len(perimeter)]
        rows = [[axis(a, lift + w * b, depth * c),
                 axis(a, lift + w * b1, depth * c1)] for a, w, depth, lift in stations]
        _surface(m, rows, mat)


def _sword(m):
    axis = _Axis((-233, 309, 108), (1, -.20, -.74))
    guard = (-175 - axis.p[0]) / axis.d[0]
    cap = (-342 - axis.p[0]) / axis.d[0]
    end = (320 - axis.p[0]) / axis.d[0]
    _grip(m, axis, cap + 13, guard - 10)
    _guard(m, axis, guard)
    _pommel(m, axis, cap)
    _blade(m, axis, guard + 17, end)


def _scabbard(m):
    axis = _Axis((111, 618, 103), (.54, 1, .31))
    # 칼집 입구가 손아귀보다 26만큼 위에 있다. 금구를 뺀 몸은 아래로 갈수록 가늘다.
    def width(a):
        return 15.75 - a * .0058

    def depth(a):
        return 10.0 - a * .003

    xs = [-25, 28, 94, 158, 205, 275, 415, 525, 537]
    m.tube([axis(x) for x in xs], [(width(x), depth(x)) for x in xs],
           'coal', n=16, ref=axis.v)
    # 가죽 접합선 두 줄. 갈색 실이 측면을 따라 바짝 붙는다.
    for sign in (-1, 1):
        rows = [[axis.polar(a, angle * sign, width(a) + .18, depth(a) + .18)
                 for angle in (1.27, 1.33)] for a in xs[1:-1]]
        _surface(m, rows, 'leather', flip=sign < 0)
    _turn(m, axis, -26, [
        (5, 12.4, 4.2, 'ink'), (0, 12.8, 4.6, 'gold'),
        (0, 16.9, 10.5, 'brass'), (1.4, 17.9, 11.9, 'iron'),
        (3.3, 17.9, 11.9, 'gold'), (4.4, 17.9, 11.9, 'brass'),
        (12, 17, 11, 'ink'), (13, 17, 11, 'gold'),
        (14.5, 17.2, 11, 'brass'), (15.6, 15.5, 9.75, None)
    ])
    # 칼집 안쪽은 칠한 짙은 나무색으로 닫아 속이 비치는 것을 막는다.
    m.tube([axis(-21.1), axis(-20.1)], [(13.2, 5.2), (13.1, 4.9)],
           'ink', n=12, caps=True, ref=axis.v)
    for at in (87, 270):
        r, h = width(at), depth(at)
        _turn(m, axis, at, [
            (-10, r-.35, h-.3, 'ink'), (-9, r+1.5, h+1.4, 'gold'),
            (-7.8, r+1.7, h+1.5, 'leather'), (-6, r+1.2, h+1, 'brass'),
            (6, r+1.2, h+1, 'leather'), (7.8, r+1.7, h+1.5, 'gold'),
            (9, r+1.5, h+1.4, 'ink'), (10, r-.35, h-.3, None)
        ])
        for side in (-1, 1):
            p = axis(at, 0, side * (h + 1.25))
            normal = axis.v * side
            _gem(m, p, axis.d, axis.u * side, normal, 5.7, 6.7, .66, 'ink')
            _gem(m, p + normal * .57, axis.d, axis.u * side, normal, 4.6, 5.0, .65, 'gold')
            _gem(m, p + normal * 1.06, axis.d, axis.u * side, normal, 2.9, 2.7, .73, 'brass')
    # 위아래 금구 사이의 자주색 끈은 두 번 수평으로 감은 뒤 비스듬히 교차한다.
    for sign in (-1, 1):
        pts = []
        for j in range(23):
            t = j / 22
            a = 151 + 32 * t + 1.2 * sin(t * tau)
            theta = sign * (t * tau * 1.5 - .35)
            lift = 1.0 + .7 * sign * cos(theta * 2)
            pts.append(axis.polar(a, theta, width(a) + lift, depth(a) + lift))
        m.tube(pts, 1.16, 'cord', n=5, caps=True, ref=axis.d)
    for a0, angle in ((151, -.35), (183, .35)):
        pts = [axis.polar(a0 + j * .08, angle + tau * j / 15,
                          width(a0) + 1.1, depth(a0) + 1.1) for j in range(17)]
        m.tube(pts, 1.24, 'red', n=5, caps=True, ref=axis.d)
    # 검은 칠 위의 국화와 금실. 긴 금줄은 작은 마름모로 끊어 자개처럼 빛을 받는다.
    for at in (50, 311):
        p = axis(at, 0, depth(at) + .27)
        _flower(m, p, axis.d, axis.u, axis.v, 5.8, 4)
        for step in (-1, 1):
            q = axis(at + step * 10, 0, depth(at + step * 10) + .22)
            _gem(m, q, axis.d, axis.u, axis.v, 5.8, 1.55, .86, 'gold')
    for at in (111, 120, 127, 136, 242, 249, 427, 435, 451):
        _gem(m, axis(at, 0, depth(at) + .13), axis.d, axis.u, axis.v,
             2.5, .97, .62, 'brass' if at % 2 else 'gold')
    _turn(m, axis, 510, [
        (0, 12.3, 8, 'brass'), (1, 14, 9.4, 'gold'),
        (2.5, 14.2, 9.5, 'ink'), (5, 13.75, 9, 'brass'),
        (24, 13.3, 9.05, 'gold'), (25.3, 13.6, 9.4, 'ink'),
        (26.6, 13.7, 9.35, 'brass'), (30, 13, 8.8, 'brass'),
        (32, 11.5, 8, 'gold'), (34, 7.2, 5.5, 'brass'), (34, .2, .2, None)
    ])
    m.tube([axis(543.5), axis(544.12)], .65, 'brass', n=6, caps=True, ref=axis.v)
    _flower(m, axis(525, 0, 9.32), axis.d, axis.u, axis.v, 7.35, 6)


def weapons(m):
    """G 원화와 같은 오른손 검, 왼손 칼집을 독립된 두 그룹에 만든다."""
    m.group('Sword')
    _sword(m)
    m.group('Scabbard')
    _scabbard(m)
