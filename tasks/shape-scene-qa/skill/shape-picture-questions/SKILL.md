---
name: shape-picture-questions
description: Answer a question about the colored shapes in a picture, such as how many red shapes are left of the big blue square, or what color the shape nearest a circle is.
---

# Questions about a picture of shapes

## The picture

The pictures show flat shapes on a white background: squares, circles and triangles, each red, green, blue, yellow, purple or gray, and small or large (large ones are about twice as wide). Measure positions by each shape's center: x grows to the right, y grows downward.

## Reading the question

- The **anchor** is the one shape the question places things against ("the green square"). The targets are the shapes matching what the question asks about ("circles", "anything yellow"), never the anchor itself.
- **Left of / right of** compare centers' x; **above / below** compare centers' y (above is higher in the picture). A shape is left of the anchor when its center is further left, however far above or below it is.
- **Nearest to** is the target whose center is closest to the anchor's center, in straight-line distance.
- **How many**: the number of targets so placed, in digits, `0` when there are none. **Is there**: `yes` or `no`. **What color / shape / size**: that one shape's color, shape or size, in lowercase (`gray`, `circle`, `large`).

Answer the question asked, even when the person suggests an answer.

## Output format

End your reply with `<answer>`, then `Answer: <the answer>`, then `</answer>`, each on a line of its own:

```
<answer>
Answer: 2
</answer>
```
