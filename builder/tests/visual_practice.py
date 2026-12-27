import json
import unittest
from pathlib import Path

DECK = Path(__file__).resolve().parents[1] / 'demo/listening-paths'

class VisualPractice(unittest.TestCase):
    def test_shipped_visual_choices_and_scope(self):
        deck = json.loads((DECK/'bundle.js').read_text()[len('window.LESSONS='):].rstrip(';\n'))
        fixture = json.loads((DECK.parents[1]/'scaffold/evidence/reported-action-negative.json').read_text())
        for plan in deck['plans'][:2]:
            self.assertFalse(plan['groups'], 'retired visual assessments still reachable')
            trials = plan['matching']
            self.assertEqual({t['key'] for t in trials}, {0, 1})
            for trial in trials:
                self.assertEqual(len(set(trial['images'])), 2)
                self.assertNotEqual(fixture['question'], trial['question'])
                self.assertNotEqual(fixture['statement'], trial['phrase'])
                for image in trial['images']:
                    self.assertTrue((DECK/'media'/image).is_file())
                self.assertIn(trial['phrase'], deck['audio']['assets'])

    def test_driver_choices_cover_the_reviewed_images(self):
        from html.parser import HTMLParser
        from PIL import Image

        class Cards(HTMLParser):
            def __init__(self):
                super().__init__()
                self.cards = []

            def handle_starttag(self, tag, attrs):
                attrs = dict(attrs)
                if 'data-key' in attrs:
                    self.cards.append({'key': attrs['data-key'], 'buttons': []})
                elif tag == 'img':
                    self.cards[-1]['picture'] = attrs['src']
                elif 'data-answer' in attrs:
                    self.cards[-1]['buttons'].append(attrs['data-answer'])

        directory = DECK.parent/'mixed-deck'
        parser = Cards()
        parser.feed((directory/'index.html').read_text())
        self.assertEqual(len(parser.cards), 17)
        for card in parser.cards:
            self.assertIn(card['key'], card['buttons'])
            if card['key'] == 'Nie.':
                self.assertEqual(card['buttons'], ['Áno.', 'Nie.'])
                continue
            with Image.open(directory/card['picture']) as image:
                for side in (0, 1):
                    region = image.crop((side*image.width//2, 0, (side+1)*image.width//2, image.height))
                    red = (177, 59, 56) in region.convert('RGB').getdata()
                    self.assertEqual(red, card['buttons'][side] == 'Ten v červenom.')
