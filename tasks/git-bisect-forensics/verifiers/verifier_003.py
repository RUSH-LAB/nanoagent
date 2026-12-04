"""Use case 003 of git-bisect-forensics."""

from culprit import check_culprits

EXPECTED = [('tests.test_reader.ReaderTest.test_comments',
  'd8c6f4df3b',
  'f272fa027d',
  ['c2b2cf9200',
   'b31cf4b5ff',
   '00d85b297b',
   '5cff318f85',
   '3765862c2d',
   'ed528cbd6d',
   '0b1d9478f7',
   '52c2396cf4',
   'b224ce06cf',
   'e82cf80978',
   '3aa9d3de7b',
   'fffca22590']),
 ('tests.test_reader.ReaderTest.test_get_bool', 'be42007873', '360c128ee7', []),
 ('tests.test_reader.ReaderTest.test_quoted_values',
  'f51a486a5a',
  'b92bb445cb',
  ['31f988c358',
   'd422e5cc5a',
   '1aa13b16fa',
   '125133893b',
   'c551fdd2f4',
   '0850ccd2c0',
   '50940fd0b4',
   '243d04f9e1']),
 ('tests.test_writer.WriterTest.test_round_trip', '5cff318f85', '00d85b297b', [])]


def check(run):
    return check_culprits(run, EXPECTED)
