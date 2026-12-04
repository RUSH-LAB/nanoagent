---
name: scene-question
description: 'Answers questions about shapes in a scene: counts, colors, sizes, relative positions, nearest. Use when asked to interpret objects in a picture.'
---

# Scene question

## Task

You are given a picture's object data and a question about it. Each object has an identifier number, shape, color, size, and center coordinates in pixels. The x axis increases to the right and the y axis increases downward, so a smaller y is higher in the picture. Work out the answer from the supplied data, using any calculation method you prefer.

## Anchor and targets

- Identify the anchor description, target description, and relation from the question. If the relation is "anywhere", there is no anchor.
- An object matches a description only if it matches every attribute named in that description. The value "any" matches everything.
- The anchor is the one object matching the anchor description.
- The targets are all objects matching the target description, never the anchor itself.

## Relations

- "anywhere": pick every target.
- "left of": target's x is less than the anchor's x.
- "right of": target's x is greater than the anchor's x.
- "above": target's y is less than the anchor's y.
- "below": target's y is greater than the anchor's y.
- These comparisons are strict: equal x is neither left nor right, and equal y is neither above nor below.
- "nearest to": compare squared distances from the anchor's center to each target's center, using (dx^2 + dy^2). Pick the single closest target. If there are no targets, no object is picked. If two targets tie for closest, there is no single picked object.

## Answer rules

- For a count, write the number of picked objects in digits.
- For existence, write "yes" if at least one object is picked, otherwise "no".
- For color, shape, or size, write that attribute of the single picked object in lowercase.
- Report picked object identifier numbers in ascending numeric order. If none are picked, report no identifier numbers.
- Include the picture identifier supplied with the case.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "scene": "<the picture's name, as given>",
  "objects": [
    <a whole number: integer>
  ],
  "answer": "<the answer, exactly in this form>"
}
```

Its fields:

- `scene` (text): The picture's name, as given
- `objects` (list): The ids of the objects the question picks out (the target objects that satisfy the relation), ascending
- `answer` (text): The answer, exactly in this form

If the task cannot be done for the case you are given (for example, the anchor description matches no object or several), write `{"refused": "<why>"}` to `answer.json` instead.
