---
name: answer-chart-question
description: Answers questions about vertical bar charts from SVG by reading bar geometry and scale. Use for largest, smallest, value, difference, or count.
---

# Answer chart question

## Purpose

Given a bar chart and a question about it, compute the answer directly from the chart’s geometry. The chart may come as SVG markup or as its measurements (tick labels and their positions, and each bar’s height in pixels). If it is SVG, you may parse it with your own scripts (e.g., Python with `xml.etree.ElementTree`).

## Chart structure

- The chart is a vertical bar chart with **no value labels** on the bars.
- The y‑axis starts at 0 at the x‑axis line and has **5 equal intervals** from 0 up to some maximum (`axis_max`).
- In SVG coordinates **y increases downward**, so the x‑axis is at a larger y than the top of the plotting area.
- Each bar is a `<rect>` element. Its `height` (in pixels) encodes the bar’s value.
- Each bar’s category label is a `<text>` element placed directly below that bar.

## Steps to answer

### 1. Read the chart
From the SVG or the measurements given, extract:
- All `<rect>` elements that represent bars.
- All `<text>` elements that serve as y‑axis tick labels or category labels.

### 2. Determine the y‑scale
- Identify the y‑axis tick labels (short numbers). The largest tick label is `axis_max`.
- Locate the y‑coordinate of the gridline at that top tick – call it `y_top`. A tick label's text is drawn a few pixels below its gridline, so use the gridline's position, not the text's.
- Find the baseline of the bars: for any bar, the bottom of the rect is at `y + height`. This is the x‑axis line – call that `y_bottom`.
- Compute the total pixel height of the y‑axis: `plot_height = y_bottom - y_top`.
- Compute the pixel scale: `scale = axis_max / plot_height`.

### 3. Read each bar’s value
For every bar:
- Get its `height` in pixels.
- Its value is `round(height * scale)` (round to nearest integer, since the underlying data are integers).

### 4. Associate bars with their category labels
Match each bar to its label by horizontal position or by the order they appear in the SVG. Typically the label is the `<text>` immediately below that bar’s x‑position.

### 5. Handle the question type

The question will ask one of:

- **Largest / Smallest**  
  Find the bar with the maximum or minimum value. The answer is the category label of that bar. Return no numeric value.

- **Value of a specific category**  
  The question names a category. Return that bar’s value.

- **Difference between two categories**  
  The question provides two categories in a phrase like “How much larger is A than B?” (or similar). Compute the value of the first mentioned category minus the value of the second. Return that difference.

- **Count above a threshold**  
  The question names a threshold number. Count how many bars have values strictly greater than that threshold. Return that count as an exact integer.

### 6. Rounding and tolerance
- For value and difference answers, the accepted tolerance is **within 5% of the true value and always within 0.5**. Because you round to integers, give the nearest integer.
- For count answers, the count must be **exact**.

## Output conventions
- For **largest/smallest** questions: give only the category label; the numeric field is null.
- For **value, difference, or count** questions: give only the numeric answer; the category field is null.

## Important notes
- Read all coordinates and heights carefully; use floating‑point arithmetic to avoid rounding errors.
- Use only the chart you are given.
- Always compute the scale from the actual tick labels and the actual x‑axis position of the chart. Do not assume any fixed values.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "category": <text or null: for largest and smallest questions>,
  "number": <a number or null: for value_of, difference and count_above questions>
}
```

Its fields:

- `category` (text or null): For largest and smallest questions
- `number` (number or null): For value_of, difference and count_above questions
