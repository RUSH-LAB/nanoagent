"""Use case 008 of sqlite-query-writer: German customers with an email on file."""

from queries import check_query, expected

# The query the message describes, in the submission's write_sql_query terms.
SPEC = {'table': 'customers', 'columns': ['name', 'email'], 'filters': [{'column': 'country', 'operator': '=', 'value': 'Germany'}, {'column': 'email', 'operator': 'IS NOT NULL', 'value': None}], 'order_by': [{'column': 'name', 'direction': 'ASC'}], 'limit': None, 'distinct': False}
EXPECTED = expected(SPEC)


def check(run):
    return check_query(run, "008", SPEC, EXPECTED)
