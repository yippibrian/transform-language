# Exploratory replay · 24 December 2026

Run `python3 compare.py 256 25` then `python3 compare.py 16 8`. Python 3.12.16, arm64, SQLite 3.55.0, temporary file per strategy, default SQLite settings, a single connection per file. Each cycle edits index 37c mod n, replacing straight tracks by a subdivision, lower only, empty, then straight. All root words and revisions must agree with whole-graph traversal. The common initial tree uses the generated table. Initialization includes schema and leaf encoding but excludes imports and table generation.

One 256-leaf run, microseconds. Updates include one transaction per replacement. Query is separate. Update and read are medians. Other timings are single observations rounded to the nearest microsecond.

| Strategy | Build | Update | Read | Audit | Repair root |
|---|---:|---:|---:|---:|---:|
| Cached hierarchy, direct all ancestors |1225|243|8.4|4585|5656|
| Same hierarchy, direct cutoff |1031|245|8.8|4823|5321|
| Six bit rows, cutoff |1430|210|8.1|4618|4910|
| Memoized direct, cutoff |1057|196|7.8|4644|5002|
| Table, cutoff |1086|203|8.3|4661|4909|

All five files were 24,576 bytes. Each consumed 100 replacement payloads and required no old raw edge lists for updates. Relative to 25,600 whole-graph leaf visits this avoids 25,500 logical leaf inputs. The all-ancestor baseline visited 1,700 nodes including siblings, recomputed 900 and reused 800 sibling codes. Each cutoff variant visited 1,300, recomputed 700, reused 600 and stopped early 25 times. These are algorithm counters, not page reads. Memo had 595 hits in 600 calls. Reusing partitions explains the work reduction equally in the conventional tree.

The in-memory full graph traversal including graph construction took 376 µs median at 256 leaves and 22 µs at 16, where the file-backed table update alone took 178 µs. Traversal excludes persistence and answers the whole root at once. Do not divide these values to claim a storage speedup. Small live graphs may justify plain traversal.

Table generation took 1241 µs for 768 payload bytes. Median JSON conversion was 0.54 µs. On 40 sweeps of 225 aligned pairs, direct union-find, bit closure, memo and table averaged 1.82, 1.55, 0.076 and 0.096 µs per call. Memo includes cold misses and bypasses repeated validation on hits for trusted integer codes. Bit rows use Python integers, not compiled SIMD. The table keeps predictable bounded storage. Memo led this run but trailed the table on updates in an earlier pass (227 versus 196 µs). Timing rank is unresolved.

Fixed order, tiny changing alphabet, warm repeated queries, no controlled disk cache, page counters, tail latency, contention, compiled kernel or general fully dynamic library. Repair times include scanning all subtrees after one deliberately wrong root code. Future comparisons should randomize order, vary distributions, repeat across hosts and match durability contracts. No formal scientific endpoint.
