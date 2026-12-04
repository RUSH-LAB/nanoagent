"""Use case 004 of git-bisect-forensics."""

from culprit import check_culprits

EXPECTED = [('tests.test_slug.SlugTest.test_initials',
  'cc05d6dda8',
  '81166bc628',
  ['3dbc112542', '6f68bc1d8c', '500c7fc7c4', '143447aed3', '45962ecbb6', '5bc7f97f55', 'a955d4f3f3']),
 ('tests.test_slug.SlugTest.test_max_length', '84c4940730', 'b8454ee94d', []),
 ('tests.test_slug.SlugTest.test_unicode',
  'c87b208610',
  '0dd06717ff',
  ['7f4a3339f6', 'adcbeb1f2d', 'a0d679778a', '688ec0865e', '9ad0980d3f']),
 ('tests.test_unique.UniqueTest.test_unique_slug',
  '06ca62d1cd',
  '272c2b0bc3',
  ['5310955b4d', 'c777aeb6c9', 'b116320091', '0b80bc540d', '003e856b4f', 'dc42a133f0', 'e9d966a7c5'])]


def check(run):
    return check_culprits(run, EXPECTED)
