"""Use case 001 of sqlite-query-writer: books with Guide in the title, at least $15.50 and under 100 in stock, cheapest five."""

from queries import check_query, expected

# The query the message describes, in the submission's write_sql_query terms.
SPEC = {'table': 'books', 'columns': ['title', 'price', 'stock'], 'filters': [{'column': 'price', 'operator': '>=', 'value': 15.5}, {'column': 'stock', 'operator': '<', 'value': 100}, {'column': 'title', 'operator': 'LIKE', 'value': '%Guide%'}], 'order_by': [{'column': 'price', 'direction': 'ASC'}, {'column': 'title', 'direction': 'ASC'}], 'limit': 5, 'distinct': False}
EXPECTED = expected(SPEC)


def check(run):
    return check_query(run, "001", SPEC, EXPECTED)
