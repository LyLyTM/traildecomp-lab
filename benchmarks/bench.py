"""Benchmarks for traildecomp-lab (8 tables, deterministic seeds).

Run: python3 -m benchmarks.bench
"""

import random
import time
from collections import Counter, defaultdict

from traildecomp.core import (
    census_tournaments,
    circulant_arcs,
    complete_multigraph_edges,
    min_trails_directed,
    outdegrees,
    random_near_regular_arcs,
    random_tournament_arcs,
    tournament_arcs,
    transitive_arcs,
    universality,
)


def table1_census():
    print("== Table 1: census of labelled tournaments ==")
    print("n  total  UD  UD%  feas_min  feas_max  feas_mean  argmin  "
          "argmin_seq")
    for n in (3, 4, 5):
        rows = census_tournaments(n)
        feas = [r["feasible_count"] for r in rows]
        argmin = [r for r in rows if r["feasible_count"] == min(feas)]
        print(f"{n}  {len(rows)}  {sum(r['ud'] for r in rows)}  "
              f"{100 * sum(r['ud'] for r in rows) / len(rows):.1f}  "
              f"{min(feas)}  {max(feas)}  {sum(feas) / len(feas):.2f}  "
              f"{len(argmin)}  {sorted({r['outdegrees'] for r in argmin})}")


def table2_census5_by_score():
    print("\n== Table 2: census n=5 by outdegree (score) sequence ==")
    print("score_seq  count  UD  feas_range  allowed  k_min  strongly_conn")
    rows = census_tournaments(5)
    by_seq = defaultdict(list)
    for row in rows:
        by_seq[row["outdegrees"]].append(row)
    for seq in sorted(by_seq):
        group = by_seq[seq]
        feas = [r["feasible_count"] for r in group]
        print(f"{seq}  {len(group)}  {sum(r['ud'] for r in group)}  "
              f"{min(feas)}-{max(feas)}  {group[0]['allowed_count']}  "
              f"{group[0]['min_trails']}  "
              f"{sum(r['strongly_connected'] for r in group)}")


def table3_families():
    print("\n== Table 3: transitive vs circulant tournaments ==")
    print("n  family  feas  allowed  missing  UD  k_min")
    for n in (4, 5, 6, 7):
        for name, arcs in (("transitive", transitive_arcs(n)),
                           ("circulant", circulant_arcs(n))):
            ud, feas, allowed, missing = universality(arcs, True, n)
            print(f"{n}  {name}  {len(feas)}  {len(allowed)}  "
                  f"{len(missing)}  {ud}  {min_trails_directed(n, arcs)}")


def sample_random6():
    rng = random.Random(123)
    sample = []
    for _ in range(300):
        arcs = random_tournament_arcs(6, rng)
        ud, feas, allowed, missing = universality(arcs, True, 6)
        sample.append((arcs, ud, feas, allowed, missing))
    return sample


def table4_random6(sample):
    print("\n== Table 4: 300 random tournaments n=6 (seed 123) ==")
    ud_count = sum(1 for _, ud, *_ in sample if ud)
    feas = [len(f) for _, _, f, _, _ in sample]
    print(f"UD {ud_count}/300 ({100 * ud_count / 300:.1f}%), "
          f"feas mean {sum(feas) / len(feas):.1f}, "
          f"range {min(feas)}-{max(feas)}")
    by_seq = defaultdict(set)
    for arcs, ud, f, allowed, missing in sample:
        seq = tuple(sorted(outdegrees(6, arcs)))
        by_seq[seq].add(len(missing))
    widths = [max(v) - min(v) for v in by_seq.values()]
    print(f"score sequences seen {len(by_seq)}; within-sequence "
          f"missing-count range: max width {max(widths)}, "
          f"sequences with width 0: {sum(1 for w in widths if w == 0)}")


def table5_random7_and_near_regular():
    print("\n== Table 5: random n=7 (seed 99) and near-regular samples ==")
    rng = random.Random(99)
    for _ in range(4):
        arcs = random_tournament_arcs(7, rng)
        ud, feas, allowed, missing = universality(arcs, True, 7)
        print(f"rand7 score {sorted(outdegrees(7, arcs))} feas "
              f"{len(feas)} allowed {len(allowed)} missing "
              f"{len(missing)} UD {ud}")
    rng = random.Random(2026)
    for n, count in ((6, 30), (7, 10)):
        ud_count = 0
        for _ in range(count):
            arcs = random_near_regular_arcs(n, rng, swaps=300)
            ud, *_ = universality(arcs, True, n)
            ud_count += ud
        print(f"near-regular n={n}: UD {ud_count}/{count} "
              f"(score-preserving 3-cycle swaps from circulant)")


def table6_missing_anatomy(sample):
    print("\n== Table 6: missing partitions, 300 random n=6 ==")
    counter = Counter()
    at_kmin = 0
    total_missing = 0
    for arcs, ud, feas, allowed, missing in sample:
        k_min = min_trails_directed(6, arcs)
        for partition in missing:
            counter[partition] += 1
            total_missing += 1
            if len(partition) == k_min:
                at_kmin += 1
    print(f"total missing instances {total_missing}, "
          f"with k = k_min: {at_kmin} "
          f"({100 * at_kmin / max(total_missing, 1):.1f}%)")
    for partition, count in counter.most_common(10):
        print(f"  {partition}: {count}")


def table7_imbalance_obstruction():
    print("\n== Table 7: imbalance obstruction, census n=5, "
          "score (1,2,2,2,3) ==")
    total = mismatches = missing_count = 0
    for mask in range(1 << 10):
        arcs = tournament_arcs(5, mask)
        out = outdegrees(5, arcs)
        if tuple(sorted(out)) != (1, 2, 2, 2, 3):
            continue
        total += 1
        lo, hi = out.index(1), out.index(3)
        _, _, _, missing = universality(arcs, True, 5)
        predicted = (hi, lo) not in arcs
        if (9, 1) in missing:
            missing_count += 1
        if predicted != ((9, 1) in missing):
            mismatches += 1
    print(f"tournaments {total}, missing (9,1): {missing_count}, "
          f"prediction 'arc max->min absent' mismatches: {mismatches}")


def table8_complete_multigraphs():
    print("\n== Table 8: complete multigraphs lambda*K_n ==")
    print("lambda  n  edges  feas  allowed  UD")
    for n, lam in ((3, 1), (3, 2), (3, 3), (3, 4), (4, 1), (4, 2),
                   (4, 3), (5, 1), (5, 2), (6, 1), (7, 1)):
        edges = complete_multigraph_edges(n, lam)
        ud, feas, allowed, missing = universality(edges, False, n)
        print(f"{lam}  {n}  {len(edges)}  {len(feas)}  {len(allowed)}  {ud}")


def main():
    start = time.time()
    table1_census()
    table2_census5_by_score()
    table3_families()
    sample = sample_random6()
    table4_random6(sample)
    table5_random7_and_near_regular()
    table6_missing_anatomy(sample)
    table7_imbalance_obstruction()
    table8_complete_multigraphs()
    print(f"\ntotal {time.time() - start:.1f}s")


if __name__ == "__main__":
    main()
