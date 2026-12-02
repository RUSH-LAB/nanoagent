"""Figure 1 of the paper, one run from its inputs to its outputs, drawn with Manim Community Edition.

Regenerate from the project root: uv run --with manim manim -s -r 2400,4000 --media_dir .cache/manim research/paper/figures/run_flow.py RunFlow && uv run --with img2pdf img2pdf .cache/manim/images/run_flow/RunFlow_ManimCE_*.png -o research/paper/figures/run_flow.pdf
"""

from manim import BLUE, DOWN, GOLD, GREEN, RED, TEAL, WHITE, YELLOW, Arrow, RoundedRectangle, Scene, Text, VGroup

FONT = "Times New Roman"

# Each box: its color by role, its title (or None) and its lines.
BOXES = [
    (BLUE, "Inputs", ["the skill, the use case with its user prompt,", "starting files and allowed hosts, the harness,", "the model settings and the time limit"]),
    (TEAL, None, ["A new run folder. The starting files are copied", "into an empty workspace with their modification times."]),
    (TEAL, None, ["If the use case has a Python project,", "its environment is built offline."]),
    (TEAL, None, ["The model proxy starts and fixes the provider, effort", "and output limit of every model call. The network", "gate starts and lets through only the allowed hosts."]),
    (TEAL, None, ["A sandbox opens with a private home. The skill", "is installed where the harness loads skills."]),
    (YELLOW, None, ["The harness runs alone with its subagent tools off.", "It gets the system prompt and the user prompt", "verbatim and stops at the time limit."]),
    (TEAL, None, ["The answer is read from answer.json in the workspace."]),
    (GREEN, None, ["The verifier judges the workspace."]),
    (GOLD, "Outputs", ["the verdict and its reason, the answer,", "the transcript and the measures"]),
]
# Under the verifier, in red: what an error makes of the run.
ERROR = ["After a timeout, a crash or a missing answer,", "the run counts as incorrect."]


def lines(texts: list[str], color: str) -> VGroup:
    return VGroup(*(Text(text, font=FONT, font_size=17, color=color) for text in texts)).arrange(DOWN, buff=0.07)


class RunFlow(Scene):
    def construct(self) -> None:
        texts = []
        for color, title, body in BOXES:
            content = [lines(body, WHITE)]
            if title is not None:
                content.insert(0, Text(title, font=FONT, font_size=19, weight="BOLD", color=color))
            if color == GREEN:
                content.append(lines(ERROR, RED))
            texts.append((color, VGroup(*content).arrange(DOWN, buff=0.1)))
        width = max(text.width for _, text in texts) + 0.8
        boxes = []
        for color, text in texts:
            frame = RoundedRectangle(corner_radius=0.1, width=width, height=text.height + 0.45, stroke_color=color, stroke_width=6, fill_color=color, fill_opacity=0.08)
            boxes.append(VGroup(frame, text.move_to(frame)))
        column = VGroup(*boxes).arrange(DOWN, buff=0.28)
        # The column fills the frame but a margin: the resolution's aspect matches the column's.
        column.scale(min((self.camera.frame_width - 0.6) / column.width, (self.camera.frame_height - 0.6) / column.height)).move_to((0, 0, 0))
        arrows = [Arrow(upper.get_bottom(), lower.get_top(), buff=0.1, stroke_width=4, color=WHITE, max_tip_length_to_length_ratio=0.5, tip_length=0.25) for upper, lower in zip(boxes, boxes[1:])]
        self.add(column, *arrows)
