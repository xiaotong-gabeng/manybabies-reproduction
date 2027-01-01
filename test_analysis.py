import csv
import json
import math
import unittest
from xml.etree import ElementTree
from analysis import DOCS, aggregate, participants, pool
from chart import chart


def pair(sid='1', value='1'):
    return dict(lab='lab', age_group='3-6 mo', method='hpp', nae='TRUE', subid=sid,
                diff=value, stimulus_num='1', IDS='2', ADS='1')


class Methods(unittest.TestCase):
    def test_missing_pair(self):
        people, audit = participants([pair(), pair('2', 'NA')])
        self.assertEqual((audit['infants'], audit['with_pairs'], audit['positive']), (2, 1, 1))

    def test_invalid_pairs(self):
        with self.assertRaises(ValueError):
            participants([pair(), pair()])
        with self.assertRaises(ValueError):
            participants([pair(value='-1')])

    def test_scale_and_threshold(self):
        group = {str(i): [i-3.] for i in range(9)}
        group['9'] = []
        data = {('A', '3-6 mo', 'hpp', 'TRUE'): group}
        exact = aggregate(data)[0]
        self.assertAlmostEqual(exact['effect'], 1/math.sqrt(7.5))
        self.assertEqual(exact['n'], 10)
        self.assertEqual(exact['usable'], 9)
        self.assertEqual(aggregate(data, True), [])

    def test_equal_weights(self):
        result = pool([dict(lab='L', n=20, usable=20, effect=x, variance=.1) for x in (.1, .2)])
        self.assertAlmostEqual(result['d'], .15)
        self.assertEqual(result['tau2'], 0)

    def test_positive_heterogeneity(self):
        result = pool([dict(lab='L', n=20, usable=20, effect=x, variance=.1) for x in (-1, 1)])
        self.assertAlmostEqual(result['tau2'], 1.9)
        self.assertAlmostEqual(result['d'], 0)


class PublishedResults(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((DOCS/'results.json').read_text())
        with (DOCS/'groups.csv').open(encoding='utf8') as f:
            cls.groups = [dict(lab=None, n=int(c['counted']), usable=int(c['usable']),
                               effect=float(c['dz']), variance=float(c['variance']))
                          for c in csv.DictReader(f)]

    def test_original_paper_page_39(self):
        result = pool(self.groups)
        self.assertEqual(result['groups'], 108)
        for key, target in dict(d=.35, lower=.29, upper=.42, z=10.67).items():
            self.assertEqual(round(result[key], 2), target)
            self.assertAlmostEqual(result[key], self.data['primary'][key], places=10)
        audit = self.data['audit']
        self.assertEqual((audit['positive'], audit['infants']), (1373, 2329))
        self.assertEqual(round(100*audit['positive']/audit['infants'], 2), 58.95)

    def test_recount(self):
        complete = [dict(c, n=c['usable'], variance=(2+c['effect']**2/4)/c['usable'])
                    for c in self.groups if c['usable'] >= 10]
        self.assertEqual(len(complete), 102)
        self.assertAlmostEqual(pool(complete)['d'], self.data['complete']['d'])

    def test_influence(self):
        out = self.data['omissions']
        self.assertEqual(len(out), self.data['primary']['labs'])
        self.assertEqual(out, sorted(out))
        self.assertEqual((round(min(out), 3), round(max(out), 3)), (.336, .370))

    def test_chart(self):
        text = chart(self.data)
        ElementTree.fromstring(text)
        self.assertEqual(text, (DOCS/'comparison.svg').read_text(encoding='utf8'))


if __name__ == '__main__':
    unittest.main()
