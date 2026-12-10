"""OctoSi: tiny synthetic research model for audited intergenerational knowledge.
No live animal interaction, reproduction, or neurobiological claims.
"""
from dataclasses import dataclass
from pathlib import Path
import hashlib
import json
from typing import Optional

@dataclass(frozen=True)
class Record:
    record_id: str
    generation: int
    category: str
    observation: str
    source: str
    evidence: str = 'synthetic'
    parent: Optional[str] = None

    def to_dict(self):
        return {'record_id': self.record_id, 'generation': self.generation,
                'category': self.category, 'observation': self.observation,
                'source': self.source, 'evidence': self.evidence, 'parent': self.parent}

class SiArchive:
    def __init__(self):
        self._events = []
        self._head = '0' * 64

    @staticmethod
    def _hash(previous, record):
        payload = json.dumps(record.to_dict(), sort_keys=True, ensure_ascii=False,
                             separators=(',', ':')).encode('utf-8')
        return hashlib.sha256(previous.encode('ascii') + payload).hexdigest()

    def append(self, record):
        if any(event['record']['record_id'] == record.record_id for event in self._events):
            raise ValueError('duplicate record_id')
        digest = self._hash(self._head, record)
        self._events.append({'previous_hash': self._head, 'hash': digest,
                             'record': record.to_dict()})
        self._head = digest
        return digest

    def verify(self):
        prev = '0' * 64
        ids = set()
        for item in self._events:
            rec = Record(**item['record'])
            if rec.record_id in ids or item['previous_hash'] != prev or item['hash'] != self._hash(prev, rec):
                return False
            ids.add(rec.record_id)
            prev = item['hash']
        return self._head == prev

    def offer(self, generation, categories, opt_in, min_evidence='synthetic'):
        """Offers a copy of prior-generation material. Does not compel uptake."""
        if not self.verify():
            raise ValueError('archive integrity failure')
        if not opt_in:
            return []
        return [dict(e['record']) for e in self._events
                if e['record']['generation'] < generation
                and e['record']['category'] in categories
                and e['record']['evidence'] == min_evidence]

    def export(self, filename):
        if not self.verify():
            raise ValueError('archive integrity failure')
        Path(filename).write_text(json.dumps({'schema':'octosi.events.v0.1',
                                              'head':self._head, 'events':self._events},
                                              ensure_ascii=False, indent=2), encoding='utf-8')

def demo():
    si = SiArchive()
    si.append(Record('G1-A', 1, 'A', 'synthetic pattern alpha', 'fictional-observer-1'))
    si.append(Record('G1-B', 1, 'B', 'synthetic pattern beta', 'fictional-observer-1'))
    si.append(Record('G2-B', 2, 'B', 'synthetic revision beta', 'fictional-observer-2', parent='G1-B'))
    no_consent = si.offer(3, ('A','B'), opt_in=False)
    with_consent = si.offer(3, ('A','B'), opt_in=True)
    return {'verified': si.verify(), 'archived_events':3,
            'offered_without_opt_in':len(no_consent),
            'offered_with_opt_in':len(with_consent),
            'head_hash':si._head, 'note':'Synthetic data; opt-in is a software condition, not proof of animal consent.'}

if __name__ == '__main__':
    print(json.dumps(demo(),indent=2))
