"""Evaluate fixed pilot gates. Deliberately has no publication or queue capability."""
import json
from pathlib import Path
from audit_review import roles,cases
from score_external import evaluate,engines

def decide(external,votes):
    rejected=[]
    if set(votes)!=set(engines):raise ValueError('Missing reviewer')
    for study in cases:
        for role in roles:
            if not all(v[study][role]==['A','B'] for v in votes.values()):
                rejected.append([study,role])
    return {'external_screen_passed':external['meets_screen'],'case_roles_for_review':rejected,
            'human_adjudication':'pending','autonomous_publication':False,
            'scope':'Two studies only. No ingestion queue.'}
def gate():
    votes={tag:json.loads(Path('validation/case-'+tag+'.json').read_text()) for tag in engines}
    return decide(evaluate(),votes)
if __name__=='__main__':
    result=gate()
    Path('validation/decision.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)
