"""Recompute the finite certificates using only rational arithmetic."""

from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations, pairwise, product
from math import ceil

ZERO, ONE = F(0), F(1)
GRID = (ZERO, F(1, 4), F(1, 2))


@dataclass(frozen=True)
class Prior:
    """Knots (value, survival probability), affine between consecutive knots."""

    knots: tuple

    def survival(self, value):
        for (lo, left), (hi, right) in pairwise(self.knots):
            if lo <= value <= hi:
                return left + (right - left) * (value - lo) / (hi - lo)
        raise ValueError(value)

    def quantile(self, rank):
        if rank == 0:
            return ZERO
        for (lo, left), (hi, right) in pairwise(self.knots):
            if left > right and right <= 1 - rank <= left:
                return lo + (hi - lo) * (left - 1 + rank) / (left - right)
        raise ValueError(rank)

    def monopoly(self):
        candidates = {x for x, _ in self.knots}
        for (lo, left), (hi, right) in pairwise(self.knots):
            slope = (right - left) / (hi - lo)
            if slope < 0:
                vertex = (lo - left / slope) / 2
                if lo <= vertex <= hi:
                    candidates.add(vertex)
        return max(x * self.survival(x) for x in candidates)

    def integrate_line(self, lo, hi, slope, intercept):
        """Integrate an affine payoff against the piecewise constant density."""
        assert ZERO <= lo <= hi <= ONE
        total = ZERO
        for (a, left), (b, right) in pairwise(self.knots):
            start, end = max(a, lo), min(b, hi)
            if start < end:
                mass = (end - start) * (left - right) / (b - a)
                total += mass * (slope * (start + end) / 2 + intercept)
        return total


UNIFORM = Prior(((ZERO, ONE), (ONE, ZERO)))
BINARY = Prior(((ZERO, ONE), (F(1, 8), ONE), (F(1, 6), F(2, 3)),
                (F(1, 3), F(1, 3)), (ONE, ZERO)))


@dataclass(frozen=True)
class Outcome:
    utility: F
    revenue: F
    cost: F


def evaluate(prior, bids, wins, cuts):
    """Value, payment and unconditional bid for a threshold policy."""
    intervals = pairwise((ZERO, *cuts, ONE))
    utility = revenue = cost = ZERO
    for bid, win, (lo, hi) in zip(bids, wins, intervals, strict=True):
        mass = prior.survival(lo) - prior.survival(hi)
        utility += prior.integrate_line(lo, hi, win, -win * bid)
        revenue += win * bid * mass
        cost += bid * mass
    return Outcome(utility, revenue, cost)


def envelope(prior, bids, wins, multiplier=ZERO):
    """Integrate the best payoff net of a multiplier on unconditional bids."""
    lines = [(win, -bid * (win + multiplier))
             for bid, win in zip(bids, wins, strict=True)]
    cuts = {ZERO, ONE}
    for (p, a), (q, b) in combinations(lines, 2):
        if p != q:
            x = (b - a) / (p - q)
            if ZERO < x < ONE:
                cuts.add(x)
    total = ZERO
    for lo, hi in pairwise(sorted(cuts)):
        mid = (lo + hi) / 2
        p, a = max(lines, key=lambda line: line[0] * mid + line[1])
        assert all(p*x + a >= q*x + b for q, b in lines for x in (lo, hi))
        total += prior.integrate_line(lo, hi, p, a)
    return total


