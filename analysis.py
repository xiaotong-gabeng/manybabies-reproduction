"""Reconstruct the ManyBabies 1 intercept-only meta-analysis with Python 3.11+."""
import argparse
import csv
import hashlib
import io
import json
import math
import statistics as stats
import urllib.request
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / 'docs'
REVISION = 'dc3eb5b3578057096d337203635c0759d2fc04b6'
URL = ('https://raw.githubusercontent.com/manybabies/mb1-analysis-public/'
       + REVISION + '/processed_data/03_data_diff_main.csv')
SHA256 = 'b6ed90d1ee3aa3c4d36f1c1c09aa56fe5733e12b46a73cd10dca239112a9592c'
Z95 = stats.NormalDist().inv_cdf(.975)


def source(path=None):
    if path:
        raw = Path(path).read_bytes()
    else:
        request = urllib.request.Request(URL, headers={'User-Agent': 'MB1-reproduction/1.0'})
        with urllib.request.urlopen(request, timeout=90) as response:
            raw = response.read()
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError('Source checksum mismatch. Review the data version.')
    # Non-UTF-8 bytes occur in unused text fields. Preserve byte identity.
    return csv.DictReader(io.StringIO(raw.decode('latin1'), newline=''))


def participants(rows):
    people = defaultdict(lambda: defaultdict(list))
    seen = set()
    count = 0
    for row in rows:
        count += 1
        key = tuple(row[k] for k in ('lab', 'age_group', 'method', 'nae'))
        sid = row['subid']
        pairs = people[key][sid]  # Keep infants even if no complete pairs.
        if row['diff'] in ('NA', 'N/A', ''):
            continue
        pair = key, sid, row['stimulus_num']
        if pair in seen:
            raise ValueError('Duplicate complete stimulus pair')
        seen.add(pair)
        d = float(row['diff'])
        if not math.isfinite(d) or not math.isclose(
                d, float(row['IDS']) - float(row['ADS']), rel_tol=0, abs_tol=1e-9):
            raise ValueError('Invalid IDS minus ADS contrast')
        pairs.append(d)
    ids = {(k[0], i) for k, group in people.items() for i in group}
    if len(ids) != sum(map(len, people.values())):
        raise ValueError('Infant appears in multiple groups')
    all_pairs = [p for group in people.values() for p in group.values()]
    audit = dict(rows=count, complete_pairs=len(seen), labs=len({k[0] for k in people}),
                 infants=len(ids), with_pairs=sum(bool(p) for p in all_pairs),
                 positive=sum(math.fsum(p) > 0 for p in all_pairs), cells=len(people))
    return people, audit


def aggregate(people, complete_only=False):
    cells = []
    for (lab, age, method, nae), group in sorted(people.items()):
        means = [stats.fmean(v) for v in group.values() if v]
        # Match the manuscript's distinct-ID count even when mean(diff) is NA.
        n = len(means) if complete_only else len(group)
        if n < 10 or len(means) < 2:
            continue
        sd = stats.stdev(means)
        if sd == 0:
            raise ValueError('Undefined standardised effect')
        d = stats.fmean(means) / sd
        variance = (2 + d*d/4) / n  # helper/ma_helper.R, d_var_calc
        cells.append(dict(lab=lab, age=age, method=method, nae=nae,
                          n=n, usable=len(means), effect=d, variance=variance))
    return cells


def pool(cells):
    """Solve the intercept-only REML score equation for the study estimates."""
    if len(cells) < 2:
        raise ValueError('At least two groups required')
    y = [c['effect'] for c in cells]
    v = [c['variance'] for c in cells]
    if any(x <= 0 or not math.isfinite(x) for x in v):
        raise ValueError('Invalid sampling variance')

    def evaluate(tau2):
        weights = [1/(x+tau2) for x in v]
        total = math.fsum(weights)
        mu = math.fsum(a*b for a, b in zip(weights, y))/total
        score = math.fsum((a*(b-mu))**2 for a, b in zip(weights, y))
        score -= total - math.fsum(a*a for a in weights)/total
        return score, mu, 1/math.sqrt(total)

    low, high = 0., 1.
    if evaluate(0)[0] > 0:
        while evaluate(high)[0] > 0:
            high *= 2
        for _ in range(60):
            mid = (low+high)/2
            if evaluate(mid)[0] > 0:
                low = mid
            else:
                high = mid
    _, mu, se = evaluate(low)
    return dict(groups=len(cells), labs=len({c['lab'] for c in cells}),
                counted=sum(c['n'] for c in cells), usable=sum(c['usable'] for c in cells),
                d=mu, lower=mu-Z95*se, upper=mu+Z95*se, tau2=low, z=mu/se)


def analyze(rows):
    people, audit = participants(rows)
    cells = aggregate(people)
    primary = pool(cells)
    complete = pool(aggregate(people, True))
    omissions = sorted(pool([c for c in cells if c['lab'] != lab])['d']
                       for lab in {c['lab'] for c in cells})
    return dict(audit=audit, primary=primary, complete=complete, omissions=omissions), cells


def write(result, cells):
    (DOCS/'results.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n',
                                    encoding='utf8', newline='\n')
    with (DOCS/'groups.csv').open('w', newline='', encoding='utf8') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['age_months', 'method', 'counted', 'usable', 'dz', 'variance'])
        for c in sorted(cells, key=lambda c: c['effect']):
            writer.writerow([c[k] for k in ('age', 'method', 'n', 'usable', 'effect', 'variance')])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, help='Local copy of the pinned source CSV')
    args = parser.parse_args()
    result, cells = analyze(source(args.input))
    write(result, cells)
    print(json.dumps({k: v for k, v in result.items() if k != 'omissions'}, indent=2))
    print('Leave-one-lab-out range', min(result['omissions']), max(result['omissions']))
