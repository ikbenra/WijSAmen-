"""OctoSi: toy associative processor, NOT biological silicon neurology.
Separates episodic archive, local learned associations, and optional mentoring.
"""
import json
from octosi import Record

class SiAssociativeNet:
    def __init__(self):
        self.synapses = {}  # cue -> {response: evidence strength}; toy model
        self.provenance = {}  # cue -> response -> [sources]

    def learn(self, cue, response, source='local', strength=1.0):
        if not isinstance(cue, str) or not cue or not isinstance(response,str) or not response:
            raise ValueError('cue and response must be nonempty strings')
        if not isinstance(strength,(int,float)) or not (0 < strength <= 10):
            raise ValueError('bounded positive strength needed')
        self.synapses.setdefault(cue,{})[response] = self.synapses.get(cue,{}).get(response,0) + strength
        self.provenance.setdefault(cue,{}).setdefault(response,[]).append(str(source))

    def recall(self, cue):
        s = self.synapses.get(cue)
        if not s:
            return {'response':None, 'relative_support':0.0, 'alternatives':0}
        winner = max(sorted(s),key=lambda k:s[k])
        # For demonstration this is NOT calibrated probability/confidence.
        return {'response':winner,'relative_support':round(s[winner]/(sum(s.values())+1),3),
                'alternatives':len(s)}

    def mentor_from_archive(self, archive, generation, accept, strength=1):
        events = archive.offer(generation, ('synthetic_association',), opt_in=accept)
        applied = 0
        for item in events:
            try:
                sample = json.loads(item['observation'])
                cue, response = sample['cue'], sample['response']
            except (ValueError, KeyError, TypeError):
                continue
            self.learn(cue,response,source=f"archive:{item['record_id']}",strength=strength)
            applied += 1
        return applied

def archive_learning(archive, record_id, generation, cue, response):
    return archive.append(Record(record_id,generation,'synthetic_association',
                                 json.dumps({'cue':cue,'response':response},sort_keys=True),
                                 source='synthetic-learning-observation'))

if __name__ == '__main__':
    from octosi import SiArchive
    archive = SiArchive()
    archive_learning(archive,'G1-001',1,'pattern-17','response-A')
    successor = SiAssociativeNet()
    blocked = successor.mentor_from_archive(archive,2,accept=False)
    empty = successor.recall('pattern-17')
    offered = successor.mentor_from_archive(archive,2,accept=True)
    learned = successor.recall('pattern-17')
    successor.learn('pattern-17','response-B','G2-own-observation',strength=3)
    updated = successor.recall('pattern-17')
    print(json.dumps({'without_acceptance': {'imported':blocked,'recall':empty},
                      'with_acceptance':{'imported':offered,'recall':learned},
                      'new_local_evidence':updated,'archive_intact':archive.verify(),
                      'warning':'Synthetic associative model, not biological evidence.'},indent=2))
