"""Google Forms, through the connector google_workspace_mcp.

The tools, their schemas (connector.json), the text they return and their errors are those of
https://github.com/taylorwilsdon/google_workspace_mcp at v2.11.0, commit a8259998 (gforms/forms_tools.py, core/utils.py;
MIT, see LICENSE), run for one configured account: all six of its Forms tools. Google has no connector of its own for
Forms. A form is a file in Drive, where it is found, renamed, copied, shared and trashed, so a case gives this app and
apps/google-drive, tools of the same server, one data file.

What Forms does follows Google's documentation, read on 2026-12-25, under
https://developers.google.com/workspace/forms/api/:

  * reference/rest/v1/forms and .../batchUpdate: the fields (TYPES) and requests; those of a batch are checked and made
    one at a time, in order, and all of them or none; an index is of an item of the form as it then is, and the one
    after the last adds at the end. An updateMask names what changes: what it names and the item leaves out is cleared,
    and an itemId or questionId that is cleared so is made anew. Turning a quiz off deletes the grading of its
    questions;
  * guides/api-changes-to-google-forms: a form the API creates after June 30, 2026 is unpublished, so nobody can answer
    it until it is published; before, it was published. The connector's answer does not say which;
  * reference/rest/v1/forms: a form cannot accept responses while it is unpublished, which is an error; one without
    publishSettings is a legacy form, whose settings cannot be set. A new form collects verified emails for a Workspace
    account, and none for another (gmail.com);
  * guides/setup-grading: which questions have correct answers and which feedback; an answer is correct when it is the
    same as the key;
  * reference/rest/v1/forms.responses: how each answer is written (TextAnswer), pages, and 5000 responses for a page of
    0.

developers.google.com/apps-script/reference/forms: a scale is from 0 or 1 to 3 to 10, a rating of 3 to 10.

Refused, by name: images and videos, which would have to be fetched; links in feedback; a question group without a grid;
the grading of a grid; file upload questions, which the API does not make either.

Google's pages do not settle these, so no verifier should depend on them; the choice here is this:

  * whether a new form is published: the guide above says it is not, while reference/rest/v1/forms/create still says that
    it is when ``unpublished``, which the connector does not send, is unset. The guide's rule holds here;
  * a form made without a document_title is called "Untitled form" in Drive;
  * line breaks are refused in titles, options and labels, and so are two equal options, an empty title of the form, a
    correct answer that is no option once the whole batch is made, and grading in a form that is not a quiz;
  * an item moves to its new index as counted without it; a section some option goes to cannot be deleted;
  * a question's answers stay when it is changed or deleted, and are not graded again;
  * responses are listed oldest first;
  * a change of the form's content or settings changes its file's modifiedTime; publishing it does not;
  * reading a form or its responses needs the right to edit it, as changing it does. One in the trash is still read and
    changed. Who may answer a published form is not in the data;
  * a copy made in Drive has the questions and settings, no responses, an address of its own, and is published or not as
    any new form;
  * the ids of new things, and the words of the errors.

The data file is Drive's, as apps/google-drive/app.py tells it. A form is a file there of the type
application/vnd.google-apps.form; its id, name (the document title) and times are the file's. Its ``content`` is
{responderUri, info {title, maybe description}, settings {emailCollectionType, maybe quizSettings {isQuiz: true}}, items in
the API's form, without what is false or empty, maybe publishState {isPublished, isAcceptingResponses} (without it, a legacy
form), responses}. A response has ``responseId``, ``createTime``, ``lastSubmittedTime``, maybe ``respondentEmail``, ``answers``
{questionId: [text, ...]}, several texts for checkboxes, and maybe ``grades`` {questionId: {score, maybe correct: true and
feedback}}. Its total score is worked out. Times are UTC, as 2026-02-02T10:14:09Z, and none is after the start of the run's
date. A response sent after the file's modifiedTime must fit the questions; an earlier one need not, since the form was
changed after it. So give a form a modifiedTime before its first response, and every answer is checked.
"""

import base64
import copy
import functools
import hashlib
import json
import re
from collections import Counter
from datetime import UTC, date, datetime

from apps import App, ToolError, problem

FORM = "application/vnd.google-apps.form"
# The last day on which a form the API created was published at once.
PUBLISHED_UNTIL = date(2026, 6, 30)
MOST_RESPONSES = 5000
TIME = r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]{1,9})?Z"

