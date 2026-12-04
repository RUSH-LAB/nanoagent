"""Use case 001 of git-bisect-forensics."""

from culprit import check_culprits

EXPECTED = [('tests.test_core.CoreTest.test_add_tax',
  'dbd9009f36',
  '05e9a244d0',
  ['519bbe77b8', 'b4a55fe1ad', '89bea1bf84', '59560bca90', '00ead63bee', 'd9fd1b2f84', '140b9f5cdc']),
 ('tests.test_core.CoreTest.test_format_cents',
  '25c6326853',
  '8cfd6584d6',
  ['a90d860023', 'e24fffec15', '162d792762', '86010f5dde', '995862f690', '798c19e01d']),
 ('tests.test_core.CoreTest.test_split_evenly', 'a6651ef68f', 'c91f07fba8', []),
 ('tests.test_fx.FxTest.test_convert',
  '1e57d27a5d',
  'de08c6408b',
  ['a875ab09ed', 'db24f9450a', 'bf78f44df7', '503f8b8772', 'bacac2dcdf', '5703eac355'])]


def check(run):
    return check_culprits(run, EXPECTED)
