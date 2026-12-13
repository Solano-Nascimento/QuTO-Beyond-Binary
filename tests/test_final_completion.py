"""Small offline regression checks. Never connect to hardware."""
import csv
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch, Mock

from src import final_tomography as tomo
from src.final_diagnostics import generators, verify_targets


class CompletionTests(unittest.TestCase):
    def test_basis(self):
        verify_targets()

    def test_generators(self):
        rows = list(generators())
        self.assertEqual(len(rows),66)
        with (tomo.ROOT/'submission/emerald_generators.csv').open() as f:
            self.assertEqual(list(csv.reader(f))[1:], [list(map(str,row)) for row in rows])

    def test_unknown_submission_stops(self):
        backend = Mock()
        backend.client.submit_circuit_job.side_effect = TimeoutError
        job = Mock(shots=512, circuits=[{}]*243)
        with tempfile.TemporaryDirectory() as temp, patch.object(
                tomo,'ARCHIVE',Path(temp)/'trial'), patch.object(
                tomo,'prepare',return_value=(job,{})), patch.object(
                tomo,'check_default'), patch.object(tomo,'asdict',side_effect=dict):
            args = dict(seconds=60, active_shots=0, project_verified=True,
                        authorized=True, no_duplicate=True)
            with self.assertRaises(ValueError):
                tomo.submit_once(backend,**dict(args,seconds=59))
            with self.assertRaises(TimeoutError):
                tomo.submit_once(backend,**args)
            with self.assertRaises(FileExistsError):
                tomo.submit_once(backend,**args)
            backend.client.submit_circuit_job.assert_called_once()
