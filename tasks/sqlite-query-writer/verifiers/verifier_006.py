"""Use case 006 of sqlite-query-writer: books with more than 100 copies in stock, most first."""

from queries import check_query, expected

# The query the message describes, in the submission's write_sql_query terms.
SPEC = {'table': 'books', 'columns': ['title', 'stock'], 'filters': [{'column': 'stock', 'operator': '>', 'value': 100}], 'order_by': [{'column': 'stock', 'direction': 'DESC'}, {'column': 'title', 'direction': 'ASC'}], 'limit': None, 'distinct': False}
EXPECTED = expected(SPEC)


def check(run):
    return check_query(run, "006", SPEC, EXPECTED)
