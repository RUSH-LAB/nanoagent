"""Use case 002 of sqlite-query-writer: Canadian customers with no email on file."""

from queries import check_query, expected

# The query the message describes, in the submission's write_sql_query terms.
SPEC = {'table': 'customers', 'columns': ['name', 'country'], 'filters': [{'column': 'country', 'operator': '=', 'value': 'Canada'}, {'column': 'email', 'operator': 'IS NULL', 'value': None}], 'order_by': [{'column': 'name', 'direction': 'ASC'}], 'limit': None, 'distinct': False}
EXPECTED = expected(SPEC)


def check(run):
    return check_query(run, "002", SPEC, EXPECTED)
