---
name: settle-up
description: Work out who pays whom to settle a group's shared expenses, with the fewest payments possible.
---

# Settling a group's shared expenses

A group shares costs: one pays the hotel, another dinner. Your job is to find payments that leave everyone even, using as few payments as possible.

## The expenses

Expenses come as a sheet (columns `Expense`, `Paid by`, `Amount`, `Split between`) or are told in a message. Each has who paid, the amount in dollars and cents, and who shares it, in order. In the sheet, a name followed by ` x2` (or `x3`, ...) takes that many shares, and a name alone takes one. The payer shares the cost only if they are listed among the sharers: someone treating others is not. A negative amount is a refund that came back to the person listed as paying it.

## Each person's balance

Work in whole cents. For each expense:

- Each sharer owes `floor(amount × their shares / total shares)` cents. The cents left over go one each to the sharers in the order they are listed, starting with the first. For example, $1.00 shared by A, B and C is 34, 33 and 33 cents.
- A refund is split the same way on its size, then each part is negated: the sharers get money back and the payer gives it up.
- The payer is credited with the whole amount.

A person's balance is everything they paid minus everything they owe. The balances add up to 0: positive means the group owes them, negative means they owe the group.

## The fewest payments

Leave out everyone whose balance is 0: they neither pay nor are paid. Split the rest into as many separate groups as possible whose balances each add up to exactly 0. A group of k people needs k − 1 payments: within each group, the person who owes most pays the person who is owed most as much as settles one of them, until the group is even. The fewest payments overall is the number of people with a balance minus the number of groups.

The usual shortcut, the biggest debtor paying the biggest creditor across the whole group, often needs more payments. Check that you have the most groups possible.

## Output format

End your reply with one line per payment, in any order, between `<answer>` and `</answer>`:

```
<answer>
<payer> pays <payee> <amount>
</answer>
```

`<payer>` and `<payee>` are names exactly as the expenses give them, and `<amount>` is dollars with exactly two decimals and no currency sign, e.g. `Ben pays Ana 50.00`. Any set of payments that brings every balance to exactly 0 with the fewest payments possible is right. If everyone is already even, the only line is `none`.
