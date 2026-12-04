"""Use case 004 of lsh-ast-canonicalizer."""

from renamed import check_renamed

EXPECTED = {'report_canonical.py': 'import statistics as stats\n'
                        'from collections import Counter\n'
                        '\n'
                        'def func_0():\n'
                        '    var_0 = func_1()\n'
                        '    print(func_2(var_0))\n'
                        '\n'
                        'def func_2(var_0):\n'
                        '    var_1 = 0\n'
                        '    for var_2 in var_0:\n'
                        '        if var_2 > var_1:\n'
                        '            var_1 = var_2\n'
                        '    var_3 = Counter(var_0).most_common(1)\n'
                        "    return {'max': var_1, 'median': stats.median(var_0), 'mode': var_3[0][0]}\n"
                        '\n'
                        'def func_1():\n'
                        '    return [72, 85, 85, 90, 64]\n'
                        'func_0()'}


def check(run):
    return check_renamed(run, "004", EXPECTED)
