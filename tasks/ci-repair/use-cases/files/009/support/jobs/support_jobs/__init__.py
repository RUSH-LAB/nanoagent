def count_open(tickets):
    return sum(ticket["status"] == "open" for ticket in tickets)
