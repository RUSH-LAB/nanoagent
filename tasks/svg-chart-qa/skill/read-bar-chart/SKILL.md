---
name: read-bar-chart
description: Answer a question about a vertical bar chart given as SVG with no value labels, by reading the bars' geometry against the y-axis scale.
---

# Reading values off an SVG bar chart

The chart is a vertical bar chart in SVG with no value labels on the bars, so every value has to come from the geometry. Parse the SVG with a script (for example Python's `xml.etree.ElementTree`) rather than by eye.

## The chart

- Each bar is a `<rect>`; its `height` in pixels encodes its value. Every bar stands on the x-axis, so a bar's bottom (`y` plus `height`) is the baseline, value 0.
- The y-axis has evenly spaced ticks from 0 up to a maximum, each a light horizontal gridline (`<line>`) with its number as a `<text>` to the left. The largest tick number is the axis maximum.
- SVG's y grows downward: the top gridline has the smallest y.
- Each category's label is a `<text>` centred under its bar.

## Values

- The plot height is the baseline's y minus the y of the top gridline. Use the gridline itself: the tick's text is drawn a few pixels lower, and the picture's own height includes margins.
- Pixels per unit = plot height / axis maximum. A bar's value is its height divided by that, rounded to the nearest whole number; the data are whole numbers.
- Match bars to labels by horizontal position.

## Questions

- The value of a category: that bar's value.
- How much larger one category is than another: the first named minus the second named.
- How many categories are above a number: count the bars strictly greater than it.
- Which category is largest or smallest: its label.
- The largest or smallest value: that bar's value.

## Output format

End your reply with `<answer>` on a line of its own, then `Answer: ` and the answer (a whole number, or the category's label as the chart writes it), then `</answer>` on a line of its own:

```
<answer>
Answer: 57
</answer>
```
