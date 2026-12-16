"""Use case 005 of sqlite-query-writer: each author with a book from 2020 or later, once."""

from queries import check_query, expected

# The query the message describes, in the submission's write_sql_query terms.
SPEC = {'table': 'books', 'columns': ['author_id'], 'filters': [{'column': 'published_year', 'operator': '>=', 'value': 2020}], 'order_by': [{'column': 'author_id', 'direction': 'ASC'}], 'limit': None, 'distinct': True}
EXPECTED = expected(SPEC)


def check(run):
    return check_query(run, "005", SPEC, EXPECTED)
