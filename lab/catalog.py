"""Run python3 -m lab.catalog with an optional packet filename."""
import json
import sys
from .replay import replay, dump, unique

RULES = [
 ("rank","procedure","checked_views.lifecycle.alternatives","bounded nonempty projections","compare cost and minimality flags","cost comes from caller",["select"]),
 ("evolve","procedure","checked_views.lifecycle.revise + reduce_table","closed finite transitions","recheck splits or minimize retained operations","old keys alone cannot recover lost values",["repair"]),
 ("move","procedure","checked_views.lifecycle.migrate","aligned states","verify translation on every state","plan requires representative source data",["translate"]),
 ("emit","procedure","checked_views.lifecycle.communicate + verify_stream","tagged output tuples","compare ordered typed fields against an oracle","visible channels only",["model"]),
 ("select","procedure","subsets","nonempty coordinate subsets within limit","check every undominated candidate","exponential search excludes constant empty key",["model"]),
 ("instantiate","procedure","procedure + apply","matching source interface and shape","replay all steps on the replacement root","require steps replace the entire contract",["reuse"]),
 ("relabel","procedure","lab.relabel.compare","three distinct hashable state names","compare observations, outcomes and decoded successor positions","internal consistency alone can miss a reserved label",["model"]),
 ("translate","rule","factor","target constant on each source class","compare both directions for equivalence","matching class counts do not suffice",[]),
 ("combine","procedure","checked_views.finite.combine","same nonempty states and fixed-width tuple keys in each mapping","align by state and recheck the combined model with check","more coordinates need not separate more states",["model"]),
 ("derive","procedure","factor","compute one value per distinct key and map it back to states","use factor from old keys to proposed values to check derivability","a derived value cannot recover lost distinctions",["translate"]),
 ("separate","procedure","distinguish","closed deterministic finite actions","BFS over pairs with visible outcomes","omitted operations remain untested",[]),
 ("repair","procedure","residual","retain initial key and distinguish all futures","recheck with check and compare against separate","new action can split old classes",["separate"]),
 ("symmetry","rule","symmetry","permutation commutes with each named operation","check all states and preserve observations and key partition","renamed actions are excluded",[]),
 ("quotient","rule","remod","denominators invertible modulo m","compare reduction before and after products","composites may introduce zero divisors",[]),
 ("layout","procedure","reshape","product of extents equals number of keys","check forward and backward translation","adjacency can change",["translate"]),
 ("reuse","procedure","capability","valid replay under pinned parent","apply checked step or compose with sequence","failed contracts are evidence only",["repair"]),
 ("algebra","object","Tower","exact commuting quadratic relations","lift shared prefixes and verify defining squares","rank doubles on adjunction",[]),
 ("atlas","object","followup.atlas","seven fixed generators and primes below 10000","compare character with direct small residue counts","dyadic case uses discriminant",[]),
 ("motion","procedure","orbit","distinct finite prefix","check closing transition separately","finite prefix alone cannot show periodicity",["algebra"]),
 ("path","object","traverse","nonempty distinct sites and explicit boundary","test last edge","open path rejects at end",[]),
 ("chain","procedure","sequence","common action population","inspect each outcome in order","rejection does not halt",["path"]),
 ("model","object","check","one coordinate tuple per state","check observations and transition closure","hidden state can change a later outcome",[]),
 ("fixed","object","quadratic.kernel.Q","four exact coefficients","check products and conjugation","fixed basis only",[]),
 ("relations","object","transform_language","three order letters","normalize and compose","Cartesian order model only",[])
]


def inspect(packet):
    records = []
    for k, result in replay(packet).items():
        doc = json.loads(packet["items"][k])
        records.append(dict(name=k,sha256=packet["sha256"][k],parent=doc["parent"],
                            construction=doc["spec"]["op"],report=result[-1]))
    return dict(schema="inventory/1",rules=[dict(zip(
        ("id","level","entry","requires","validation","limit","uses"),row))
        for row in RULES],objects=records)


def manifest(packet):
    return {"capabilities":[dict(name=r["name"],sha256=r["sha256"],
            status="UNVERIFIED",dependencies=[r["parent"][0]] if r["parent"] else [])
            for r in inspect(packet)["objects"]]}


if __name__=="__main__":
    packet = {"items":{},"sha256":{}}
    if len(sys.argv)>1:
        with open(sys.argv[1]) as f:
            packet = json.load(f,object_pairs_hook=unique)
    print(dump(inspect(packet)))
