"""Use case 005 of git-bisect-forensics."""

from culprit import check_culprits

EXPECTED = [('tests.test_core.CoreTest.test_column_mean',
  '03ad647c28',
  'bb16a6b310',
  ['8c70f2a618', '4cd555f6db', 'd1ecb6fcf2', '3adfe46107', 'dc784eaebc', '13af1d156a', '0ac3f4b1ff']),
 ('tests.test_core.CoreTest.test_column_total', 'fcb9e6500f', '76937c986b', []),
 ('tests.test_core.CoreTest.test_mean_empty',
  '42a310a93c',
  '1c4742afa9',
  ['5b0979ceb2', '3e9d225a1f', 'f49b5b7f66', '83cb9a980b', 'af2dc454df']),
 ('tests.test_table.TableTest.test_parse_header',
  '00013a0f6a',
  '5c485dc00b',
  ['0d92744ed9', '3bc2d6fbf0', 'c9c98d5b7c', '95c6dba4fc', '0ae814faf8', '96449af8c0', '7e16c24e05']),
 ('tests.test_table.TableTest.test_read_table',
  '00013a0f6a',
  '5c485dc00b',
  ['0d92744ed9', '3bc2d6fbf0', 'c9c98d5b7c', '95c6dba4fc', '0ae814faf8', '96449af8c0', '7e16c24e05'])]


def check(run):
    return check_culprits(run, EXPECTED)
