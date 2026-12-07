"""Use case 004 of sqlite-query-writer: authors from outside the US, by country then name."""

from queries import check_query, expected

# The query the message describes, in the submission's write_sql_query terms.
SPEC = {'table': 'authors', 'columns': ['name', 'country'], 'filters': [{'column': 'country', 'operator': '!=', 'value': 'USA'}], 'order_by': [{'column': 'country', 'direction': 'ASC'}, {'column': 'name', 'direction': 'ASC'}], 'limit': None, 'distinct': False}
EXPECTED = expected(SPEC)


def check(run):
    return check_query(run, "004", SPEC, EXPECTED)
