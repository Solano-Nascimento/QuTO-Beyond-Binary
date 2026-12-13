import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from iqm.pulse import Circuit, CircuitOperation
from src.cluster_scale_series import (
    DEST, REPLACEMENT, CAL, FIRST, audit, execute, frozen, read, series_folder, validate,
)


class Replacement(unittest.TestCase):
    def test_isolation(self):
        backend=Mock()
        for folder in (DEST, REPLACEMENT.parent/'unknown'):
            with self.assertRaises(RuntimeError):
                execute(backend,folder,approved=True,resume=True)
        with self.assertRaises(ValueError):
            series_folder(REPLACEMENT/'run_01')
        with self.assertRaises(RuntimeError):
            execute(backend,REPLACEMENT,approved=False,resume=True)
        backend.client.submit_circuit_job.assert_not_called()

    def test_native(self):
        circuits=[Circuit(name=c['name'],instructions=tuple(CircuitOperation(**op)
                  for op in c['instructions']),metadata=c.get('metadata'))
                  for c in read(REPLACEMENT/'submitted_circuits.json')]
        definition=SimpleNamespace(circuits=circuits,calibration_set_id=CAL,shots=4096,
            qubit_mapping=None,heralding_mode=SimpleNamespace(value='none'))
        validate(definition)

    def test_raw(self):
        _,plan=frozen()
        rows=audit(REPLACEMENT,plan,offline=True)
        for i,row in enumerate(rows,1):
            raw=read(REPLACEMENT/f'run_{i:02}/raw.json')
            if i==1:
                self.assertEqual(raw['job_id'],FIRST)
            good=partial=0
            for color,hist in enumerate(raw['counts']):
                for key,n in hist.items():
                    self.assertTrue(len(key)==21 and set(key)<=set('01') and type(n)==int and n>=0)
                    failed=[k for k in range(color,21,2) if sum(map(int,key[::-1][max(0,k-1):k+2]))%2]
                    if not failed:
                        good+=n
                    elif max(failed)-min(failed)>=3:
                        partial+=n
            self.assertEqual(row['half_credit']['score'],(good+partial/2)/4096-1)
            self.assertEqual(row['two_color']['score'],good/4096-1)

    def test_bad_metadata(self):
        from src.cluster_scale_series import analyze
        plan = read(REPLACEMENT/'plan.json')
        for field, value in [('calibration_ids', []), ('names', plan['circuits'][::-1]),
                             ('counts', [{'0': 4096}]*2), ('counts', [{'0'*21: 4095}]*2)]:
            raw = read(REPLACEMENT/'run_01/raw.json')
            raw[field] = value
            with self.assertRaises(ValueError):
                analyze(raw, plan, FIRST)

    def test_ambiguous_dispatch(self):
        from unittest.mock import patch
        from src.cluster_scale_series import replacement_guard
        with patch.object(type(REPLACEMENT), 'glob', autospec=True,
                          side_effect=[[], [REPLACEMENT/'run_99']]):
            with self.assertRaises(RuntimeError):
                replacement_guard(REPLACEMENT)
