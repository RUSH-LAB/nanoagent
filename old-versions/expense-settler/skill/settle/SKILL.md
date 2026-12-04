---
name: settle
description: Settles a bundled expense group with the fewest possible payments. Use it when asked to settle a group.
---

# Settle

## Job

Settle a bundled expense group using the fewest possible payments. After the settlement, every member's balance must be exactly zero.

## Working from the prompt

You are given the case's data in plain English in the prompt. Use that data; you do not have the original plugin's tools. You may use a shell, Python, or any other calculation tool you like.

Work in whole cents. All balances and payments are whole cents.

## Balances

For each expense, compute what each person who shared the item owes. If the prompt states an allocation rule, follow it exactly. The usual rule is:

- add the stated weights of all people who shared the item;
- each such person's share is floor(amount × their weight / total weight);
- if these shares do not add up to the full expense, put the leftover cents one at a time on the people who shared the item, in the order they are listed.

A person's balance is what they paid minus what they owe. A positive balance means the group owes them; a negative balance means they owe the group. The balances always add to zero.

## Payments

Only people with a non-zero balance are involved. A person with a zero balance never pays and is never paid. No one pays themselves. A payment is a positive whole number of cents from a person who owes the group to a person the group owes; applying it raises the payer's balance by that many cents and lowers the payee's balance by that many cents.

## Fewest possible payments

Find the largest possible number of disjoint groups of the non-zero-balance people such that each group's balances add to exactly zero. Taking pairs first does not always give the largest number, so check every way of splitting the people (a short script over all subsets works). The whole set of non-zero-balance people is always one such group, but more groups mean fewer payments.

A group of k people is settled with k - 1 payments, so:

fewest payments = number of non-zero-balance people - number of zero-sum groups

To settle each group on its own, repeatedly take the person in that group who owes the most and the person in that group who is owed the most, and have the payer pay the payee as much as one of them needs, until the group's balances are all zero. If there is a tie for who owes most or is owed most, any tied choice that still settles the group is acceptable.

## Check before answering

Apply every proposed payment to the starting balances. Confirm that:

- every non-zero balance becomes exactly zero;
- every payment is at least 1 cent;
- no one pays themselves;
- no zero-balance person appears in a payment.

Use exactly the group name from the prompt and the payment amounts you verified.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "group": "<one of roommates, dinner, trip, club, settled, pennies, refund>",
  "payments": [
    {
      "payer": "<the member who pays>",
      "payee": "<the member who is paid>",
      "cents": <a whole number: how much, in whole cents, more than 0>
    }
  ]
}
```

Its fields:

- `group` (one of `roommates`, `dinner`, `trip`, `club`, `settled`, `pennies`, `refund`): The bundled group whose expenses are settled
- `payments` (list): The payments that settle the group, as few as possible
  - `payer` (text): The member who pays
  - `payee` (text): The member who is paid
  - `cents` (whole number): How much, in whole cents, more than 0
