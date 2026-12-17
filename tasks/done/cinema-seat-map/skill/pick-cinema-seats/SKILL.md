---
name: pick-cinema-seats
description: Pick the seats to book for a group from a screenshot of a cinema booking app's seat map, by our house rules for where to sit.
---

# Picking cinema seats

People send a screenshot of the seat map from the cinema's booking app, say how many of them are going, and want to know which seats to book.

## Reading the seat map

The screen is at the top. Rows run across the map, lettered from the front: the row nearest the screen is A. Cinemas skip the letter I, so the row after H is J. The letters are printed at both ends of each row.

The seats in a row are numbered from 1 at the left of the map (your left as you face the screen), straight across the whole row: the numbering carries on across an aisle, so the two seats either side of an aisle have consecutive numbers. An aisle shows as a gap of a seat's width or more between two seats.

Each seat is a rounded square of one color, exactly (RGB):

- available: green (76, 175, 80)
- taken: gray (97, 97, 97)
- wheelchair space: blue (33, 150, 243), with a white wheelchair symbol on it

The small squares in the legend under the map are not seats. Pillow is installed, so `from PIL import Image` can read the screenshot.

## Choosing the seats

1. The group sits together: its seats are available seats side by side in one row, with no aisle between any two of them. Seats with consecutive numbers either side of an aisle are not side by side.
2. Never book a wheelchair space.
3. Never leave one seat stranded: a choice is out if it leaves exactly one available seat between the group and the next taken seat, wheelchair space, aisle or end of the row, on either side. The cinema can hardly ever sell a lone seat.
4. Of the choices left, take the row nearest the best row, two thirds of the way back. With R rows, the best row is number 2R/3, rounded up, counting the front row as 1. When two rows are equally near it, take the one further back.
5. In that row, take the seats whose middle is nearest the middle of the row, by seat numbers: the middle of a row of n seats is (n + 1) / 2, and the middle of the group's seats is the average of their numbers. When two choices are equally near, take the one further left.
6. If no choice is left in any row, there are no seats to book.

## Output format

Say briefly where the seats are, then end the reply with `<answer>`, then one line `Seats: ` and the seats, each its row letter and number, in ascending order of number and separated by `, `, then `</answer>`, each on a line of its own. If there are no seats to book, the line is `Seats: none`. For example:

```
<answer>
Seats: G7, G8, G9
</answer>
```
