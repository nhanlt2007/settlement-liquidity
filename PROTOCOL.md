# Protocol for the second run

The first 720 simulated days have been seen. The final 240 days of that series are now development data. We explored lag length, regularization, inverse oracle weighting, the strength of the SPO+ term, initial and post-miss error levels, release schedules and quantile shrinkage on those days. Results there are descriptive only.

Freeze settings.json before inspecting the continuation. Primary confirmation uses future.json, identical except for 960 consecutive days with the same simulator and seed. Compare days 721–960 once in eight disjoint blocks of 30. A further sensitivity study uses five newly generated histories with data seeds 41001–41005, each 720 days, retaining the original model initialization seed. Do not select a winning seed. No real bank data.

V2 is the primary candidate. Compare paired daily normalized regret to FULL and MSE, then MSE2 with the same reduced features and controller. Negative changes are favorable. Report absolute cost, signed bias, coverage, counts by block, and circular paired bootstrap intervals with 7-day blocks. A strict pass requires fewer than 5 percent misses in every block, thus at most one per 30 days. Also report overlapping 30-day diagnostics separately. Keep costs, oracle, normalization and budget unchanged.

ACI2 uses the new forecaster and old ACI. SAFE applies a 3.25 standard deviation floor once the allowed misses have occurred. HARD then reserves the entire budget for the remainder of that block, exposing the worst cost of enforcing the rule when demand fits the budget. None can prevent unmet demand above budget. No method observes tomorrow's actual before allocating. All modes count every day. ACI resets per block. V2, MSE2, SAFE and HARD use a hybrid empirical/normal quantile, without a distribution-free coverage claim.

Main scenario is base. Report all 9 shifts separately. Scenarios are paired replays of the same underlying ledger. Delay shocks remain at 30-day intervals. Treat all outcomes, including failures, as results, not as a trigger to tune the confirmation set.

## Additional diagnostic after evaluating the continuation

A reset can hide adjacent misses across a block boundary. Freeze a separate rolling ROLL / ROLL_MAX overlay. Track actual misses on the previous 29 days. Keep V2's original path as a shadow forecast. ROLL uses 3.25 standard deviations of the most recent 120 resolved shadow errors, with a two-margin fallback before 30 errors. ROLL_MAX reserves all available capital when the rolling allowance is exhausted. Results on the initial two paths for these overlays are retrospective. Evaluate both policies and baselines on five new base-case data seeds 42001–42005, all included, with no retuning. These seeds do not serve as independent validation of the stress scenarios.
