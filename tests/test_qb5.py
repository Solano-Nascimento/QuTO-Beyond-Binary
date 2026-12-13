import unittest

import numpy as np

from src import qb5_analysis as qa, qb5_controls as qc


class Study(unittest.TestCase):
    def test_reference(self):
        qc.reference_checks(qc.references())
        plan=qa.read(qc.OUT/'references.json')
        qc.check_schedules(plan['schedules'])
        self.assertEqual(len(set(b['sha256'] for b in plan['blocks'])),10)

    def test_identity(self):
        a=np.eye(32)
        np.testing.assert_array_equal(qa.independent(a),a)
        f=qa.folds(np.array([a]*10))
        self.assertTrue((f.prediction_tv==0).all())
        self.assertTrue((f.inverse_tv==0).all())

    def test_reorder(self):
        for family,expected in [('Cluster-5',.58359375),('GHZ-5',.72861328125)]:
            data,passes=qa.witness_data(family)
            self.assertAlmostEqual((data*passes).sum(axis=(1,2)).mean()-1,expected)
        mats=qa.matrices()
        self.assertEqual(qa.correlations(mats.mean(0)).iloc[0].pair,'QB4-QB5')

    def test_reference_return(self):
        results=qa.load_stage('references')
        self.assertEqual(len(results),10)
        df,stats=qa.ref_stats(results)
        np.testing.assert_allclose(df['0Op']-df['0Om'],df.phase)
        self.assertEqual(len(stats),14)
