"""Replay an edit, show its feedback and check an inferred symmetry."""
import argparse
from random import Random
from sustained import (OPS, STATES, TRIPLES, dense, discover, infer, plans,
                       run, require, ref)


def demonstration(seed=613, edits=256, show=1):
    if not 1 <= show <= edits:
        raise ValueError('choose a step in the run')
    rng = Random(seed)
    commands = [rng.choice(OPS) for _ in range(128)]
    events = [(rng.randrange(128),rng.randrange(84)) for _ in range(edits)]
    starts = rng.sample(STATES,16)
    maps = dense()
    learned = infer(maps)
    probes = plans()
    _,_,trace,seq,final,joins = run('learned', starts, commands, events, probes, maps, learned)
    require((0,2) in learned[3]['commuting_shifts'],'no half-turn')
    pos,answers,i,middle,failed = trace[show-1]
    p,q,x,z = answers[0]
    triple = TRIPLES[i]
    r = x%3
    initial = triple[r:]+triple[:r]
    h,undo,decoder = probes[0][i]
    a,b,c = initial
    moved = (a,(b+h)%9,c)
    reading = frozenset(moved)
    restored = (a,(moved[1]+undo)%9,c)
    require(initial == restored == decoder[reading], 'return')
    prefix = commands[:]
    for edit,*_ in trace[:show]:
        prefix[edit] = OPS[prefix[edit]==OPS[0]]
    s = starts[0]
    opposite = s[:3]+((s[3]+2)%4,)
    inferred = (p,q,x,(z+2)%4)
    require(ref.replay(prefix,opposite)==inferred,'half-turn')
    letters = 'BCDEFGHIK'
    def word(indices):
        return ''.join(letters[j] for j in indices)
    print('Inferred structure',learned[3])
    print('Edit',show,'of',edits,'at zero-based slot',pos,'command',prefix[pos])
    print('Input',s,'output',answers[0],'opposite output inferred',inferred)
    print('Membership',word(triple),'restricted probe blocked',failed)
    print('Shift middle by',h,'observe',word(sorted(reading)),'decode',word(decoder[reading]))
    print('Undo by',undo,'restored',word(restored))
    if show<edits:
        print('Next edit at',events[show][0],'+',middle,'mod 128 =',trace[show][0])
    print('Repairs:',joins,'tree joins. Distinct memberships:',len({x[2] for x in trace}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--step', type=int, default=1)
    parser.add_argument('--seed', type=int, default=613)
    ns = parser.parse_args()
    demonstration(ns.seed,show=ns.step)
