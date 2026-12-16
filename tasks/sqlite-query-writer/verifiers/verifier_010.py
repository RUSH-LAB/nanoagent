"""Use case 010 of sqlite-query-writer: cancelled orders of $75 or more, biggest first."""

from queries import check_query, expected

# The query the message describes, in the submission's write_sql_query terms.
SPEC = {'table': 'orders', 'columns': ['id', 'order_date', 'total_amount'], 'filters': [{'column': 'status', 'operator': '=', 'value': 'cancelled'}, {'column': 'total_amount', 'operator': '>=', 'value': 75}], 'order_by': [{'column': 'total_amount', 'direction': 'DESC'}], 'limit': None, 'distinct': False}
EXPECTED = expected(SPEC)


def check(run):
    return check_query(run, "010", SPEC, EXPECTED)
