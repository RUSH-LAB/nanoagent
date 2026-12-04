"""Use case 003 of lsh-ast-canonicalizer."""

from renamed import check_renamed

EXPECTED = {'inventory_canonical.py': 'class Inventory:\n'
                           '\n'
                           '    def __init__(var_0):\n'
                           '        var_0.items = {}\n'
                           '\n'
                           '    def func_0(var_0, var_1, var_2, var_3=1):\n'
                           '        if var_1 in var_0.items:\n'
                           "            var_0.items[var_1]['quantity'] += var_3\n"
                           '        else:\n'
                           '            var_0.items[var_1] = dict(price=var_2, quantity=var_3)\n'
                           '\n'
                           '    def func_1(var_0):\n'
                           "        return sum((var_4['price'] * var_4['quantity'] for var_4 in "
                           'var_0.items.values()))\n'
                           '\n'
                           'def func_2(var_5, var_6, var_3):\n'
                           '    for var_1 in var_6:\n'
                           '        var_5.add(var_1, price=1.0, quantity=var_3)\n'
                           '    return var_5.value()\n'
                           'var_7 = Inventory()\n'
                           "var_7.add('pen', 1.5, quantity=10)\n"
                           "print(func_2(var_7, ['pen', 'pad'], quantity=5))"}


def check(run):
    return check_renamed(run, "003", EXPECTED)
