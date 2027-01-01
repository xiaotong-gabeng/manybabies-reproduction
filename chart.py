"""Render an accessible fixed-scale comparison for the report and website."""
import json
from analysis import DOCS


def chart(results):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 300" width="800" height="300" role="img">',
           '<title>Infant-directed speech preference. Cohen’s d z with 95% confidence intervals.</title>',
           '<rect width="800" height="300" rx="15" fill="#fffdf8"/>',
           '<g font-family="Arial,sans-serif" fill="#242543" font-size="17">',
           '<text x="28" y="38" font-weight="bold">Analysis</text>',
           '<text x="573" y="38" font-weight="bold">Effect [95% CI]</text>']
    for i in range(6):
        x = 216+64*i
        color = '#55556f' if i == 0 else '#e6e2db'
        svg.extend([f'<path d="M{x} 55 V234" stroke="{color}" stroke-dasharray="4 3"/>',
                    f'<text x="{x}" y="260" text-anchor="middle">{i/10:.1f}</text>'])
    rows = [('Paper', '#60617a', dict(d=.35, lower=.29, upper=.42)),
            ('Reproduction', '#5042ae', results['primary']),
            ('Paired data only', '#007767', results['complete'])]
    for i, (name, color, values) in enumerate(rows):
        y = 82+62*i
        d, lo, hi = (values[k] for k in ('d','lower','upper'))
        x, a, b = (216+640*v for v in (d, lo, hi))
        digits = 2 if i == 0 else 3
        numbers = f'{d:.{digits}f} [{lo:.{digits}f}, {hi:.{digits}f}]'
        svg.extend([f'<text x="28" y="{y+6}" fill="{color}" font-weight="bold">{name}</text>',
                    f'<path d="M{a} {y} H{b} M{a} {y-6} v12 M{b} {y-6} v12" stroke="{color}" stroke-width="3"/>',
                    f'<circle cx="{x}" cy="{y}" r="7" fill="{color}"/>',
                    f'<text x="573" y="{y+6}">{numbers}</text>'])
    svg.extend(['<text x="376" y="288" text-anchor="middle" font-size="15">Cohen’s d<tspan baseline-shift="sub" font-size="12">z</tspan> → longer looking during infant-directed speech</text>',
                '</g></svg>'])
    return '\n'.join(svg)+'\n'


if __name__ == '__main__':
    data = json.loads((DOCS/'results.json').read_text())
    (DOCS/'comparison.svg').write_text(chart(data), encoding='utf8', newline='\n')