# The API's types: each field's own, [a list], (an enum). A name in capitals below groups the fields of which only one is set.
TYPES = {
    "Info": {"title": "string", "description": "string", "documentTitle": "string"},
    "FormSettings": {"quizSettings": "QuizSettings", "emailCollectionType": ("DO_NOT_COLLECT", "VERIFIED", "RESPONDER_INPUT")},
    "QuizSettings": {"isQuiz": "boolean"},
    "Item": {"itemId": "string", "title": "string", "description": "string", "questionItem": "QuestionItem", "questionGroupItem": "QuestionGroupItem", "pageBreakItem": "Empty", "textItem": "Empty"},
    "Empty": {},
    "QuestionItem": {"question": "Question"},
    "QuestionGroupItem": {"questions": ["Question"], "grid": "Grid"},
    "Grid": {"columns": "ChoiceQuestion", "shuffleQuestions": "boolean"},
    "Question": {
        "questionId": "string", "required": "boolean", "grading": "Grading", "choiceQuestion": "ChoiceQuestion", "textQuestion": "TextQuestion", "scaleQuestion": "ScaleQuestion",
        "dateQuestion": "DateQuestion", "timeQuestion": "TimeQuestion", "rowQuestion": "RowQuestion", "ratingQuestion": "RatingQuestion",
    },
    "ChoiceQuestion": {"type": ("RADIO", "CHECKBOX", "DROP_DOWN"), "options": ["Option"], "shuffle": "boolean"},
    "Option": {"value": "string", "isOther": "boolean", "goToAction": ("NEXT_SECTION", "RESTART_FORM", "SUBMIT_FORM"), "goToSectionId": "string"},
    "TextQuestion": {"paragraph": "boolean"},
    "ScaleQuestion": {"low": "integer", "high": "integer", "lowLabel": "string", "highLabel": "string"},
    "DateQuestion": {"includeTime": "boolean", "includeYear": "boolean"},
    "TimeQuestion": {"duration": "boolean"},
    "RowQuestion": {"title": "string"},
    "RatingQuestion": {"iconType": ("STAR", "HEART", "THUMB_UP"), "ratingScaleLevel": "integer"},
    "Grading": {"pointValue": "integer", "correctAnswers": "CorrectAnswers", "whenRight": "Feedback", "whenWrong": "Feedback", "generalFeedback": "Feedback"},
    "CorrectAnswers": {"answers": ["CorrectAnswer"]},
    "CorrectAnswer": {"value": "string"},
    "Feedback": {"text": "string"},
    "Location": {"index": "integer"},
    "createItem": {"item": "Item", "location": "Location"},
    "updateItem": {"item": "Item", "location": "Location", "updateMask": "string"},
    "deleteItem": {"location": "Location"},
    "moveItem": {"originalLocation": "Location", "newLocation": "Location"},
    "updateFormInfo": {"info": "Info", "updateMask": "string"},
    "updateSettings": {"settings": "FormSettings", "updateMask": "string"},
}
TYPES["Request"] = {name: name for name in ("createItem", "updateItem", "deleteItem", "moveItem", "updateFormInfo", "updateSettings")}
ITEM_KINDS = ("questionItem", "questionGroupItem", "pageBreakItem", "textItem")
QUESTION_KINDS = tuple(field for field in TYPES["Question"] if field.endswith("Question"))
UNIONS = (ITEM_KINDS, QUESTION_KINDS, ("goToAction", "goToSectionId"))
NOT_HERE = {"image", "imageItem", "videoItem", "material", "fileUploadQuestion"}

TEXT, FLAG = {"type": "string"}, {"type": "boolean"}
FILLED = TEXT | {"minLength": 1}


