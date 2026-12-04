"""Use case 001 of lsh-ast-canonicalizer."""

from renamed import check_renamed

EXPECTED = {'word_count_canonical.py': 'import sys\n'
                            '\n'
                            'def func_0(var_0):\n'
                            '    var_1 = {}\n'
                            '    with open(var_0) as var_2:\n'
                            '        for var_3 in var_2:\n'
                            '            for var_4 in var_3.lower().split():\n'
                            "                var_4 = var_4.strip('.,!?')\n"
                            '                if var_4:\n'
                            '                    var_1[var_4] = var_1.get(var_4, 0) + 1\n'
                            '    return var_1\n'
                            '\n'
                            'def func_1(var_1, var_5=10):\n'
                            '    var_6 = sorted(var_1.items(), key=lambda var_7: var_7[1], reverse=True)\n'
                            '    return var_6[:var_5]\n'
                            "if __name__ == '__main__':\n"
                            '    try:\n'
                            '        var_8 = func_0(sys.argv[1])\n'
                            '    except FileNotFoundError as var_9:\n'
                            "        print('cannot read', var_9)\n"
                            '        sys.exit(1)\n'
                            '    for var_4, var_10 in func_1(var_8):\n'
                            "        print(f'{var_4}: {var_10}')"}


def check(run):
    return check_renamed(run, "001", EXPECTED)
