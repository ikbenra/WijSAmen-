import unittest
from octosi import SiArchive
from sinetwork import SiAssociativeNet, archive_learning

class TestSiNet(unittest.TestCase):
    def setUp(self):
        self.archive=SiArchive()
        archive_learning(self.archive,'a',1,'cue','initial')

    def test_no_forced_mentoring(self):
        brain=SiAssociativeNet()
        self.assertEqual(brain.mentor_from_archive(self.archive,2,accept=False),0)
        self.assertIsNone(brain.recall('cue')['response'])

    def test_recall_from_older_generation(self):
        brain=SiAssociativeNet()
        self.assertEqual(brain.mentor_from_archive(self.archive,2,accept=True),1)
        self.assertEqual(brain.recall('cue')['response'],'initial')

    def test_local_correction_preserves_origin(self):
        brain=SiAssociativeNet()
        brain.mentor_from_archive(self.archive,2,accept=True)
        brain.learn('cue','revised','local-observation',3)
        self.assertEqual(brain.recall('cue')['response'],'revised')
        self.assertTrue(self.archive.verify())
        self.assertEqual(self.archive._events[0]['record']['generation'],1)

    def test_no_future_transfer(self):
        brain=SiAssociativeNet()
        self.assertEqual(brain.mentor_from_archive(self.archive,1,accept=True),0)

    def test_no_arbitrary_infinite_weight(self):
        with self.assertRaises(ValueError):
            SiAssociativeNet().learn('cue','response',strength=1000000)

if __name__=='__main__': unittest.main(verbosity=2)
