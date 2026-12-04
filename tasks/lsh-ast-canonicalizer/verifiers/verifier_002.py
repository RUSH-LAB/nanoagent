"""Use case 002 of lsh-ast-canonicalizer."""

from renamed import check_renamed

EXPECTED = {'kevin_lab4_canonical.py': 'def func_0(var_0):\n'
                            '    var_1 = 0\n'
                            '    var_2 = 0\n'
                            '    for var_3 in var_0:\n'
                            '        if var_3 > 0:\n'
                            '            var_1 += var_3\n'
                            '            var_2 += 1\n'
                            '    if var_2 == 0:\n'
                            '        return 0\n'
                            '    return var_1 / var_2\n'
                            'var_4 = [3, -1, 4, 0, 5]\n'
                            "print('Average:', func_0(var_4))",
 'maria_lab4_canonical.py': 'def func_0(var_0):\n'
                            '    var_1 = 0\n'
                            '    var_2 = 0\n'
                            '    for var_3 in var_0:\n'
                            '        if var_3 > 0:\n'
                            '            var_1 += var_3\n'
                            '            var_2 += 1\n'
                            '    if var_2 == 0:\n'
                            '        return 0\n'
                            '    return var_1 / var_2\n'
                            'var_4 = [3, -1, 4, 0, 5]\n'
                            "print('Average:', func_0(var_4))"}


def check(run):
    return check_renamed(run, "002", EXPECTED)
