import random
import unittest

from traildecomp.core import (
    census_tournaments,
    circulant_arcs,
    complete_multigraph_edges,
    feasible_multisets,
    feasible_multisets_oracle,
    find_decomposition,
    is_trail_mask_eulerian,
    min_trails_directed,
    min_trails_undirected,
    partitions_of,
    random_near_regular_arcs,
    random_tournament_arcs,
    strongly_connected,
    tournament_arcs,
    trail_masks,
    transitive_arcs,
    universality,
)


class TrailMaskTests(unittest.TestCase):
    def test_dfs_masks_match_eulerian_condition_tournaments(self):
        rng = random.Random(7)
        for n in (3, 4, 5):
            for _ in range(6):
                arcs = random_tournament_arcs(n, rng)
                dfs = trail_masks(arcs, directed=True)
                euler = {mask for mask in range(1, 1 << len(arcs))
                         if is_trail_mask_eulerian(mask, arcs, True, n)}
                self.assertEqual(dfs, euler)

    def test_dfs_masks_match_eulerian_condition_multigraphs(self):
        for n, lam in ((3, 1), (3, 2), (4, 1)):
            edges = complete_multigraph_edges(n, lam)
            dfs = trail_masks(edges, directed=False)
            euler = {mask for mask in range(1, 1 << len(edges))
                     if is_trail_mask_eulerian(mask, edges, False, n)}
            self.assertEqual(dfs, euler)

    def test_single_arc_is_trail_disconnected_pair_is_not(self):
        arcs = transitive_arcs(4)
        masks = trail_masks(arcs, directed=True)
        self.assertIn(0b000001, masks)
        # arcs 0->1 and 2->3 are disconnected: not one trail
        idx = {arc: i for i, arc in enumerate(arcs)}
        mask = (1 << idx[(0, 1)]) | (1 << idx[(2, 3)])
        self.assertNotIn(mask, masks)


class FeasibleMultisetTests(unittest.TestCase):
    def test_matches_oracle_small_tournaments(self):
        for mask in range(1 << 6):  # all tournaments on 4 vertices
            arcs = tournament_arcs(4, mask)
            self.assertEqual(feasible_multisets(arcs, True),
                             feasible_multisets_oracle(arcs, True))

    def test_matches_oracle_small_multigraphs(self):
        for n, lam in ((3, 1), (3, 2), (4, 1)):
            edges = complete_multigraph_edges(n, lam)
            if len(edges) <= 8:
                self.assertEqual(feasible_multisets(edges, False),
                                 feasible_multisets_oracle(edges, False))

    def test_all_ones_always_feasible(self):
        rng = random.Random(3)
        for n in (4, 5, 6):
            arcs = random_tournament_arcs(n, rng)
            self.assertIn((1,) * len(arcs), feasible_multisets(arcs, True))

    def test_transitive_max_trail_length(self):
        # A trail in a transitive tournament strictly increases, so
        # its length is at most n - 1.
        for n in (4, 5, 6):
            feasible = feasible_multisets(transitive_arcs(n), True)
            self.assertTrue(all(part[0] <= n - 1 for part in feasible))
            self.assertTrue(any(part[0] == n - 1 for part in feasible))

    def test_min_trails_bounds(self):
        for n in (5, 7):
            arcs = circulant_arcs(n)  # regular: P = 0
            self.assertEqual(min_trails_directed(n, arcs), 1)
        # transitive n=5: imbalances 4,2,0,-2,-4 -> P = 6
        self.assertEqual(min_trails_directed(5, transitive_arcs(5)), 6)
        # K5: all degrees even; K4: 4 odd vertices
        self.assertEqual(min_trails_undirected(
            5, complete_multigraph_edges(5, 1)), 1)
        self.assertEqual(min_trails_undirected(
            4, complete_multigraph_edges(4, 1)), 2)
        # 2K4: degrees 6, all even
        self.assertEqual(min_trails_undirected(
            4, complete_multigraph_edges(4, 2)), 1)


