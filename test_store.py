import unittest,tempfile
from pathlib import Path
from store import validate,save,load,unit_price
class Tests(unittest.TestCase):
    def setUp(self): self.r=dict(fragrance='Example',retailer='Store',price='50',ml='100',status='Approved')
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'data.json'; self.assertEqual(load(p),[]); save(p,[self.r]); self.assertEqual(load(p),[validate(self.r)])
    def test_unit(self): self.assertEqual(float(unit_price(validate(self.r))),.5)
    def test_invalid(self):
        for k,v in [('price','NaN'),('price','-1'),('ml','0'),('ml','Infinity'),('status','bad'),('url','file:///x'),('fragrance','')]:
            with self.subTest(k=k,v=v),self.assertRaises(ValueError): validate(dict(self.r,**{k:v}))
if __name__=='__main__': unittest.main()
