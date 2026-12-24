"""Use case 003 of sqlite-query-writer: pending orders over $100, oldest ten."""

from queries import check_query, expected

# The query the message describes, in the submission's write_sql_query terms.
SPEC = {'table': 'orders', 'columns': ['id', 'order_date', 'total_amount'], 'filters': [{'column': 'status', 'operator': '=', 'value': 'pending'}, {'column': 'total_amount', 'operator': '>', 'value': 100}], 'order_by': [{'column': 'order_date', 'direction': 'ASC'}, {'column': 'id', 'direction': 'ASC'}], 'limit': 10, 'distinct': False}
EXPECTED = expected(SPEC)


def check(run):
    return check_query(run, "003", SPEC, EXPECTED)