class UniversalityTests(unittest.TestCase):
    def test_complete_graphs_universally_decomposable(self):
        for n in (3, 4, 5):
            ud, _, _, missing = universality(
                complete_multigraph_edges(n, 1), False, n)
            self.assertTrue(ud, f"K{n} missing {missing}")

    def test_complete_multigraphs_universally_decomposable(self):
        for n, lam in ((3, 2), (3, 3), (4, 2)):
            ud, _, _, missing = universality(
                complete_multigraph_edges(n, lam), False, n)
            self.assertTrue(ud, f"{lam}K{n} missing {missing}")

    def test_regular_tournament_n5_universally_decomposable(self):
        ud, feasible, allowed, missing = universality(
            circulant_arcs(5), True, 5)
        self.assertTrue(ud, f"missing {missing}")
        self.assertEqual(feasible, allowed)

    def test_transitive_is_unique_minimum_census_n4(self):
        rows = census_tournaments(4)
        counts = [row["feasible_count"] for row in rows]
        minimum = min(counts)
        argmin = [row for row in rows if row["feasible_count"] == minimum]
        # labelled transitive tournaments: 4! = 24
        self.assertEqual(len(argmin), 24)
        self.assertTrue(all(row["outdegrees"] == (0, 1, 2, 3)
                            for row in argmin))

    def test_near_regular_sampler_preserves_outdegrees(self):
        rng = random.Random(11)
        for n in (6, 7, 8):
            arcs = random_near_regular_arcs(n, rng)
            self.assertEqual(len(arcs), n * (n - 1) // 2)
            from traildecomp.core import outdegrees
            self.assertEqual(sorted(outdegrees(n, arcs)),
                             sorted(outdegrees(n, circulant_arcs(n))))


class WitnessTests(unittest.TestCase):
    def test_witness_partitions_arc_set_into_trails(self):
        arcs = circulant_arcs(6)
        witness = find_decomposition(arcs, True, (9, 4, 2))
        self.assertIsNotNone(witness)
        self.assertEqual(sorted(m.bit_count() for m in witness),
                         [2, 4, 9])
        union = 0
        for mask in witness:
            self.assertEqual(union & mask, 0)
            union |= mask
            self.assertTrue(is_trail_mask_eulerian(mask, arcs, True, 6))
        self.assertEqual(union, (1 << len(arcs)) - 1)

    def test_infeasible_partition_returns_none(self):
        # Transitive n=5: no trail has length 5.
        self.assertIsNone(find_decomposition(
            transitive_arcs(5), True, (5, 1, 1, 1, 1, 1)))

    def test_imbalance_obstruction_census_n5(self):
        from traildecomp.core import outdegrees
        checked = 0
        for mask in range(1 << 10):
            arcs = tournament_arcs(5, mask)
            out = outdegrees(5, arcs)
            if tuple(sorted(out)) != (1, 2, 2, 2, 3):
                continue
            checked += 1
            lo, hi = out.index(1), out.index(3)
            feasible = find_decomposition(arcs, True, (9, 1)) is not None
            self.assertEqual(feasible, (hi, lo) in arcs)
        self.assertEqual(checked, 280)

    def test_transitive_unique_minimum_census_n5(self):
        rows = census_tournaments(5)
        minimum = min(r["feasible_count"] for r in rows)
        argmin = [r for r in rows if r["feasible_count"] == minimum]
        self.assertEqual(minimum, 11)
        self.assertEqual(len(argmin), 120)  # 5! labelled transitive
        self.assertTrue(all(r["outdegrees"] == (0, 1, 2, 3, 4)
                            for r in argmin))


class PartitionTests(unittest.TestCase):
    def test_partition_counts(self):
        self.assertEqual(len(partitions_of(10)), 42)
        self.assertEqual(len(partitions_of(15)), 176)
        self.assertEqual(len(partitions_of(10, min_parts=6)),
                         len([p for p in partitions_of(10)
                              if len(p) >= 6]))

    def test_strong_connectivity(self):
        self.assertTrue(strongly_connected(5, circulant_arcs(5)))
        self.assertFalse(strongly_connected(5, transitive_arcs(5)))


if __name__ == "__main__":
    unittest.main()
