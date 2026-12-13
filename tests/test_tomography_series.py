"""Offline regression checks for the fixed, pilot-excluded campaign."""
import unittest
from unittest.mock import patch, Mock
from tempfile import TemporaryDirectory
from pathlib import Path
from statistics import mean, stdev
from math import sqrt

from src import tomography_series as campaign


class Confirmation(unittest.TestCase):
    def test_pilot_reproduces_but_is_excluded(self):
        pilot = campaign.t.ARCHIVE
        counts = campaign.t.validated_counts(pilot)
        stats = campaign.t.compare(counts, campaign.t.LOCK)
        self.assertAlmostEqual(stats['linear_F'],.7993842230902777)
        self.assertAlmostEqual(campaign.elapsed(pilot),49.965088)
        with self.assertRaisesRegex(ValueError,'duplicate'):
            campaign.verify(pilot,set())

    def test_unfavorable_run_kept(self):
        scores = [.45] + [.8]*9
        rows = [dict(job_id=str(i),linear_F=f,lower95=f-campaign.PENALTY,
                     seconds=50,projected_F=f,witness=.6,difference=f-.6)
                for i,f in enumerate(scores)]
        stats = campaign.summarize(rows)
        self.assertEqual(stats['certified_runs'],9)
        self.assertEqual(stats['sample_sd'],stdev(scores))
        self.assertEqual(stats['mean'],mean(scores))
        self.assertAlmostEqual(stats['paired_mean'],mean(scores)-.6)
        self.assertAlmostEqual(stats['pooled_lower95'],mean(scores)-campaign.PENALTY/sqrt(10))
        for bad in (rows[:-1],rows[:-1]+[rows[0]],rows[:-1]+[dict(rows[0],job_id=campaign.PILOT)]):
            with self.assertRaises(ValueError):
                campaign.summarize(bad)

    def test_stop_before_budget_overrun_or_duplicate(self):
        with TemporaryDirectory() as d, patch.object(campaign,'RAW',Path(d)/'jobs'), \
             patch.object(campaign.t,'submit_once',side_effect=map(str,range(10))) as send, \
             patch.object(campaign.t,'collect'), \
             patch.object(campaign,'verify',return_value=({'seconds':61},{})):
            kwargs = dict(seconds=600,active_shots=0,project_verified=True,
                          no_duplicate=True,authorized=True)
            with self.assertRaisesRegex(ValueError,'budget'):
                campaign.execute(Mock(),**kwargs)
            self.assertEqual(send.call_count,9)
            with self.assertRaises(FileExistsError):
                campaign.execute(Mock(),**kwargs)
            self.assertEqual(send.call_count,9)
