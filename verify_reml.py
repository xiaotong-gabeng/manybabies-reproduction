"""Optional independent cross-check by direct restricted likelihood minimization."""
import argparse
import math
from scipy.optimize import minimize_scalar
from analysis import aggregate, participants, pool, source


def verify(cells):
    def objective(tau2):
        v = [c['variance']+tau2 for c in cells]
        y = [c['effect'] for c in cells]
        total = sum(1/a for a in v)
        mu = sum(b/a for a, b in zip(v, y))/total
        return sum(math.log(a)+(b-mu)**2/a for a, b in zip(v, y))+math.log(total)

    result = minimize_scalar(objective, bounds=(0, 1), method='bounded', options={'xatol': 1e-12})
    estimate = pool(cells)
    if not result.success or abs(estimate['tau2']-result.x) > 1e-7:
        raise ArithmeticError('REML solutions disagree')
    if any(objective(estimate['tau2']) > objective(i/1000) + 1e-8 for i in range(101)):
        raise ArithmeticError('Found a better point in the grid')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--input')
    people, _ = participants(source(parser.parse_args().input))
    groups = aggregate(people)
    verify(groups)
    verify(aggregate(people, True))
    labs = {c['lab'] for c in groups}
    for lab in labs:
        verify([c for c in groups if c['lab'] != lab])
    print(f'Validated {len(labs)+2} REML fits against direct optimization.')
