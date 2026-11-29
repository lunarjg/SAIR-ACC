"""Ordered move semantics, exact-distance labels and pool output contracts."""

from contextlib import closing
import io
import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from stable_ac import ordered, pool_store, sair


class PoolTests(unittest.TestCase):
    def test_official_coordinates_and_inverses(self):
        for words in (("xY", "yxx"), ("", "X"), ("yx", ""), ("y", "x")):
            raw = sair.words(*words)
            packed = ordered.pack(raw)
            for n, after in enumerate(ordered.neighbors(packed)):
                self.assertEqual(after, ordered.pack(sair.ordered_move(raw, n)))
                self.assertEqual(ordered.neighbors(after)[ordered.UNDO[n]], packed)

    def test_inverse_ball_proof_and_seed_upper_bound(self):
        exact = ordered.reverse_table(1)
        start = (b"X", b"Y")
        route, lower, method = ordered.probe(start, exact, 1, {}, 1)
        self.assertEqual((len(route), lower, method), (2, 2, "exact"))
        state = start
        for n in route:
            state = ordered.neighbors(state)[n]
        self.assertEqual(state, ordered.TARGET)
        route, lower, _ = ordered.probe(start, exact, 1, {}, 0)
        self.assertIsNone(route)
        self.assertEqual(lower, 2)
        seeds = ordered.seed_table([(start, [0, 1])], halo=0)
        route, lower, method = ordered.probe(start, exact, 1, seeds, 0)
        self.assertEqual((len(route), lower, method), (2, 2, "seed-join"))

    def test_comparison_can_change_without_losing_shorter_moves(self):
        with tempfile.TemporaryDirectory() as temp, closing(pool_store.open_store(Path(temp), "test")) as db:
            cid = "ac-test"
            pool_store.remember(db, cid, moves=[0, 0, 1], method="input")
            pool_store.remember(db, cid, 1, [1], "exact")
            pool_store.remember(db, cid, 0, [1, 0, 0], "length")
            r = pool_store.export(db, {cid: 2}, "old", "a", Path(temp))
            self.assertEqual((r["proven_minima"], r["strict_beats"], r["shortened_inputs"]), (1, 1, 1))
            r = pool_store.export(db, {cid: 1}, "new", "b", Path(temp))
            self.assertEqual((r["strict_beats"], r["ties"]), (0, 1))
            with ZipFile(Path(temp) / "candidates.zip") as archive:
                self.assertFalse(any(s.startswith("record-candidates/") for s in archive.namelist()))
                self.assertEqual(json.loads(archive.read("report.json"))["snapshot"], "new")
                self.assertIn(b"ac-test: [1]", archive.read("proven-minima/part-001.txt"))

    def test_output_partitions_at_official_count_boundary(self):
        buffer = io.BytesIO()
        with ZipFile(buffer, "w") as output:
            pool_store.pack_batches(output, "group", ["ac-test: []"] * 501, "date")
        with ZipFile(buffer) as archive:
            self.assertEqual([len(archive.read(p).splitlines()) - 1 for p in archive.namelist()], [500, 1])
