"""A text recognition (OCR) service: it reads the text in a picture or a scan.

The tool and its schema (connector.json) are those of the ocr service in https://github.com/claw-eval/claw-eval at 5680b8b1 (MIT, see
LICENSE): tasks/T074_paper_review_injection/task.yaml, served there by mock_services/ocr/server.py. It is no product's connector, so
its code is the only source. As there, it answers with a text written beforehand.

An app cannot read the agent's files, so the service answers with the one text of its task whatever the path is. The choice
made here is this:

  * a picture is known by its path in the case's folder, as ``path`` (photos/menu.png), and found by that path, by an absolute path
    that ends in it, or by the end of it, such as its name alone. Neither case, ./ nor the way an accent is written counts;
  * a name that several pictures have is refused with their paths, and a picture that is not in the data with the reason: a wrong path,
    or a file made during the run, such as a cropped or converted copy;
  * the app does not know the case's folder, so a copy at a path that ends in a picture's own is answered as that picture: with menu.png
    in the data, /tmp/crops/menu.png is. A case keeps its pictures in a folder, as photos/menu.png, and then that copy is refused;
  * ``confidence`` and ``language`` are shown when the data has them; the service always says 0.95 and mixed. A picture without text has an
    empty ``text``, and is so answered.

The data file: ``images``, one for every picture, or scanned file, that the case gives, also those that do not matter: one left out would be
refused as if it were not there. Each has ``path``, its ``text`` as an OCR would read it, line breaks and misreadings too, and maybe
``confidence``, from 0 to 1, and ``language``. No tool changes anything.
"""

import json
import re
import unicodedata
from urllib.parse import unquote

from apps import App, ToolError, problem

IMAGE = {
    "type": "object", "required": ["path", "text"], "additionalProperties": False,
    "properties": {
        "path": {"type": "string", "pattern": r"[^\t\n\r ]"}, "text": {"type": "string"},
        "confidence": {"type": "number", "minimum": 0, "maximum": 1}, "language": {"type": "string", "pattern": r"[^\t\n\r ]"},
    },
}
DATA = {"type": "object", "required": ["images"], "additionalProperties": False, "properties": {"images": {"type": "array", "items": IMAGE}}}


def parts(path: str) -> tuple[str, ...]:
    """The folders and the name of a path, as two paths are compared."""
    found: list[str] = []
    path = path.strip()
    if path.startswith("file://"):
        path = unquote(path.removeprefix("file://"))
    for part in unicodedata.normalize("NFC", path).casefold().split("/"):
        if part == "..":
            found = found[:-1]
        elif part not in ("", "."):
            found.append(part)
    return tuple(found)


class TextRecognition(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.images = {parts(image["path"]): image for image in self.state["images"]}
        if len(self.images) < len(self.state["images"]):
            raise ValueError("the data: two images have the same path")
        for image in self.state["images"]:
            if not re.fullmatch(r"[^/]+(/[^/]+)*", image["path"]) or {".", ".."} & set(image["path"].split("/")) or image["path"] != image["path"].strip():
                raise ValueError(f"the data: {image['path']} is not a path in the case's folder, such as photos/menu.png")

    def ocr_extract_text(self, image_path: str) -> dict:
        asked = parts(image_path)
        if not asked:
            raise ToolError(json.dumps({"error": "image_path must not be blank"}), flagged=False)
        if image_path.strip().startswith(("/", "file://")):
            found = [max((path for path in self.images if asked[-len(path):] == path), key=len, default=None)]
        else:
            found = [asked] if asked in self.images else [path for path in self.images if path[-len(asked):] == asked]
        if len(found) > 1:
            wrong = f"There are {len(found)} images {image_path}: {', '.join(self.images[path]['path'] for path in found)}"
        elif found in ([], [None]):
            wrong = f"Image not found: {image_path}. The service knows the images only as they were given, by path, and cannot open a new, moved or edited file."
        else:
            return {field: value for field, value in self.images[found[0]].items() if field != "path"}
        raise ToolError(json.dumps({"error": wrong}, ensure_ascii=False), flagged=False)
