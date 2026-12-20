"""Points on the three curve shapes this lab examines, in plain integers.

Three shapes matter here, because the shape is itself one of the things being
judged:

* short Weierstrass ``y^2 = x^3 + ax + b``: what the NIST curves and secp256k1
  are written as, and where the standard addition formulas have exceptional
  cases;
* Montgomery ``B y^2 = x^3 + A x^2 + x``: what Curve25519 is written as, and the
  only shape with a single-coordinate ladder this simple;
* twisted Edwards ``-x^2 + y^2 = 1 + d x^2 y^2``: what Ed25519 is written as,
  and the shape whose addition law is complete when d is a non-square.

Everything is affine and unoptimised: these functions exist to answer questions
about the curves, not to be fast. Speed would matter for an implementation and
does not matter for a verdict.
"""

from __future__ import annotations

from dataclasses import dataclass

Point = tuple[int, int] | None
"""An affine point, or None for the point at infinity."""


def weierstrass_add(p: int, a: int, left: Point, right: Point) -> Point:
    """Add two points of y^2 = x^3 + ax + b over F_p.

    The exceptional cases are handled explicitly here, which is the point of the
    exercise: the textbook formula silently fails on them.
    """
    if left is None:
        return right
    if right is None:
        return left
    x1, y1 = left
    x2, y2 = right
    if x1 == x2 and (y1 + y2) % p == 0:
        return None
    if left == right:
        if y1 == 0:
            return None
        slope = (3 * x1 * x1 + a) * pow(2 * y1, -1, p) % p
    else:
        slope = (y2 - y1) * pow(x2 - x1, -1, p) % p
    x3 = (slope * slope - x1 - x2) % p
    y3 = (slope * (x1 - x3) - y1) % p
    return (x3, y3)


def weierstrass_mul(p: int, a: int, k: int, point: Point) -> Point:
    """k * point by double-and-add."""
    result: Point = None
    addend = point
    while k:
        if k & 1:
            result = weierstrass_add(p, a, result, addend)
        addend = weierstrass_add(p, a, addend, addend)
        k >>= 1
    return result


def on_weierstrass(p: int, a: int, b: int, point: Point) -> bool:
    if point is None:
        return True
    x, y = point
    return (y * y - (x * x * x + a * x + b)) % p == 0


def montgomery_ladder_x(p: int, A: int, k: int, x1: int) -> int:
    """X-coordinate of k * P by the Montgomery ladder, given x1 = x(P).

    Written as RFC 7748 writes it, conditional swap included, with
    a24 = (A - 2) / 4, as RFC 7748 defines it. Returns 0 for the point at infinity, which is how an
    x-coordinate-only ladder represents it. Bernstein 2006 shows the ladder is
    correct for every input when A^2 - 4 is not a square; when it is a square
    the ladder has exceptional inputs, which is itself one of the checks.
    """
    a24 = (A - 2) * pow(4, -1, p) % p
    x2, z2 = 1, 0
    x3, z3 = x1 % p, 1
    swap = 0
    for t in range(k.bit_length() - 1, -1, -1):
        bit = (k >> t) & 1
        swap ^= bit
        if swap:
            x2, x3 = x3, x2
            z2, z3 = z3, z2
        swap = bit
        a = (x2 + z2) % p
        aa = a * a % p
        b = (x2 - z2) % p
        bb = b * b % p
        e = (aa - bb) % p
        c = (x3 + z3) % p
        d = (x3 - z3) % p
        da = d * a % p
        cb = c * b % p
        x3 = (da + cb) ** 2 % p
        z3 = x1 % p * (da - cb) ** 2 % p
        x2 = aa * bb % p
        z2 = e * (aa + a24 * e) % p
    if swap:
        x2, z2 = x3, z3
    if z2 % p == 0:
        return 0
    return x2 * pow(z2, -1, p) % p


def montgomery_rhs(p: int, A: int, B: int, x: int) -> int:
    return (x * x * x + A * x * x + x) * pow(B, -1, p) % p


def edwards_add(p: int, d: int, left: Point, right: Point) -> Point:
    """The twisted Edwards addition law, used here in its complete form.

    With d a non-square this law has no exceptional cases: every pair of points
    on the curve maps to a point on the curve. That is the property being
    checked, so it is used without special-casing, and the test suite feeds it
    the pairs that break the Weierstrass formulas.
    """
    if left is None:
        return right
    if right is None:
        return left
    x1, y1 = left
    x2, y2 = right
    denominator = d * x1 * x2 * y1 * y2 % p
    x3 = (x1 * y2 + x2 * y1) * pow(1 + denominator, -1, p) % p
    y3 = (y1 * y2 + x1 * x2) * pow(1 - denominator, -1, p) % p
    return (x3, y3)


def edwards_mul(p: int, d: int, k: int, point: Point) -> Point:
    result: Point = (0, 1)
    addend = point
    while k:
        if k & 1:
            result = edwards_add(p, d, result, addend)
        addend = edwards_add(p, d, addend, addend)
        k >>= 1
    return result


def on_edwards(p: int, d: int, point: Point) -> bool:
    if point is None:
        return True
    x, y = point
    return (-x * x + y * y - 1 - d * x * x * y * y) % p == 0


@dataclass(frozen=True)
class PointCheck:
    """The result of putting a base point through the checks that need arithmetic."""

    name: str
    ok: bool
    detail: str
