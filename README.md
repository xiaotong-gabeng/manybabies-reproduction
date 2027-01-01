# Do infants look longer during infant-directed speech?

[Interactive results](https://xiaotong-gabeng.github.io/manybabies-reproduction/) · [Group estimates](docs/groups.csv) · [Model results](docs/results.json) · [Study](https://doi.org/10.1177/2515245919900809)

**A Python reproduction of ManyBabies 1.** Using the consortium’s processed pairs of looking-time trials, this analysis recovered the overall preference reported in the study. The pooled standardized difference was **0.3535** with a **95% confidence interval of 0.2885 to 0.4184**. The original effect, interval and z statistic all match at the published precision.

![Published estimate 0.35 [0.29, 0.42], reproduced 0.353 [0.289, 0.418], paired data only 0.343 [0.276, 0.409].](docs/comparison.svg)

## Reproduction targets

The experiment compared attention during recordings of infant-directed speech (IDS) and adult-directed speech (ADS). A positive contrast means longer looking during IDS. The original study included infants aged 3–15 months and used head-turn preference, central fixation and eye tracking.

| Quantity | Published, p. 39 | Recomputed |
|---|---:|---:|
| Groups entering the model | 108 | 108 |
| Standardized mean difference, d<sub>z</sub> | 0.35 | 0.35348 |
| 95% confidence interval | [0.29, 0.42] | [0.28853, 0.41843] |
| z statistic | 10.67 | 10.66715 |
| Positive individual differences in the full file | 1,373 / 2,329 | 1,373 / 2,329 |
| Corresponding percentage | 58.95% | 58.95% |

## What happens to incomplete pairs?

Of 19,603 rows, **11,799** contain a complete difference. Of 2,329 infants in the file, **2,177** have at least one complete pair. The original descriptive calculation counts all 2,329 in the denominator. Restricting it to the 2,177 infants with data changes the percentage with positive differences from **58.95% to 63.07%**. Infants without a measurable difference have unknown preferences. The second percentage describes a selected subset.

The model has a separate eligibility step. Of 151 candidate groups from 67 labs, 108 groups from 65 labs reach the original minimum size. The code counts distinct infant IDs for eligibility and variance, while omitting missing means from the effect. This distinction matters for both inclusion and weighting.

| Counting rule | Labs | Groups | Infants counted | With usable pairs | Pooled effect |
|---|---:|---:|---:|---:|---:|
| Original analysis | 65 | 108 | 2,179 | 2,054 | 0.3535 |
| Require a complete pair for both counts | 62 | 102 | 2,004 | 2,004 | 0.3426 |

**Sensitivity analysis.** Requiring at least ten infants with a complete pair per group removed six groups and changed the estimate by −0.0109. Separately, omitting each contributing lab in turn and refitting the original model produced estimates between **0.3357 and 0.3696**. This range measures sensitivity to individual labs. It does not quantify sampling uncertainty. Both checks are exploratory additions to the reproduction.

## Computation

1. Check the SHA-256 digest of the [pinned processed CSV](https://github.com/manybabies/mb1-analysis-public/blob/dc3eb5b3578057096d337203635c0759d2fc04b6/processed_data/03_data_diff_main.csv). Validate every available difference against IDS minus ADS and reject duplicate complete stimulus pairs.
2. Average paired differences within each infant before computing group summaries. This gives each contributing infant one mean, even if some completed more trials.
3. Follow the [manuscript analysis](https://github.com/manybabies/mb1-analysis-public/blob/dc3eb5b3578057096d337203635c0759d2fc04b6/paper/mb1-paper.Rmd#L518-L560). Group by lab, age band, method and North American English classification. Divide the mean infant difference by the sample standard deviation of those differences.
4. Use the [published code’s variance convention](https://github.com/manybabies/mb1-analysis-public/blob/dc3eb5b3578057096d337203635c0759d2fc04b6/helper/ma_helper.R#L1-L3), **v = (2 + d²/4) / n**. Retain groups with n ≥ 10 and a defined effect.
5. Fit an intercept-only random-effects model. Solve the restricted maximum likelihood (REML) score equation for between-group variance τ². Weight each group by 1 / (v + τ²). Form a normal 95% interval using the reciprocal square root of the sum of weights as the standard error.

[analysis.py](analysis.py) uses the Python standard library. [verify_reml.py](verify_reml.py) separately minimizes the restricted negative log likelihood using SciPy. It checks the variance component within 0.0000001 for the two counting rules and 65 lab omissions. All 67 fits passed.

## Run the analysis

Python 3.11+ is recommended. The first command reads the versioned input over HTTPS into memory. For a downloaded copy, use `python analysis.py --input PATH_TO_CSV`. The nine tests can also run offline against the committed aggregates and synthetic examples.

```sh
python analysis.py
python chart.py
python -m unittest -v
python -m http.server 8000 --bind 127.0.0.1 --directory docs
```

Open [the local explorer](http://127.0.0.1:8000/). For the optional numerical cross-check, run the following in a separate environment with Python 3.13.

```sh
python -m pip install scipy==1.18.1
python verify_reml.py
```

The CSV contains group-level age bands, method, counts, effects and sampling variances. The JSON stores the sample audit, two fits and sorted lab-omission estimates. No participant records or lab identifiers are redistributed. Aggregates suffice to recompute both pooled estimates. Lab omissions require the versioned source file.

## Scope and attribution

This is a computational reproduction of the overall meta-analysis and descriptive preference count. It starts after the original team’s preprocessing and does not rerun their raw exclusions, moderator models or trial-level mixed models. Several groups can come from one lab. The original model treats group estimates as independent, and the omission check does not correct potential dependence. Looking time measures attention in this task. It cannot by itself establish later language learning.

The ManyBabies Consortium (2020). [Quantifying sources of variability in infancy research using the infant-directed-speech preference](https://doi.org/10.1177/2515245919900809). *Advances in Methods and Practices in Psychological Science, 3*(1), 24–52. [Public code and data](https://github.com/manybabies/mb1-analysis-public) · [Study materials](https://osf.io/re95x/).

Independent student portfolio project completed with AI assistance for programming, testing and writing. The consortium conducted the original experiment. No new participants were recruited.
