"""Use case 002 of git-bisect-forensics."""

from culprit import check_culprits

EXPECTED = [('tests.test_core.CoreTest.test_day_of_year',
  'a1993c8a78',
  '1aaafd7b68',
  ['fdd344f063', '00be8ef391', 'a697f1abd3', '5c49493a99']),
 ('tests.test_core.CoreTest.test_is_leap', '871bad6573', 'a118700e52', []),
 ('tests.test_dates.DatesTest.test_parse_iso',
  'f0debd787d',
  '437c67ce6a',
  ['ed79cdd5fd', 'f982b70e68', '62af55a540', 'bba252369a', '740016be17', 'e9327a8ef5', 'bdf262452e']),
 ('tests.test_dates.DatesTest.test_weekday',
  'ae150d8f07',
  'b04747d7d1',
  ['3eca4f5395', 'a3408e0880', 'ad7e749f76', '0ba90fe02c', '0bf35a4894'])]


def check(run):
    return check_culprits(run, EXPECTED)
