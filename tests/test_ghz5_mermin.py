import unittest
from math import sqrt,log
from unittest.mock import Mock, patch
from tempfile import TemporaryDirectory
from pathlib import Path

from src.ghz5_mermin import (ideal_checks,score,penalty,BOUND,OUT,SIGNS,
                             audit,dispatch,read)


class MerminTests(unittest.TestCase):
    def test_vertices_frame_and_coefficients(self):
        ideal_checks()
        self.assertEqual(len(SIGNS),16)
        self.assertEqual(sum(SIGNS.values()),-4)
        counts={s:{'00000' if a==1 else '00001':512} for s,a in SIGNS.items()}
        self.assertEqual(score(counts)[0],16)
        counts['XXXXX']={'00001':511}
        with self.assertRaises(ValueError):
            score(counts)
        del counts['XXXXX']
        with self.assertRaises(ValueError):
            score(counts)

    def test_retrospective(self):
        rows,s,_=audit(True)
        self.assertEqual(s['mean'],12.05859375)
        self.assertAlmostEqual(s['sample_sd'],.12385543698535537)
        self.assertAlmostEqual(s['margin'],6.014150602878369)
        self.assertAlmostEqual(s['pooled_lower95'],11.921760542372201)
        self.assertEqual(s['individual_passes'],10)
        for r in rows:
            self.assertAlmostEqual(r['lower95'],r['score']-penalty(1))

    def test_frozen_protocol(self):
        protocol=read(OUT/'protocol.json')
        self.assertEqual(protocol['threshold'],BOUND)
        self.assertEqual(len({tuple(b['order']) for b in protocol['blocks']}),10)
        for b in protocol['blocks']:
            self.assertEqual(sorted(b['order']),sorted('T_'+s for s in SIGNS))
        self.assertAlmostEqual(penalty(10),sqrt(32*log(20)/(512*10)))

    def test_ambiguous_dispatch(self):
        b=Mock()
        b.client.submit_circuit_job.side_effect=TimeoutError
        with TemporaryDirectory() as d:
            folder=Path(d)/'trial'
            job=Mock(circuits=[])
            with self.assertRaises(TimeoutError):
                dispatch(b,job,folder,set())
            with self.assertRaises(FileExistsError):
                dispatch(b,job,folder,set())
            b.client.submit_circuit_job.assert_called_once()
