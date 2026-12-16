"""Use case 009 of sqlite-query-writer: customers with a shipped order of more than $160, each once."""

from queries import check_query, expected

# The query the message describes, in the submission's write_sql_query terms.
SPEC = {'table': 'orders', 'columns': ['customer_id'], 'filters': [{'column': 'status', 'operator': '=', 'value': 'shipped'}, {'column': 'total_amount', 'operator': '>', 'value': 160}], 'order_by': [{'column': 'customer_id', 'direction': 'DESC'}], 'limit': None, 'distinct': True}
EXPECTED = expected(SPEC)


def check(run):
    return check_query(run, "009", SPEC, EXPECTED)