def separations():
    bid = F(9, 32)
    bids = (ZERO, bid)
    high = evaluate(BINARY, bids, (ZERO, ONE), [ZERO])
    low = evaluate(BINARY, bids, (ONE, ONE), [ONE])
    static = envelope(BINARY, bids, (F(1, 2), ONE))
    played = (high.utility + low.utility) / 2
    revenue = (high.revenue + low.revenue) / 2
    monopoly = BINARY.monopoly()
    regret, excess = static - played, revenue - monopoly
    assert (regret, excess) == (-F(77, 6144), F(1, 64))
    print(f"Two bids, two rounds | static={static} utility={played} regret/T={regret} "
          f"revenue/T={revenue} excess/T={excess}")
    commitment = bid * BINARY.survival(bid)
    swap = (envelope(BINARY, bids, (ZERO, ONE)) +
            envelope(BINARY, bids, (ONE, ONE))) / 2 - played
    # The high rule puts all mass on b, the zero rule puts all mass on 0.
    gradients = [(ZERO, BINARY.quantile(ZERO) - bid)] * 2
    linear = (max(map(sum, zip(*gradients))) - gradients[0][1] - gradients[1][0]) / 2
    assert commitment == F(63, 512) < monopoly == F(1, 8) < revenue
    assert (swap, linear) == (F(179, 6144), F(9, 64))
    print(f"Two-bid benchmarks | Stackelberg={commitment} Myerson={monopoly} "
          f"swap/T={swap} linearized/T={linear}")

    high = evaluate(UNIFORM, GRID, (ZERO, ZERO, ONE), [F(1, 2), F(1, 2)])
    low = evaluate(UNIFORM, GRID, (ZERO, ONE, ONE), [F(1, 4), F(2, 3)])
    static = envelope(UNIFORM, GRID, (ZERO, F(1, 2), ONE))
    played = (high.utility + low.utility) / 2
    revenue = (high.revenue + low.revenue) / 2
    regret, excess = static - played, revenue - UNIFORM.monopoly()
    assert (high.utility, high.revenue) == (F(1, 8), F(1, 4))
    assert (low.utility, low.revenue) == (F(19, 96), F(13, 48))
    assert (regret, excess) == (-F(1, 192), F(1, 96))
    print(f"Three bids, no overbidding | static={static} utility={played} "
          f"regret/T={regret} revenue/T={revenue} excess/T={excess}")


def frontiers():
    wins = (ZERO, F(1, 3), ONE)
    static = envelope(UNIFORM, GRID, wins)
    for multiplier in (ZERO, F(1, 18), F(1, 9)):
        lo = F(1, 4) + 3 * multiplier / 4
        hi = F(5, 8) + 3 * multiplier / 8
        rule = evaluate(UNIFORM, GRID, wins, [lo, hi])
        assert rule.cost == F(9, 32) * (1 - multiplier)
        assert rule.utility == envelope(UNIFORM, GRID, wins, multiplier) + multiplier * rule.cost
        assert static - rule.utility == F(16, 9) * (F(9, 32) - rule.cost)**2
    regret = static - rule.utility
    assert rule.cost == UNIFORM.monopoly() and regret == F(1, 576)
    print(f"Individual-round cap | dual={multiplier} cuts={lo},{hi} cap={rule.cost} "
          f"utility={rule.utility} optimum={static} regret/T={regret}")
    # Both sides are quadratic in the sale probability.
    for prob in (ZERO, F(1, 2), ONE):
        rule = evaluate(UNIFORM, (ZERO, F(1, 2)), (ZERO, ONE), [1-prob])
        assert F(1, 8) - rule.utility == 2 * (rule.revenue - UNIFORM.monopoly())**2
    print("Constant reserve 1/2 | exact minimum regret/T at revenue x: 2*(x-1/4)^2")


@dataclass(frozen=True)
class Bands:
    samples: tuple  # sorted
    error: F

    def inverse(self, rank):
        if rank == 0:
            return ZERO
        return self.samples[ceil(rank * len(self.samples)) - 1]

    def lower(self, rank):
        return self.inverse(max(ZERO, rank - self.error))

    def upper(self, rank):
        return ONE if rank + self.error > 1 else self.inverse(rank + self.error)

    def lower_area(self, start):
        """Lengths of the empirical rank intervals after the right shift."""
        n = len(self.samples)
        area = ZERO
        for j, sample in enumerate(self.samples):
            lo = max(start, self.error + F(j, n))
            hi = min(ONE, self.error + F(j+1, n))
            area += sample * max(ZERO, hi - lo)
        return area

    def gradient(self, q, i):
        price = self.lower(sum(q[:i], ZERO))
        return tuple(price - bid if j >= i else ZERO for j, bid in enumerate(GRID))


