from copy import deepcopy
import unittest

import numpy as np
from qiskit.quantum_info import Statevector

from src.lagrange_errors import OUT, RAW, LAYOUT, plan, read, verify, validate
from src.lagrange_error_analysis import block_values, analyze


class StudyTests(unittest.TestCase):
    def test_ideal_controls(self):
        hists = {}
        for name,circuit in plan().items():
            state = Statevector.from_instruction(circuit.remove_final_measurements(inplace=False))
            hists[name] = {k: round(v*512) for k,v in state.probabilities_dict(
                qargs=list(LAYOUT)).items() if v>1e-10}
        row,matrix = block_values(hists)
        np.testing.assert_array_equal(matrix,np.eye(32))
        self.assertEqual(len(hists),38)
        for arm in ('base','idle','pair','model'):
            self.assertEqual(row[arm+'_W'],1)
        self.assertEqual(row['time_W'],0)
        self.assertEqual(row['driven_W'],0)

    def test_block_guard(self):
        block = read(OUT/'preflight.json')['blocks'][0]
        path = RAW/'block_01'
        seen=set()
        verify(path,block,seen)
        with self.assertRaises(ValueError):
            verify(path,block,seen)
        with self.assertRaises(ValueError):
            verify(path,dict(block,sha256='wrong'),set())

    def test_schedules(self):
        from iqm.pulse import Circuit, CircuitOperation
        from types import SimpleNamespace
        batch = read(RAW/'block_01'/'submitted.json')
        job = SimpleNamespace(circuits=[Circuit(name=c['name'],instructions=tuple(
            CircuitOperation(**op) for op in c['instructions'])) for c in batch])
        events = read(OUT/'preflight.json')['pulses']
        validate(job,events)
        for arm in ['idle_X','pair_Z']:
            altered = deepcopy(events)
            altered[arm][-1][2] += 8
            with self.assertRaises(ValueError):
                validate(job,altered)

    def test_complete(self):
        df,stats,rates,avg = analyze()
        self.assertEqual(df.job_id.nunique(),10)
        np.testing.assert_allclose(df.time_W+df.driven_W,df.combined_W)
        np.testing.assert_allclose(avg.sum(axis=1),1)
        self.assertEqual(len(rates),10)
        self.assertEqual(stats.loc['time_W','level'],.975)
