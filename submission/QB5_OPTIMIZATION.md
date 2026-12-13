# LAGRANGE Measurement-Context Optimization

## Objective

Reduce the measurement-context dependence observed on QB5
during the five-party Mermin experiment while preserving
the numerical violation of the quantum biseparable bound.

## Experimental protocol

- 10 independent paired jobs
- 32 baseline and 32 optimized X/Y settings per job
- 512 shots per setting
- 327,680 total shots
- 60 ns timing shift on QB4
- Matched baseline and optimized configurations
- No post-selection
- Actual QPU execution time: 132.293941 seconds

The protocol and acceptance criteria were frozen before
execution in commit 5e60a7a.

## Results

| Metric | Baseline | Optimized |
|---|---:|---:|
| Mean Mermin score | 11.917578 | 11.875000 |
| Sample SD | 0.119159 | 0.147739 |
| Biseparable threshold | 11.313708 | 11.313708 |
| Pooled 95% lower bound | 11.780745 | 11.738167 |
| Challenge margin | 5.067743 | 3.799207 |
| QB5 context contrast | 0.043262 | 0.019287 |
| Significant Holm flags | 2 | 0 |
| Individual numerical violations | 9/10 | 8/10 |

The mean signed context contrast decreased by 55.42%.

The mean paired absolute contrast reduction was 0.017822,
with a 95% confidence interval of [0.000221, 0.035423].

The mean Mermin score change was -0.042578, with a
95% confidence interval of [-0.213324, 0.128168].

All predefined acceptance criteria passed.

## Scientific conclusion

The controlled timing modification reduced the targeted
measurement-context dependence while preserving the pooled
Mermin violation.

No significant context differences remained after Holm
correction across the 2,880 comparisons in the optimized arm.

However, the targeted residual contrast remained nonzero.
The experiment supports a timing-dependent hardware effect
but does not uniquely establish its microscopic mechanism
or prove unrestricted device independence.

The optimized protocol is an experimentally validated
hardware adjustment, not a loophole-free Bell test.

## Reproducibility

- [Raw measurements](../results/raw/qb5/paired/)
- [Per-job statistics](../results/processed/lagrange/qb5/paired_jobs.csv)
- [Statistical comparisons](../results/processed/lagrange/qb5/paired_stats.csv)
- [Summary](../results/processed/lagrange/qb5/paired_summary.csv)
- [Baseline diagnostics](../results/processed/lagrange/qb5/contexts_B.csv)
- [Optimized diagnostics](../results/processed/lagrange/qb5/contexts_F.csv)
- [Analysis implementation](../src/qb5_analysis.py)

![Paired comparison](../results/processed/lagrange/qb5/paired.png)

![Reference experiments](../results/processed/lagrange/qb5/reference.png)
