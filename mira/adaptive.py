"""Finite-outcome experiment selector for controlled offline replay only."""
from dataclasses import dataclass, field
from math import isfinite, log2


def entropy(p):
    return -sum(x*log2(x) for x in p if x > 0)


@dataclass(frozen=True)
class Probe:
    group: str
    counts: tuple[tuple[int, ...], ...]
    calls: int = 2
    token_cap: int = 128

    def likelihood(self):
        if (not self.group or not self.counts or len(self.counts[0]) < 2 or
                any(len(r) != len(self.counts[0]) or sum(r) == 0 or
                    any(type(x) is not int or x < 0 for x in r) for r in self.counts)
                or type(self.calls) is not int or type(self.token_cap) is not int
                or self.calls < 1 or self.token_cap < 1):
            raise ValueError("Invalid calibration or cost")
        return tuple(tuple((x+1)/(sum(r)+len(r)) for x in r) for r in self.counts)


@dataclass
class Session:
    prior: tuple[float, ...]
    calls_left: int
    tokens_left: int
    used: set[str] = field(default_factory=set)

    def _joint(self, probe):
        matrix = probe.likelihood()
        if (len(self.prior) < 2 or len(matrix) != len(self.prior) or
                any(not isfinite(p) or p < 0 for p in self.prior) or abs(sum(self.prior)-1)>1e-9):
            raise ValueError("Invalid prior")
        return [tuple(p*x for p,x in zip(self.prior,col,strict=True)) for col in zip(*matrix,strict=True)]

    def eligible(self, probe):
        return (probe.group not in self.used and probe.calls <= self.calls_left
                and probe.token_cap <= self.tokens_left)

    def choose(self, probes):
        best, gain = None, 1e-12
        for probe in probes:
            if not self.eligible(probe):
                continue
            expected = 0.
            for outcome in self._joint(probe):
                mass = sum(outcome)
                expected += mass * entropy([x/mass for x in outcome])
            score = (entropy(self.prior)-expected)/probe.token_cap
            if score > gain:
                best, gain = probe, score
        return best

    def observe(self, probe, outcome):
        if not self.eligible(probe):
            raise ValueError("Repeated group or exhausted budget")
        joint = self._joint(probe)
        if type(outcome) is not int or not 0 <= outcome < len(joint):
            raise ValueError("Unrecognized outcome")
        mass = sum(joint[outcome])
        self.prior = tuple(x/mass for x in joint[outcome])
        self.calls_left -= probe.calls
        self.tokens_left -= probe.token_cap
        self.used.add(probe.group)
        return self.prior
