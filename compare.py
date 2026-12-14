"""Compare redacted warm trial data. All example numbers are synthetic."""
from statistics import median
from math import isfinite
import sys
import json
from pathlib import Path

def compare(trials):
    required={'arm','device','model_digest','suite','concurrency','warm','passed',
              'first_visible_ms','eval_count','eval_duration'}
    if not isinstance(trials,list) or not trials:
        raise ValueError('Expected a nonempty array of trials')
    buckets={'A':[],'B':[]}
    profile=set()
    for t in trials:
        if not isinstance(t,dict) or set(t)!=required or t['arm'] not in ('A','B'):
            raise ValueError('Check the redacted record schema')
        if t['passed'] is not True or t['warm'] is not True:
            raise ValueError('Separate cold starts and investigate failed trials')
        for k in ('device','model_digest','suite'):
            if not isinstance(t[k],str) or not t[k].strip():
                raise ValueError('A profile label is missing')
        for k in ('first_visible_ms','eval_count','eval_duration','concurrency'):
            if type(t[k]) not in (float,int) or not 0<t[k]<=1e15 or not isfinite(t[k]) or (k!='first_visible_ms' and int(t[k])!=t[k]):
                raise ValueError('Invalid timing or count')
        profile.add(tuple(t[k] for k in ('device','model_digest','suite','concurrency','eval_count')))
        buckets[t['arm']].append(t)
    if len(profile)!=1 or len(buckets['A'])!=len(buckets['B']) or len(buckets['A'])<5:
        raise ValueError('Unmatched profile or unequal arms with fewer than five runs each')
    result={}
    for group,items in buckets.items():
        result[group]=dict(first_ms=median(t['first_visible_ms'] for t in items),
                           tokens_per_s=median(t['eval_count']*1e9/t['eval_duration'] for t in items))
    result['candidate_starts_sooner']=result['B']['first_ms']<result['A']['first_ms']
    return result

if __name__=='__main__':
    data=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('trials.json')
    trials=json.loads(data.read_text('utf-8'))
    print(json.dumps(compare(trials),indent=2))
