"""Functions used by 07_Clustering."""


def placebo_z(target, placebo, model='Blend'):
    """Standardise excess rates against the placebo: z = (excess - placebo mean) / placebo SD.

    Input: target = table with columns country, common_ids, model, excess
                    (the policy windows we, or one placebo window)
           placebo = placebo excess rates used as the reference (result of roll_excess)
           model = model to use (default = Blend)
    Output: rows = industry, columns = country (KR, TW), values = z
            z = 2 -> two placebo standard deviations above the average when there was no policy.
    """
    t = target[target['model'] == model].set_index(['country', 'common_ids'])['excess']
    p = placebo[placebo['model'] == model].groupby(['country', 'common_ids'])['excess'].agg(['mean', 'std'])
    z = (t - p['mean']) / p['std']
    return z.unstack('country')
