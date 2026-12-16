"""Use case 008 of event-order-planner: the tasks told in the prompt, one of which waits on something the person does
not name as a task (the topsoil delivery)."""

from ordering import answer, check_answer

# The tasks and what each comes after, as the prompt tells them.
TASKS = {
    "clearing the old beds": [],
    "laying the patio": ["clearing the old beds"],
    "building the raised beds": ["laying the patio"],
    "putting in the drip irrigation": ["building the raised beds"],
    "planting": ["putting in the drip irrigation", "the topsoil delivery"],
}
EXPECTED = answer(TASKS)


def check(run):
    return check_answer(run, TASKS, EXPECTED)
