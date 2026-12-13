---
name: crash-recovery
description: Work out what ARIES restart recovery does with a crashed database's write-ahead log, which transactions roll back, where redo starts, what is undone and each page's value after.
---

# Recovering a database after a crash

People bring you the write-ahead log of a database that crashed, as a log dump, a homework problem, a spreadsheet or a JSON-lines file, and want to know what restart recovery does with it. Recovery follows ARIES, as below. Work only from the log's records. Logs are long and one missed record changes the answer, so replay them with a short script rather than by eye.

## The log

Every record has a log sequence number (LSN). The log is in increasing LSN order, and the crash came right after its last record. A transaction's record names the transaction (T and a number) and the LSN of that transaction's previous record (its prevLSN, none for its first). The kinds of record:

- **Update**: the transaction changed a page (P and a number) from one value to another.
- **Compensation log record (CLR)**: written while rolling an update back. It sets the page to the value it restores and names its undoNextLSN, the LSN of that transaction's next record still to be undone (none when nothing is left).
- **Commit**, **abort** and **end**. Abort means the transaction started rolling back; end means it is completely finished, committed or rolled back.
- **Begin checkpoint** and **end checkpoint**. The end-checkpoint record holds the transaction table, each listed transaction's status (running, committed or aborting) and lastLSN, and the dirty page table, each listed page's recLSN (the LSN of the first record that dirtied it since it was last written to disk). Either table may be empty.

A dump may name these differently (CKPT_BEGIN, xact table, DPT, undo-next); they mean the same.

## Analysis

1. Start at the begin-checkpoint record of the most recent checkpoint that has an end-checkpoint record, with the two tables that end-checkpoint record holds. A checkpoint whose end record never got written, because the crash came first, does not count: use the complete one before it. With no complete checkpoint, start at the first record with both tables empty.
2. Read forward to the end of the log. A record of a transaction not in the transaction table adds it, as running, and every record of a transaction sets its lastLSN. Commit makes it committed, abort makes it aborting, and end removes it from the table. An update or CLR of a page not in the dirty page table adds the page, with that record's LSN as its recLSN; a page already there keeps its recLSN.
3. The **losers** are the transactions left in the table that have not committed, running or aborting. A committed transaction with no end record is not a loser: recovery only writes its end record.

## Redo

Redo starts at the smallest recLSN in the dirty page table at the end of analysis, which may come before the checkpoint, and repeats history from there: it reapplies every update and CLR, the losers' included. With no dirty page there is nothing to redo.

## Undo

Undo rolls all the losers back together in one backward pass. Each loser has a next record to look at, at first its lastLSN. Repeatedly take the loser whose next record has the largest LSN:

- An update is undone: its page goes back to the value it had before the update, a CLR is written, and that loser's next record becomes the update's prevLSN.
- A CLR is never undone: that loser's next record becomes the CLR's undoNextLSN. So updates already compensated before the crash, by an abort in progress or by an earlier recovery that itself crashed, are not undone again.
- Any other record (an abort): the next record becomes its prevLSN.

A loser with nothing left to look at is finished and gets an end record.

## Pages after recovery

A page's value after recovery is where the log leaves it: every update and CLR applied in LSN order, then the undos above in their order. Report every page that some update or CLR in the log changes.

## Output format

Explain briefly what happens in each pass. Then end the reply with `<answer>`, these four lines, and `</answer>`, each on a line of its own:

- `Losers: ` and the losers in increasing transaction number, separated by `, `, or `Losers: none`;
- `Redo starts at: ` and that LSN, or `Redo starts at: none`;
- `Undo: ` and the LSNs of the updates undone, in the order they are undone, separated by `, `, or `Undo: none`;
- `Final: ` and every page with its value after recovery, in increasing page number, each as the page, a space and the value, separated by `, `.

For example:

```
<answer>
Losers: T2, T5
Redo starts at: 30
Undo: 140, 120, 60
Final: P1 15, P4 80, P9 7
</answer>
```
