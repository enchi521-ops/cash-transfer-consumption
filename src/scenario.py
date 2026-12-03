"""Functions used by 08_Scenario."""
import pandas as pd
from sklearn.linear_model import LinearRegression

# How far the Korean coupon could be used in each industry (research proposal, Table 5.1):
# 1 = mostly usable, 0.5 = partly usable, 0 = not usable
USABLE = pd.Series({
    'Restaurants': 1, 'Supermarkets': 1, 'Convenience stores': 1,
    'Department stores': 0, 'Hypermarkets': 0, 'Non-store retail': 0, 'Online total': 0,
    'Fuel': 0.5, 'Clothing': 0.5, 'Electronics & telecom': 0.5, 'Pharmacy & cosmetics': 0.5,
}, name='u')


def placebo_shift(target, placebo, model='Blend'):
    """Subtract the placebo mean from the excess rate: adjusted excess = excess - placebo mean.

    Input: target = table with columns country, common_ids, model, excess
                    (the policy windows we, or one placebo window)
           placebo = placebo excess rates used as the reference (result of roll_excess)
           model = model to use (default = Blend)
    Output: rows = industry, columns = country (KR, TW), values = adjusted excess (percentage points)
            Same as placebo_z in 07 without the division by the standard deviation.
    """
    t = target[target['model'] == model].set_index(['country', 'common_ids'])['excess']
    p = placebo[placebo['model'] == model].groupby(['country', 'common_ids'])['excess'].mean()
    return (t - p).unstack('country')


def restriction_slope(R, u=USABLE):
    """Regress the country difference (Korea - Taiwan) on the usability u and return the slope delta.

    Input: R = result of placebo_shift (rows = industry, columns = KR, TW)
           u = usability of the coupon by industry (default = USABLE)
    Output: dict  delta     = slope (how many points the Korea - Taiwan difference grows when u goes 0 -> 1)
                  intercept = Korea - Taiwan difference for industries with u = 0
                  R2        = share of the country difference explained by u
    """
    X = u.loc[R.index].to_frame()
    y = R['KR'] - R['TW']
    model = LinearRegression().fit(X, y)
    return {'delta': model.coef_[0], 'intercept': model.intercept_, 'R2': model.score(X, y)}


def shift_by_rule(base, delta, sign, u=USABLE):
    """Add or remove the restriction component from an industry pattern: base + sign x delta x (u - mean u).

    Input: base = adjusted excess by industry (Series), delta = delta from restriction_slope
           sign = +1 (add the restriction, scenario B) or -1 (remove it, scenario C)
    Output: Series with the same index as base
            Because the mean of u is subtracted, the 11-industry mean does not change:
            only the composition changes, and the total is set separately.
    """
    uu = u.loc[base.index]
    return base + sign * delta * (uu - uu.mean())
