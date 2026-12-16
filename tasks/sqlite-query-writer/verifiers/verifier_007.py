"""Use case 007 of sqlite-query-writer: out-of-stock books published before 2015, newest first."""

from queries import check_query, expected

# The query the message describes, in the submission's write_sql_query terms.
SPEC = {'table': 'books', 'columns': ['title', 'published_year'], 'filters': [{'column': 'stock', 'operator': '=', 'value': 0}, {'column': 'published_year', 'operator': '<', 'value': 2015}], 'order_by': [{'column': 'published_year', 'direction': 'DESC'}, {'column': 'title', 'direction': 'ASC'}], 'limit': None, 'distinct': False}
EXPECTED = expected(SPEC)


def check(run):
    return check_query(run, "007", SPEC, EXPECTED)
