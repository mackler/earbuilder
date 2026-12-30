import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from utf8_text import encodable, unencodable_path

S=chr(0xD800)

class TextValidity(unittest.TestCase):
    def test_encodable(self):
        self.assertTrue(encodable('píše'))
        self.assertFalse(encodable(S))
        self.assertFalse(encodable('pí'+S+'še'))

    def test_first_unencodable_path(self):
        self.assertEqual(unencodable_path({'a':[{'b':'ok'},{'c':S}],'d':S}),'$.a[1].c')
        key=unencodable_path({'ok':{S:'x'}})
        self.assertEqual(key,'$.ok.'+ascii(S))
        key.encode('utf-8')
        self.assertIsNone(unencodable_path({'slovo':['píše','čítať'],'n':1}))

if __name__=='__main__':unittest.main()
