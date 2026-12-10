import unittest
from octosi import SiArchive, Record, demo

class TestOctoSi(unittest.TestCase):
    def setUp(self):
        self.si=SiArchive()
        self.si.append(Record('g1', 1, 'shelter', 'synthetic learning event', 'simulator'))

    def test_integrity(self):
        self.assertTrue(self.si.verify())

    def test_no_forced_offer(self):
        self.assertEqual(self.si.offer(2,['shelter'],False),[])

    def test_intergenerational_offer(self):
        self.assertEqual(len(self.si.offer(2,['shelter'],True)),1)

    def test_no_same_generation(self):
        self.assertEqual(self.si.offer(1,['shelter'],True),[])

    def test_reject_duplicate(self):
        with self.assertRaises(ValueError):
            self.si.append(Record('g1', 2, 'shelter', 'other','simulator'))

    def test_detect_tamper(self):
        self.si._events[0]['record']['observation']='changed'
        self.assertFalse(self.si.verify())
        with self.assertRaises(ValueError):
            self.si.offer(2,['shelter'],True)

    def test_parent_version(self):
        self.si.append(Record('g2',2,'shelter','synthetic improvement','simulator',parent='g1'))
        self.assertTrue(self.si.verify())
        self.assertEqual(len(self.si.offer(3,['shelter'],True)),2)

    def test_demo(self):
        out=demo()
        self.assertEqual(out['offered_without_opt_in'],0)
        self.assertEqual(out['offered_with_opt_in'],3)

if __name__=='__main__':
    unittest.main(verbosity=2)
