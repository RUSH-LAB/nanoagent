---
name: plan-event-order
description: Put a list of tasks with prerequisites in an order that does every task after all the tasks it depends on, or say that no such order exists.
---

# Ordering tasks by their prerequisites

Someone has a list of tasks, each possibly depending on others that must be done first: a project tool's export (a `Depends on` column), a checklist whose items say what they come `after`, or a few tasks described in a message. You give them an order to do the tasks in.

## The tasks and their prerequisites

- The tasks are exactly those on the list: every row of an export, every item of a checklist, every task the message names as one to do. Other columns (owner, status) do not change the order.
- A task's prerequisites are the tasks it depends on or comes after. Each must come somewhere before it, not necessarily right before.
- Every prerequisite must itself be a task on the list. If a task depends on something that is not on the list (something the person did not name as a task, a typo, a deleted row), the list cannot be ordered as it stands: never drop that prerequisite, and never add it as a new task.
- If prerequisites go round in a circle (A after B, B after C, C after A, or a task after itself), no order can satisfy them.

## The order

Find an order that holds every task exactly once, each after all of its prerequisites (for example, repeatedly take a task whose prerequisites are all already placed). When several orders work, any of them is right. When none can (a circle, or a prerequisite missing from the list), say so and say which tasks cause it, so the person can fix the list.

## Output format

Explain briefly, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own. When an order exists, the first line is `Order: possible`, followed by one line per task in your order, numbered from 1: the number, a full stop, a space and the task's name as the list or message names it (capitalization is not checked). When no order exists, the answer is the single line `Order: impossible`. For example:

```
<answer>
Order: possible
1. Set the date
2. Book the venue
3. Send the invitations
</answer>
```
