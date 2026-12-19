import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'scripts'))
import profiles as P


def good(**kw):
    d = {'name': 'Rose poudré', 'material': 'PLA', 'color': '#f3c9d6', 'author': 'marie-3d', 'note': 'ok',
         'mix': [{'name': 'Rose', 'color': '#F2A7C3', 'pct': 62}, {'name': 'Blanc', 'color': '#F4F1EC', 'pct': 38}]}
    d.update(kw)
    return d


class T(unittest.TestCase):
    def test_clean(self):
        p = P.clean_profile(good(temps={'nozzle': 210}))
        self.assertEqual(p['color'], '#F3C9D6')
        self.assertEqual(len(p['id']), 12)
        self.assertEqual(p['temps'], {'nozzle': 210})

    def test_refuse(self):
        for bad in (good(name='x'), good(color='red'), good(author='<b>'), good(mix=[]), good(material='PLA;x'),
                    good(mix=[{'color': '#FFFFFF', 'pct': 50}])):
            with self.assertRaises(ValueError):
                P.clean_profile(bad)

    def test_sanitise(self):
        self.assertNotRegex(P.clean_profile(good(note='a <img src=x> `b`'))['note'], r'[<>`]')

    def test_extract(self):
        body = 'texte\n```json\n' + json.dumps(good()) + '\n```\n<!-- client:abc -->'
        self.assertEqual(P.extract_json(body)['name'], 'Rose poudré')
        with self.assertRaises(ValueError):
            P.extract_json('rien')
        with self.assertRaises(ValueError):
            P.extract_json('```json\n{nope}\n```')

    def test_write_and_index(self):
        with tempfile.TemporaryDirectory() as root:
            p = P.clean_profile(good())
            f, created = P.write_profile(p, root, '2026-12-01')
            self.assertTrue(created)
            self.assertEqual(P.write_profile(p, root, '2026-12-02')[1], False)
            q = P.clean_profile(good(name='Vert sapin', color='#1F5F3A'))
            P.write_profile(q, root, '2026-12-05')
            count, errors = P.build_index(root)
            self.assertEqual((count, errors), (2, []))
            idx = json.load(open(os.path.join(root, 'docs', 'index.json'), encoding='utf-8'))
            self.assertEqual([x['name'] for x in idx['profiles']], ['Vert sapin', 'Rose poudré'])
            self.assertEqual(idx, json.load(open(os.path.join(root, 'index.json'), encoding='utf-8')))
            open(os.path.join(root, 'profiles', 'casse.json'), 'w').write('{"name":"x"}')
            self.assertEqual(P.build_index(root)[0], 2)
            self.assertEqual(len(P.build_index(root)[1]), 1)

    def test_slug(self):
        self.assertTrue(P.slug(P.clean_profile(good())).startswith('rose-poudr-'))


if __name__ == '__main__':
    unittest.main()
