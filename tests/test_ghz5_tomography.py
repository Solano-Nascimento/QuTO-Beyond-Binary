import unittest
import numpy as np
from src.ghz5_tomography import SETTINGS, LAYOUT, circuits, synthetic, analyze, reconstruct


class Tomography(unittest.TestCase):
    def test_native(self):
        plan = circuits()
        self.assertEqual(len(plan), 243)
        for qc in plan.values():
            self.assertEqual(qc.count_ops()["cz"], 4)
            self.assertIn(qc.depth(), (7, 8))
            self.assertEqual([(qc.find_bit(i.qubits[0]).index, qc.find_bit(i.clbits[0]).index)
                              for i in qc.data[-5:]], list(zip(LAYOUT, range(5))))
        data = synthetic(plan)
        for name, expected in zip(("ideal", "white20", "zero"), (1, .80625, .5)):
            self.assertAlmostEqual(analyze(data[name])["linear_F"], expected, delta=.015)
            _, physical = reconstruct(data[name])
            self.assertAlmostEqual(np.trace(physical), 1)
            self.assertGreaterEqual(np.linalg.eigvalsh(physical)[0], -1e-12)
        del data["zero"]["XXXXX"]
        with self.assertRaises(ValueError):
            reconstruct(data["zero"])

    def test_exact_y_and_order(self):
        # q0 = +Y, q1 = |1>, others |0>. Exact rational histograms.
        counts = {}
        for s in SETTINGS:
            keys = [format(i, "05b") for i in range(32)
                    if all(a != b or (i >> j & 1) == int(j == 1)
                           for j, (a,b) in enumerate(zip(s, "YZZZZ")))]
            counts[s] = dict.fromkeys(keys, 32 // len(keys))
        psi = np.zeros(32, complex)
        psi[2:4] = np.array([1, 1j])/np.sqrt(2)
        for matrix in reconstruct(counts, 32):
            np.testing.assert_allclose(matrix, np.outer(psi, psi.conj()), atol=1e-12)
        counts["ZZZZZ"]["00010"] = 0
        with self.assertRaises(ValueError):
            reconstruct(counts, 32)
