"""Exact, dependency-free scenario calculations. No network or file mutations."""
from __future__ import annotations

import argparse
import json
from decimal import Decimal, localcontext
from fractions import Fraction
from pathlib import Path


def number(value, name, *, positive=False, share=False):
    if isinstance(value, bool) or value is None:
        raise ValueError(f'{name}: expected a finite decimal')
    try:
        result = Fraction(str(value))
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError(f'{name}: expected a finite decimal') from exc
    if result < 0 or (positive and result == 0) or (share and result > 1):
        raise ValueError(f'{name}: out of range')
    return result


def required(data, names):
    missing = set(names) - data.keys()
    if missing:
        raise ValueError('Missing fields: ' + ', '.join(sorted(missing)))


def validate_keys(data, allowed):
    unknown = data.keys() - set(allowed) - {'mode'}
    if unknown:
        raise ValueError('Unknown fields: ' + ', '.join(sorted(unknown)))


def ratio(numerator, denominator):
    return numerator / denominator if denominator else None


def unit(data):
    """Margin is contribution BEFORE advertising, not accounting net profit."""
    required(data, ['budget', 'cpc', 'cr', 'aov', 'margin'])
    validate_keys(data, ['budget', 'cpc', 'cr', 'aov', 'margin', 'capacity'])
    budget = number(data['budget'], 'budget')
    cpc = number(data['cpc'], 'cpc', positive=True)
    aov = number(data['aov'], 'aov')
    margin = number(data['margin'], 'margin', share=True)
    if not isinstance(data['cr'], list) or not data['cr']:
        raise ValueError('cr: expected a nonempty array of sequential shares')
    conversion = Fraction(1)
    for i, value in enumerate(data['cr']):
        conversion *= number(value, f'cr[{i}]', share=True)
    clicks = budget / cpc
    potential = clicks * conversion
    sales = potential
    if 'capacity' in data:
        sales = min(potential, number(data['capacity'], 'capacity'))
    revenue = sales * aov
    contribution = revenue * margin
    return {
        'clicks': clicks, 'conversion': conversion,
        'potential_sales': potential, 'served_sales': sales,
        'unserved_sales': potential - sales, 'revenue': revenue,
        'contribution_before_ads': contribution,
        'contribution_after_ads': contribution - budget,
        'cpa_served': ratio(budget, sales),
        'roas': ratio(revenue, budget),
        'break_even_cpa_before_other_costs': aov * margin,
        'break_even_cpc_uncapped': aov * margin * conversion,
    }


def vat(data):
    required(data, ['gross', 'rate'])
    validate_keys(data, ['gross', 'rate'])
    gross = number(data['gross'], 'gross')
    rate = number(data['rate'], 'rate', share=True)
    net = gross / (1 + rate)
    return {'net': net, 'tax': gross - net, 'gross': gross}


def media(data):
    required(data, ['budget', 'cpm', 'ctr', 'cr'])
    validate_keys(data, ['budget', 'cpm', 'ctr', 'cr', 'frequency'])
    budget = number(data['budget'], 'budget')
    cpm = number(data['cpm'], 'cpm', positive=True)
    ctr = number(data['ctr'], 'ctr', share=True)
    cr = number(data['cr'], 'cr', share=True)
    impressions = budget / cpm * 1000
    clicks = impressions * ctr
    conversions = clicks * cr
    result = {'impressions': impressions, 'clicks': clicks,
              'conversions': conversions, 'cpa': ratio(budget, conversions)}
    if 'frequency' in data:
        frequency = number(data['frequency'], 'frequency', positive=True)
        if frequency < 1:
            raise ValueError('frequency: must be at least 1')
        result['modeled_reach'] = impressions / frequency
    return result


def calculate(data):
    if not isinstance(data, dict):
        raise ValueError('Input must be a JSON object')
    modes = {'unit': unit, 'vat': vat, 'media': media}
    mode = data.get('mode')
    if not isinstance(mode, str) or mode not in modes:
        raise ValueError('mode: expected unit, vat or media')
    return modes[mode](data)


def render(value):
    if value is None:
        return None
    with localcontext() as context:
        context.prec = max(40, len(str(abs(value.numerator))) + 20)
        decimal = Decimal(value.numerator) / Decimal(value.denominator)
        return {'exact': str(value), 'display': format(decimal, '.2f')}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path, help='JSON file, decimals preferably as strings')
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding='utf-8-sig'))
        result = calculate(data)
    except (OSError, ValueError) as exc:
        parser.exit(2, f'Error: {exc}\n')
    print(json.dumps({key: render(value) for key, value in result.items()},
                     ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