def shape(needed: dict, maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


ANSWER = {"type": "array", "minItems": 1, "items": FILLED}
GRADE = shape({"score": {"type": "number", "minimum": 0}}, {"correct": {"const": True}, "feedback": FILLED})
RESPONSE = shape(
    {"responseId": FILLED, "createTime": TEXT, "lastSubmittedTime": TEXT, "answers": {"type": "object", "additionalProperties": ANSWER}},
    {"respondentEmail": FILLED, "grades": {"type": "object", "additionalProperties": GRADE}},
)
# A form's content in Drive's data. What is in info, settings and items, read() checks.
CONTENT = shape(
    {"responderUri": FILLED, "info": {"type": "object"}, "settings": {"type": "object"}, "items": {"type": "array"}, "responses": {"type": "array", "items": RESPONSE}},
    {"publishState": shape({"isPublished": FLAG, "isAcceptingResponses": FLAG}, {})},
)


class Invalid(Exception):
    """What is wrong with a form, a request to change it or a query."""


class HttpError(Exception):
    """An error of a Google API, as googleapiclient words it."""

    def __init__(self, status: int, message: str, path: str = "") -> None:
        super().__init__(f'<HttpError {status} when requesting https://forms.googleapis.com/v1/forms{path}?alt=json returned "{message}". Details: "{message}">')
        self.status = status


def tool(function):
    """A tool, failing as the connector's own wrapper has it fail (core/utils.handle_http_errors)."""
    name = function.__name__

    @functools.wraps(function)
    def answered(self, user_google_email, **arguments):
        if user_google_email != self.state["user"]:
            raise ToolError(f"Error calling tool '{name}': **ACTION REQUIRED: Google Authentication Needed for Google Forms for '{user_google_email}'**")
        try:
            return function(self, user_google_email, **arguments)
        except HttpError as error:
            hint = f". You might need to re-authenticate for user '{user_google_email}'. LLM: Try 'start_google_auth' with the user's email and the appropriate service_name."
            raise ToolError(f"API error in {name}: {error}{hint if error.status == 403 else ''}") from error

    return answered


# ----------------------------------------------------------------------------------------------------
# The API's objects.


def camel(name: str) -> str:
    """A field's JSON name; the API takes its other one, with underscores, too."""
    return re.sub(r"_([a-z])", lambda found: found[1].upper(), name)


def read(kind, value, where: str):
    """``value`` as the API keeps it, by its type ``kind``: without null, false and what is empty, as it returns it."""
    if isinstance(kind, list):
        if not isinstance(value, list):
            raise Invalid(f"{where} must be a list")
        return [read(kind[0], item, f"{where}[{index}]") for index, item in enumerate(value)]
    if isinstance(kind, tuple):
        if value not in kind:
            raise Invalid(f"Invalid value at '{where}': {json.dumps(value)}. It must be one of {', '.join(kind)}")
        return value
    if kind in ("string", "boolean"):
        if not isinstance(value, str if kind == "string" else bool):
            raise Invalid(f"Invalid value at '{where}': {json.dumps(value)}. It must be a {kind}")
        return value
    if kind == "integer":
        if isinstance(value, bool) or not isinstance(value, int | float) or value != value or abs(value) >= 2**31 or value != int(value):
            raise Invalid(f"Invalid value at '{where}' (TYPE_INT32): {json.dumps(value)}")
        return int(value)
    if not isinstance(value, dict):
        raise Invalid(f"{where} must be an object")
    kept = {}
    for name, item in value.items():
        if (field := camel(name)) in NOT_HERE:
            raise Invalid(f"{where}.{field} is not supported by this connector, which has no images, videos, links in feedback or file uploads. Leave it out")
        if field not in TYPES[kind]:
            raise Invalid(f"Invalid JSON payload received. Unknown name \"{name}\" at '{where}': Cannot find field. It has {', '.join(TYPES[kind]) or 'no fields'}")
        if field in kept:
            raise Invalid(f"{where}.{field} is given twice")
        if item is not None and (item := read(TYPES[kind][field], item, f"{where}.{field}")) not in ("", []) and item is not False:
            kept[field] = item
    return kept


def assign(kind: str, old: dict, new: dict, path: list[str], where: str) -> None:
    """One path of an updateMask: ``old`` gets the field from ``new``, or loses it when ``new`` has none."""
    field, *rest = path
    if field not in TYPES[kind]:
        raise Invalid(f"updateMask: there is no field {field} in {where}, which has {', '.join(TYPES[kind]) or 'no fields'}")
    if rest and (not isinstance(TYPES[kind][field], str) or TYPES[kind][field] not in TYPES):
        raise Invalid(f"updateMask: {field} can only be updated whole, so the path ends with it")
    if field in new:
        for others in UNIONS:
            if field in others:
                for other in set(others) - {field}:
                    old.pop(other, None)
    if rest:
        inner = old.get(field, {})
        assign(TYPES[kind][field], inner, new.get(field, {}), rest, f"{where}.{field}")
        if field in old or field in new:
            old[field] = inner
    elif field in new:
        old[field] = copy.deepcopy(new[field])
    else:
        old.pop(field, None)


def update(kind: str, old: dict, new: dict, mask: str, where: str) -> None:
    paths = [camel(path.strip()) for path in mask.split(",")]
    if paths == [""]:
        raise Invalid('updateMask is required: name the fields to change, such as "title", or "*" for all')
    for path in list(TYPES[kind]) if paths == ["*"] else paths:
        assign(kind, old, new, path.split("."), where)


def only(value: dict, kinds: tuple[str, ...], where: str) -> str:
    found = [kind for kind in kinds if kind in value]
    if len(found) != 1:
        raise Invalid(f"{where} must have exactly one of {', '.join(kinds)}, not {' and '.join(found) or 'none'}")
    return found[0]


def line(text: str, where: str) -> None:
    if text and text.splitlines() != [text]:
        raise Invalid(f"{where}: Displayed text cannot contain newlines")


def questions(item: dict) -> list[dict]:
    """The questions of an item; those of a grid are its rows."""
    alone = item.get("questionItem", {})
    return [alone["question"]] if "question" in alone else item.get("questionGroupItem", {}).get("questions", [])


def check_choice(choice: dict, where: str, sections: set[str] | None) -> None:
    """``sections`` are the ids of the form's sections; None in a grid, where no option is "other" or leads anywhere."""
    if "type" not in choice or "options" not in choice:
        raise Invalid(f"{where} must have a type and at least one option")
    if sections is None and choice["type"] == "DROP_DOWN":
        raise Invalid(f"{where}: the columns of a grid can only be RADIO or CHECKBOX")
    options, kind = choice["options"], choice["type"]
    for option in options:
        if "value" not in option and "isOther" not in option:
            raise Invalid(f"{where}: an option must have a value")
        line(option.get("value", ""), f"{where}.options")
        if "isOther" in option and (kind == "DROP_DOWN" or sections is None):
            raise Invalid(f"{where}: isOther is only for RADIO and CHECKBOX questions outside a grid")
        if "goToAction" in option or "goToSectionId" in option:
            if kind == "CHECKBOX" or sections is None:
                raise Invalid(f"{where}: only an option of a RADIO or DROP_DOWN question outside a grid can go to a section")
            only(option, ("goToAction", "goToSectionId"), where)
            if option.get("goToSectionId", "") not in sections | {""}:
                raise Invalid(f"{where}: the option {json.dumps(option.get('value', 'Other'))} goes to section {option['goToSectionId']}, and the form has no pageBreakItem with that itemId")
    values = [option.get("value") for option in options if "isOther" not in option]
    if len(set(values)) != len(values) or len(options) - len(values) > 1:
        raise Invalid(f"{where}: two options are the same: {json.dumps([option.get('value', 'Other') for option in options])}")


def check_grading(question: dict, kind: str, quiz: bool, where: str) -> None:
    grading = question["grading"]
    if not quiz:
        raise Invalid(f"{where}: only a quiz has grading. First make the form one, with updateSettings of quizSettings.isQuiz")
    if kind == "rowQuestion":
        raise Invalid(f"{where}: the grading of a grid is not supported by this connector. Leave it out, or ask each row as a choice question of its own")
    if grading.get("pointValue", -1) < 0:
        raise Invalid(f"{where}.pointValue is required, and must be 0 or more")
    if any("text" not in feedback for name, feedback in grading.items() if name in ("whenRight", "whenWrong", "generalFeedback")):
        raise Invalid(f"{where}: feedback must have a text")
    key = grading.get("correctAnswers", {}).get("answers", [])
    if "correctAnswers" in grading and (not key or any("value" not in answer for answer in key)):
        raise Invalid(f"{where}.correctAnswers must have answers, each with a value")
    choice = question.get("choiceQuestion")
    if key and not choice and (kind != "textQuestion" or "paragraph" in question[kind]):
        raise Invalid(f"{where}: only choice and short answer questions have correctAnswers; for another give a pointValue and generalFeedback")
    if {"whenRight", "whenWrong"} & set(grading) and not (choice and key):
        raise Invalid(f"{where}: whenRight and whenWrong are only for a choice question with correctAnswers; use generalFeedback")
    if choice and key and "generalFeedback" in grading:
        raise Invalid(f"{where}: a choice question with correctAnswers has whenRight and whenWrong, not generalFeedback")


def check_keys(form: dict) -> None:
    """An Invalid when a correct answer is not among its question's options."""
    for index, item in enumerate(form["items"]):
        for question in questions(item):
            key = {answer["value"] for answer in question.get("grading", {}).get("correctAnswers", {}).get("answers", [])}
            if "choiceQuestion" in question and (extra := key - {option.get("value") for option in question["choiceQuestion"]["options"]}):
                raise Invalid(f"items[{index}].question.grading.correctAnswers: not among the options: {json.dumps(sorted(extra), ensure_ascii=False)}. Change the options and the correctAnswers in one batch")


def check_question(question: dict, where: str, quiz: bool, sections: set[str], row: bool) -> None:
    kind = only(question, QUESTION_KINDS, where)
    asked = question[kind]
    if (kind == "rowQuestion") != row:
        raise Invalid(f"{where}: a rowQuestion is a row of a questionGroupItem with a grid, which has no other questions")
    if kind == "rowQuestion":
        if "title" not in asked:
            raise Invalid(f"{where}.rowQuestion must have a title")
        line(asked["title"], f"{where}.rowQuestion.title")
    elif kind == "choiceQuestion":
        check_choice(asked, f"{where}.choiceQuestion", sections)
    elif kind == "scaleQuestion":
        if asked.get("low") not in (0, 1) or not 3 <= asked.get("high", 0) <= 10:
            raise Invalid(f"{where}.scaleQuestion must have a low of 0 or 1 and a high of 3 to 10")
        for label in ("lowLabel", "highLabel"):
            line(asked.get(label, ""), f"{where}.scaleQuestion.{label}")
    elif kind == "ratingQuestion" and ("iconType" not in asked or not 3 <= asked.get("ratingScaleLevel", 0) <= 10):
        raise Invalid(f"{where}.ratingQuestion must have an iconType and a ratingScaleLevel of 3 to 10")
    if "grading" in question:
        check_grading(question, kind, quiz, f"{where}.grading")


def check_form(form: dict) -> None:
    """An Invalid when the form's info, settings and items are not those of a form."""
    if "title" not in form["info"]:
        raise Invalid("info.title is required")
    line(form["info"]["title"], "info.title")
    quiz = form["settings"].get("quizSettings", {}).get("isQuiz", False)
    sections = {item["itemId"] for item in form["items"] if "pageBreakItem" in item}
    for index, item in enumerate(form["items"]):
        where = f"items[{index}]"
        kind = only(item, ITEM_KINDS, where)
        line(item.get("title", ""), f"{where}.title")
        if kind == "questionItem":
            if "question" not in item[kind]:
                raise Invalid(f"{where}.questionItem must have a question")
            check_question(item[kind]["question"], f"{where}.question", quiz, sections, False)
        elif kind == "questionGroupItem":
            if "columns" not in item[kind].get("grid", {}) or "questions" not in item[kind]:
                raise Invalid(f"{where}.questionGroupItem must have a grid with columns, and questions, its rows. A group without a grid is not supported by this connector: make each question an item of its own")
            check_choice(item[kind]["grid"]["columns"], f"{where}.grid.columns", None)
            for question in questions(item):
                check_question(question, f"{where}.questions", quiz, sections, True)
    ids = [item["itemId"] for item in form["items"]] + [question["questionId"] for item in form["items"] for question in questions(item)]
    if twice := [known for known, count in Counter(ids).items() if count > 1]:
        raise Invalid(f"these IDs are used twice in the form: {', '.join(sorted(twice))}. Leave an ID out, and a new one is made")


# ----------------------------------------------------------------------------------------------------
# Responses.


def instant(text: str) -> datetime:
    """A time of the data, UTC when it names no offset, as Drive reads its files'."""
    at = datetime.fromisoformat(text)
    return at if at.tzinfo else at.replace(tzinfo=UTC)


def fits(question: dict, columns: dict, answer: list) -> bool:
    """Whether the answer is one the question takes. ``columns`` are those of its grid."""
    kind = only(question, QUESTION_KINDS, "question")
    asked = columns if kind == "rowQuestion" else question[kind]
    if len(set(answer)) != len(answer) or len(answer) > 1 and asked.get("type") != "CHECKBOX":
        return False
    if "options" in asked:
        others = set(answer) - {option.get("value") for option in asked["options"]}
        return len(others) <= any("isOther" in option for option in asked["options"])
    text = answer[0]
    if kind == "textQuestion":
        return "paragraph" in asked or len(text.splitlines()) == 1
    if kind == "timeQuestion":
        return bool(re.fullmatch(r"[0-9]+:[0-5][0-9]" if "duration" in asked else r"([01][0-9]|2[0-3]):[0-5][0-9]", text))
    if kind == "dateQuestion":
        year, form = "" if "includeYear" in asked else "2000-", "%Y-%m-%d" + (" %H:%M" if "includeTime" in asked else "")
        try:
            return datetime.strptime(year + text, form).strftime(form) == year + text
        except ValueError:
            return False
    low, high = (asked["low"], asked["high"]) if kind == "scaleQuestion" else (1, asked["ratingScaleLevel"])
    return text in {str(number) for number in range(low, high + 1)}


def check_response(form: dict, response: dict) -> None:
    """A ValueError when a response is not one to the form as it is, sent after its last change."""
    asked = {question["questionId"]: (question, item) for item in form["items"] for question in questions(item)}
    for question_id, answer in response["answers"].items():
        if question_id not in asked:
            raise ValueError(f"it answers {question_id}, which is no question of the form")
        question, item = asked[question_id]
        if not fits(question, item.get("questionGroupItem", {}).get("grid", {}).get("columns", {}), answer):
            raise ValueError(f"{json.dumps(answer)} is no answer to question {question_id}, {item.get('title')!r}")
    for question_id, grade in response.get("grades", {}).items():
        if grade["score"] > asked[question_id][0].get("grading", {}).get("pointValue", -1):
            raise ValueError(f"question {question_id} has no grading, or fewer points than the grade")
        key = {answer["value"] for answer in asked[question_id][0]["grading"].get("correctAnswers", {}).get("answers", [])}
        given = set(response["answers"][question_id]) if key else key
        if "correct" in grade and not (given == key if asked[question_id][0].get("choiceQuestion", {}).get("type") == "CHECKBOX" else given <= key):
            raise ValueError(f"the answer to question {question_id} is graded correct, and is not the same as the key")
    navigates = any("goToAction" in option or "goToSectionId" in option for question, _ in asked.values() for option in question.get("choiceQuestion", {}).get("options", []))
    if not navigates and (missing := [known for known, (question, _) in asked.items() if "required" in question and known not in response["answers"]]):
        raise ValueError(f"it does not answer the required questions {missing}")
    collected = form["settings"]["emailCollectionType"] != "DO_NOT_COLLECT"
    if collected != ("respondentEmail" in response):
        raise ValueError(f"it has {'no' if collected else 'a'} respondentEmail, and the form's emailCollectionType is {form['settings']['emailCollectionType']}")


def total_score(response: dict) -> int | float | None:
    """The points of a graded response; None for one without grades."""
    if not response.get("grades"):
        return None
    total = round(sum(grade["score"] for grade in response["grades"].values()), 6)
    return int(total) if total == int(total) else total


# ----------------------------------------------------------------------------------------------------
# The app.


def texts(value) -> list[str]:
    """Every text a person reads in a part of a form."""
    if isinstance(value, dict):
        return [text for name, item in value.items() if name not in ("itemId", "questionId", "goToSectionId", "goToAction", "type", "iconType", "grading") for text in texts(item)]
    return [text for item in value for text in texts(item)] if isinstance(value, list) else [value] if isinstance(value, str) else []


class Forms(App):
    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        """As google-drive, which is the same server."""
        return self.drive.normalize_arguments(tool, arguments)

    @property
    def files(self) -> list[dict]:
        """The forms in Drive."""
        return [file for file in self.state["files"] if file["mimeType"] == FORM]

    def check_state(self) -> None:
        if "google-drive" not in self.apps:
            raise ValueError("google-forms needs google-drive on the same data file, which holds the forms")
        self.drive = self.apps["google-drive"]
        for file in self.files:
            try:
                if wrong := problem(CONTENT, file.get("content"), "content", {}):
                    raise ValueError(wrong)
                self.check(file, file["content"])
            except (Invalid, ValueError) as error:
                raise ValueError(f"form {file['id']}: {error}") from error
        if len({file["content"]["responderUri"] for file in self.files}) != len(self.files):
            raise ValueError("two forms have the same responderUri")

    def check(self, file: dict, form: dict) -> None:
        for part, kind in (("info", "Info"), ("settings", "FormSettings"), ("items", ["Item"])):
            if read(kind, form[part], part) != form[part]:
                raise ValueError(f"{part} must be as the API returns it: camelCase names, and nothing that is null, false or empty")
        if "documentTitle" in form["info"] or "emailCollectionType" not in form["settings"] or form["settings"].get("quizSettings") == {}:
            raise ValueError("it must have settings.emailCollectionType, quizSettings only when it is a quiz, and no info.documentTitle, which is the name of its file")
        if any("itemId" not in item or any("questionId" not in question for question in questions(item)) for item in form["items"]):
            raise ValueError("every item must have an itemId, and every question a questionId")
        check_form(form)
        check_keys(form)
        if form.get("publishState") == {"isPublished": False, "isAcceptingResponses": True}:
            raise ValueError("publishState: a form that is not published cannot accept responses")
        created, changed, now = map(instant, (file["createdTime"], file["modifiedTime"], self.drive.now))
        if not created <= changed <= now:
            raise ValueError("its createdTime, its modifiedTime and the start of the run's date must follow each other")
        if len({response["responseId"] for response in form["responses"]}) != len(form["responses"]):
            raise ValueError("two responses have the same responseId")
        for response in form["responses"]:
            where = f"response {response['responseId']}"
            if not all(re.fullmatch(TIME, response[time]) for time in ("createTime", "lastSubmittedTime")):
                raise ValueError(f"{where}: its times must be UTC, like 2026-02-02T10:14:09Z")
            if not created <= instant(response["createTime"]) <= (sent := instant(response["lastSubmittedTime"])) <= now:
                raise ValueError(f"{where}: the form's createdTime, its createTime, its lastSubmittedTime and the start of the run's date must follow each other")
            if extra := set(response.get("grades", {})) - set(response["answers"]):
                raise ValueError(f"{where}: it has grades for what it does not answer: {sorted(extra)}")
            if sent > changed:
                try:
                    check_response(form, response)
                except ValueError as error:
                    raise ValueError(f"{where}: {error}") from error

    def new_id(self, used: set[str]) -> str:
        """An id like Google's, of 8 hexadecimal digits, that is not in ``used``."""
        while (made := hashlib.sha256(f"google-forms {self.new_number()}".encode()).hexdigest()[:8]) in used:
            pass
        return made

    def fresh(self) -> dict:
        """What every new form has, a copy too: its own address, no responses, and whether it is published."""
        used = {file["content"]["responderUri"] for file in self.files}
        while (uri := f"https://docs.google.com/forms/d/e/1FAIpQLS{hashlib.sha256(f'form {self.new_number()}'.encode()).hexdigest()[:48]}/viewform") in used:
            pass
        published = self.today <= PUBLISHED_UNTIL
        return {"responderUri": uri, "publishState": {"isPublished": published, "isAcceptingResponses": published}, "responses": []}

    def text(self, content: dict) -> str:
        """What Drive's search reads of a form."""
        return "\n".join(texts([content["info"], content["items"]]))

    def copied(self, content: dict, comments: bool) -> dict:
        """The content of a form's copy in Drive."""
        return content | self.fresh()

    def file(self, form_id: str, path: str = "") -> dict:
        """The form's file, which the account must be able to edit."""
        file = self.drive.items.get(form_id)
        if file is None or file["mimeType"] != FORM or not self.drive.sees(file):
            raise HttpError(404, "Requested entity was not found.", f"/{form_id}{path}")
        if not self.drive.may(file, "writer"):
            raise HttpError(403, "The caller does not have permission", f"/{form_id}{path}")
        return file

    # ------------------------------------------------------------------------------------------------
    # The tools.

    def page(self, found: list, size: int, given: str | None, asked: str, path: str) -> tuple[list, str | None]:
        """A page of ``found``, and the next one's token, which is good only for the request it came from."""

        def token(start: int) -> str:
            return base64.urlsafe_b64encode(hashlib.sha256(f"{start}|{asked}".encode()).digest()).decode()

        start = next((at for at in range(1, len(found)) if token(at) == given), None) if given else 0
        if start is None:
            raise HttpError(400, "Invalid page token. Give the token the last page ended with, and the same other arguments", path)
        return found[start:start + size], token(start + size) if start + size < len(found) else None

    @tool
    def create_form(self, user_google_email, title, description=None, document_title=None):
        info = {"title": title, **({"description": description} if description else {})}
        settings = {"emailCollectionType": "DO_NOT_COLLECT" if user_google_email.lower().endswith("@gmail.com") else "VERIFIED"}
        form = {"info": read("Info", info, "info"), "settings": settings, "items": [], **self.fresh()}
        try:
            check_form(form)
        except Invalid as error:
            raise HttpError(400, str(error)) from error
        form_id = self.drive.create(document_title or "Untitled form", FORM, self.drive.items[self.state["root"]], content=form)["id"]
        return (
            f"Successfully created form '{title}' for {user_google_email}. Form ID: {form_id}. "
            f"Edit URL: https://docs.google.com/forms/d/{form_id}/edit. Responder URL: {form['responderUri']}"
        )

    @tool
    def get_form(self, user_google_email, form_id):
        file = self.file(form_id)
        form = file["content"]
        items = [self.shown(item, index) for index, item in enumerate(form["items"], 1)]
        summary = "\n".join(f"  {item['index']}. {item['title']} [{item['type']}]{' (Required)' if item.get('required') else ''}" for item in items)
        return f"""Form Details for {user_google_email}:
- Title: "{form["info"]["title"]}"
- Description: "{form["info"].get("description", "No Description")}"
- Document Title: "{file["name"]}"
- Form ID: {form_id}
- Edit URL: https://docs.google.com/forms/d/{form_id}/edit
- Responder URL: {form["responderUri"]}
- Items ({len(items)} total):
{summary or "  No items found"}
- Items (structured):
{json.dumps(items, indent=2)}"""

    def shown(self, item: dict, index: int) -> dict:
        """forms_tools._serialize_form_item"""
        shown = {"index": index, "itemId": item["itemId"], "title": item.get("title", f"Question {index}"), **({"description": item["description"]} if "description" in item else {})}
        kind = only(item, ITEM_KINDS, "item")
        if kind == "questionItem":
            question = item[kind]["question"]
            asked = only(question, QUESTION_KINDS, "question")
            names = {"textQuestion": "PARAGRAPH" if "paragraph" in question[asked] else "TEXT", "choiceQuestion": question[asked].get("type")}
            shown |= {"type": names.get(asked) or asked.removesuffix("Question").upper(), "required": question.get("required", False), "questionId": question["questionId"]}
            return shown | ({"options": question[asked]["options"]} if asked == "choiceQuestion" else {})
        if kind == "questionGroupItem":
            rows = [{"title": row["rowQuestion"]["title"], "questionId": row["questionId"], "required": row.get("required", False)} for row in questions(item)]
            return shown | {"type": "GRID", "grid": {"rows": rows, "columns": item[kind]["grid"]["columns"]["options"]}}
        return shown | {"type": "PAGE_BREAK" if kind == "pageBreakItem" else "TEXT_ITEM"}

    @tool
    def set_publish_settings(self, user_google_email, form_id, is_published, is_accepting_responses):
        path = ":setPublishSettings"
        form = self.file(form_id, path)["content"]
        if "publishState" not in form:
            raise HttpError(400, "This is a legacy form, which does not support publish settings.", f"/{form_id}{path}")
        if is_accepting_responses and not is_published:
            raise HttpError(400, "A form that is not published cannot accept responses: to unpublish it, set is_accepting_responses to false too.", f"/{form_id}{path}")
        form["publishState"] = {"isPublished": is_published, "isAcceptingResponses": is_accepting_responses}
        return f"Successfully updated publish settings for form {form_id} for {user_google_email}. Published: {is_published}, Accepting responses: {is_accepting_responses}"

    @tool
    def get_form_response(self, user_google_email, form_id, response_id):
        path = f"/responses/{response_id}"
        response = next((known for known in self.file(form_id, path)["content"]["responses"] if known["responseId"] == response_id), None)
        if response is None:
            raise HttpError(404, "Requested entity was not found.", f"/{form_id}{path}")
        lines = []
        for question_id, answer in response["answers"].items():
            text = ", ".join(answer)
            if grade := response.get("grades", {}).get(question_id):
                text += f" (score {grade['score']}{', correct' if 'correct' in grade else ''}{', feedback: ' + grade['feedback'] if 'feedback' in grade else ''})"
            lines.append(f"  Question ID {question_id}: {text}")
        total = total_score(response)
        return "\n".join([
            f"Form Response Details for {user_google_email}:", f"- Form ID: {form_id}", f"- Response ID: {response_id}",
            f"- Created: {response['createTime']}", f"- Last Submitted: {response['lastSubmittedTime']}",
            *([f"- Respondent: {response['respondentEmail']}"] if "respondentEmail" in response else []),
            *([f"- Total Score: {total}"] if total is not None else []),
            "- Answers:", *(lines or ["  No answers found"]),
        ])

    @tool
    def list_form_responses(self, user_google_email, form_id, page_size, page_token=None):
        path = f"/{form_id}/responses"
        found = sorted(self.file(form_id, "/responses")["content"]["responses"], key=lambda response: instant(response["lastSubmittedTime"]))
        if page_size < 0:
            raise HttpError(400, "page_size must be 0 or more", path)
        shown, token = self.page(found, min(page_size or MOST_RESPONSES, MOST_RESPONSES), page_token, form_id, path)
        if not shown:
            return f"No responses found for form {form_id} for {user_google_email}."
        lines = []
        for index, response in enumerate(shown, 1):
            total = total_score(response)
            lines.append(
                f"  {index}. Response ID: {response['responseId']} | Created: {response['createTime']} | Last Submitted: {response['lastSubmittedTime']} | Answers: {len(response['answers'])}"
                + (f" | Respondent: {response['respondentEmail']}" if "respondentEmail" in response else "") + (f" | Score: {total}" if total is not None else "")
            )
        return "\n".join([
            f"Form Responses for {user_google_email}:", f"- Form ID: {form_id}", f"- Total responses returned: {len(shown)}", "- Responses:", *lines,
            f"Next page token: {token}" if token else "No more pages.",
        ])

    @tool
    def batch_update_form(self, user_google_email, form_id, requests):
        path = ":batchUpdate"
        file, replies = self.file(form_id, path), []
        form = file["content"]
        try:
            if not requests:
                raise Invalid("Must specify at least one request.")
            for index, request in enumerate(requests):
                asked = read("Request", request, f"requests[{index}]")
                kind = only(asked, tuple(TYPES["Request"]), f"requests[{index}]")
                try:
                    replies.append(getattr(self, f"_{kind}")(file, asked[kind]))
                    check_form(form)
                except Invalid as error:
                    raise Invalid(f"Invalid requests[{index}].{kind}: {error}") from error
            check_keys(form)
        except Invalid as error:
            raise HttpError(400, str(error), f"/{form_id}{path}") from error
        self.drive.stamp(file)
        self.drive.bump(file)
        return f"""Batch Update Completed:
- Form ID: {form_id}
- URL: https://docs.google.com/forms/d/{form_id}/edit
- Requests Applied: {len(requests)}
- Replies Received: {len(replies)}

Update Results:
""" + "\n".join(f"  Request {index}: {reply}" for index, reply in enumerate(replies, 1))

    # ------------------------------------------------------------------------------------------------
    # The requests of a batch: each changes the form, which is checked after it, and answers what the connector says of it.

    def at(self, request: dict, field: str, count: int) -> int:
        """The index a request gives, below ``count``."""
        index = request.get(field, {}).get("index")
        if index is None:
            raise Invalid(f"{field}.index is required")
        if not 0 <= index < count:
            raise Invalid(f"{field}.index must be in the range [0, {count}), not {index}. The first item has index 0")
        return index

    def identify(self, form: dict, item: dict) -> None:
        """New ids for what has none."""
        used = {known["itemId"] for known in form["items"] if "itemId" in known} | {question["questionId"] for known in form["items"] for question in questions(known) if "questionId" in question}
        for part, name in ((item, "itemId"), *((question, "questionId") for question in questions(item))):
            if name not in part:
                part[name] = self.new_id(used)
            used.add(part[name])

    def _createItem(self, file: dict, request: dict) -> str:
        index = self.at(request, "location", len(file["content"]["items"]) + 1)
        item = request.get("item", {})
        self.identify(file["content"], item)
        file["content"]["items"].insert(index, item)
        made = [question["questionId"] for question in questions(item)]
        return f"Created item {item['itemId']}" + (f" (Question IDs: {', '.join(made)})" if made else "")

    def _updateItem(self, file: dict, request: dict) -> str:
        item = file["content"]["items"][self.at(request, "location", len(file["content"]["items"]))]
        update("Item", item, request.get("item", {}), request.get("updateMask", ""), "item")
        self.identify(file["content"], item)
        return "Operation completed"

    def _deleteItem(self, file: dict, request: dict) -> str:
        del file["content"]["items"][self.at(request, "location", len(file["content"]["items"]))]
        return "Operation completed"

    def _moveItem(self, file: dict, request: dict) -> str:
        count = len(file["content"]["items"])
        old, new = self.at(request, "originalLocation", count), self.at(request, "newLocation", count)
        file["content"]["items"].insert(new, file["content"]["items"].pop(old))
        return "Operation completed"

    def _updateFormInfo(self, file: dict, request: dict) -> str:
        info, mask = request.get("info", {}), request.get("updateMask", "")
        name = info.pop("documentTitle", file["name"] if mask.strip() == "*" else None)
        if name != file["name"] and (mask.strip() == "*" or "documentTitle" in map(str.strip, camel(mask).split(","))):
            raise Invalid("info.documentTitle cannot be modified by a batchUpdate request; it is the file's name in Google Drive, where it can be changed")
        update("Info", file["content"]["info"], info, mask, "info")
        return "Operation completed"

    def _updateSettings(self, file: dict, request: dict) -> str:
        settings = file["content"]["settings"]
        update("FormSettings", settings, request.get("settings", {}), request.get("updateMask", ""), "settings")
        if "emailCollectionType" not in settings:
            raise Invalid("settings.emailCollectionType must be DO_NOT_COLLECT, VERIFIED or RESPONDER_INPUT. To change only the quiz, set updateMask to quizSettings.isQuiz")
        if not settings.get("quizSettings"):
            settings.pop("quizSettings", None)
            for item in file["content"]["items"]:
                for question in questions(item):
                    question.pop("grading", None)
        return "Operation completed"
