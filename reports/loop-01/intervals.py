"""Paired score, Student and Clopper-Pearson intervals from the analysis readers."""
import math
Z95 = 1.959963984540054
SIDE = 1/120
def tango(b, c, n, z=Z95):
    """Tango 1998 score interval for (b - c)/n; b = arm1 only right, c = arm2 only right."""
    def score(delta):
        w = -b - c + (2 * n - b + c) * delta
        q = (math.sqrt(max(w * w + 8 * n * c * delta * (1 - delta), 0.0)) - w) / (4 * n)
        var = n * (2 * q + delta * (1 - delta))
        num = b - c - n * delta
        if var <= 0:
            return math.copysign(math.inf, num) if num else 0.0
        return num / math.sqrt(var)

    def solve(lo, hi, target):
        for _ in range(200):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if score(mid) > target else (lo, mid)
        return (lo + hi) / 2
    d = (b - c) / n
    return (-1.0 if score(-1.0) <= z else solve(-1.0, d, z)), (1.0 if score(1.0) >= -z else solve(d, 1.0, -z))
def _betacf(a, b, x):
    """Continued fraction for the regularized incomplete beta (Lentz)."""
    tiny, c, d = 1e-300, 1.0, 1 - (a + b) * x / (a + 1)
    d = 1 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 400):
        for num in (m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m)), -(a + m) * (a + b + m) * x / ((a + 2 * m) * (a + 2 * m + 1))):
            d = 1 + num * d
            d = 1 / (d if abs(d) > tiny else tiny)
            c = 1 + num / c
            c = c if abs(c) > tiny else tiny
            h *= d * c
        if abs(d * c - 1) < 1e-15:
            break
    return h

def t_cdf(t, df):
    x = df / (df + t * t)
    lb = math.lgamma(df / 2 + 0.5) - math.lgamma(df / 2) - math.lgamma(0.5) + df / 2 * math.log(x) + 0.5 * math.log(1 - x) if x < 1 else None
    if lb is None:
        return 0.5
    ib = math.exp(lb) * _betacf(df / 2, 0.5, x) / (df / 2)          # I_x(df/2, 1/2)
    return 1 - ib / 2 if t > 0 else ib / 2

def t_quantile(p, df):
    lo, hi = 0.0, 100.0
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if t_cdf(mid, df) < p else (lo, mid)
    return (lo + hi) / 2
def _log_pmf(j, s, p):
    if p <= 0:
        return 0.0 if j == 0 else -math.inf
    if p >= 1:
        return 0.0 if j == s else -math.inf
    return math.lgamma(s + 1) - math.lgamma(j + 1) - math.lgamma(s - j + 1) + j * math.log(p) + (s - j) * math.log(1 - p)

def cdf(L, s, p):
    return sum(math.exp(_log_pmf(j, s, p)) for j in range(0, L + 1))

def clopper(L, s, side=float(SIDE)):
    """The Clopper-Pearson interval on L/s at 1 - 2 side (98.33%), by bisection on the binomial tails."""
    def solve(fn):
        lo, hi = 0.0, 1.0
        for _ in range(200):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if fn(mid) else (lo, mid)
        return (lo + hi) / 2
    low = 0.0 if L == 0 else solve(lambda p: 1 - cdf(L - 1, s, p) < side)          # P(X >= L; p) = side
    high = 1.0 if L == s else solve(lambda p: cdf(L, s, p) > side)                  # P(X <= L; p) = side
    return low, high