def dot(x, y):
    return sum((a*b for a, b in zip(x, y, strict=True)), ZERO)


def midrank_band(prior, n):
    samples = tuple(prior.quantile(F(2*j+1, 2*n)) for j in range(n))
    band = Bands(samples, F(1, 2*n))
    for j, value in enumerate(samples):
        rank = 1 - prior.survival(value)
        assert max(rank - F(j, n), F(j+1, n) - rank) <= band.error
    return band


def rank_checks():
    n = 8
    simplex = [(F(j, n), F(k, n), F(n-j-k, n))
               for j in range(n+1) for k in range(n-j+1)]
    checks = 0
    for prior in (UNIFORM, BINARY):
        band = midrank_band(prior, n)
        for i, reserve in enumerate(GRID):
            wins = tuple(int(b >= reserve) for b in GRID)
            model = {}
            for q in simplex:
                rank = sum(q[:i], ZERO)
                cost = dot(q[i:], GRID[i:])
                model[q] = band.lower_area(rank) - cost
            for q in simplex:
                ranks = (q[0], q[0] + q[1])
                upper = [band.upper(u) for u in ranks]
                clipped = [max(b, x) for b, x in zip(GRID[1:], upper, strict=True)]
                for u, x in zip(ranks, upper, strict=True):
                    assert u <= 1 - prior.survival(x) <= u + 2*band.error
                    assert prior.quantile(max(ZERO, u-2*band.error)) <= band.lower(u) <= prior.quantile(u)
                nominal = evaluate(prior, GRID, wins, [prior.quantile(u) for u in ranks])
                actual = evaluate(prior, GRID, wins, clipped)
                gradient = band.gradient(q, i)
                rank = sum(q[:i], ZERO)
                earned = dot(q, gradient)
                assert actual.revenue <= nominal.revenue
                assert nominal.revenue + earned == (1-rank) * band.lower(rank) <= prior.monopoly()
                assert model[q] <= nominal.utility <= model[q] + 2*band.error
                assert actual.utility >= nominal.utility - 2*band.error
                for x in simplex:
                    linear_gain = dot(x, gradient) - earned
                    assert model[x] - model[q] <= linear_gain
                    checks += 1
    print(f"Rank bands | priors=2 sample_size={n} simplex_points={len(simplex)} "
          f"reserve/comparator/iterate checks={checks}")


def wealth_and_waiting():
    eta, seed, depth = F(1, 2), F(1, 8), 5
    band = midrank_band(UNIFORM, 8)
    for path in product(range(len(GRID)), repeat=depth):
        weights = [ONE] + [eta * seed / (len(GRID)-1)] * (len(GRID)-1)
        gain = ZERO
        for i in path:
            total = sum(weights)
            q = [w / total for w in weights]
            g = band.gradient(q, i)
            earned = dot(q, g)
            weights = [w * (1 + eta*y) for w, y in zip(weights, g, strict=True)]
            gain += earned
            assert weights[0] == ONE and min(weights) > ZERO
            assert sum(weights) == total * (1 + eta*earned) and gain >= -seed
    print(f"Prod wealth | reserve paths={len(GRID)**depth} depth={depth} all prefixes checked")
    checks = 0
    for horizon in range(1, 13):
        for k in (1, 2, 8):
            r, delta = F(1, horizon), F(1, 2*k*horizon)
            for prob in (ZERO, F(1, 13), F(1, 2), ONE):
                monopoly = r * prob
                for prefix in range(1, horizon+1):
                    wait = sum((1-prob)**j for j in range(prefix))
                    active = 1 - (1-prob)**(prefix-1)
                    assert prob * wait == 1 - (1-prob)**prefix
                    assert r*active/2 + delta*prefix*k*monopoly <= monopoly*wait
                    checks += 1
    print(f"Startup funding | exact stopped-prefix inequalities={checks}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so that all certificate assertions execute.")
    separations()
    frontiers()
    rank_checks()
    wealth_and_waiting()
    print("All exact certificates passed.")
