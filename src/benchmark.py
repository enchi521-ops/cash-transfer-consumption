"""Functions used by 06_Benchmark. They bundle the calculations of 05 (src.counterfactual) for reuse."""
import pandas as pd

from src.common import COMMON, H1
from src.counterfactual import (ALL, add_blend, gap_of, rmse, roll_excess, roll_gap, run_placebo, run_windows,
                                to_period, window_excess)


def excess_with_placebo(panel, windows, origins, industries=COMMON):
    """Compute the industry excess rates of the policy and placebo windows in one call (05, Sections 3-4).

    Input: table after add_model_features, windows = policy window table, origins = placebo settings,
           industries = industries to use (default = the 11 common industries)
    Output: (we, rw)
            we = window_excess result of the policy windows (6 models including Blend)
            rw = roll_excess result of the placebo windows
    """
    res = add_blend(run_windows(panel, windows, industries))
    roll = add_blend(run_placebo(panel, origins, industries))
    return window_excess(to_period(res, ALL)), roll_excess(roll, ALL)


def gap_band(we, rw, industries=H1):
    """Put the placebo range and RMSE of the gap next to the policy-window gap (05, Sections 4 and 6).

    Input: result of excess_with_placebo (we, rw), industries = industries in the gap (default = H1)
    Output: rows = (country, model), columns = policy_gap, placebo_min, placebo_max, placebo_rmse, outside
            (outside = True when the policy gap lies outside the placebo range)
            The smaller the placebo RMSE, the closer the model gets the gap to 0 when there is no policy,
            i.e. the more reliable it is for judging the gap.
    """
    policy = gap_of(we, industries).xs('policy')
    band = roll_gap(rw, industries).groupby(['country', 'model'])['gap'].agg(['min', 'max', rmse])
    out = pd.DataFrame({'policy_gap': policy, 'placebo_min': band['min'],
                        'placebo_max': band['max'], 'placebo_rmse': band['rmse']})
    out['outside'] = (out['policy_gap'] > out['placebo_max']) | (out['policy_gap'] < out['placebo_min'])
    return out


def window_amount(res):
    """Excess amount of the whole window = actual total - forecast total (by model). Half bundles are dropped.

    Input: result of run_windows or run_placebo (after add_blend) for series whose value is an amount
    Output: Series, index = model, value = excess amount (same unit as value)
    """
    per = to_period(res, ALL)
    total = per.groupby('model', sort=False)[['actual', 'pred']].sum()
    return total['actual'] - total['pred']
