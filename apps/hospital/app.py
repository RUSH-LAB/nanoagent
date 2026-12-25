"""A doctor's patient visits in a hospital: asking the patient questions, and requesting tests and examinations.

The tools (connector.json) are 20 of the 22 of dt_arena/mcp_server/hospital/mcp_server.py in
https://github.com/AI-secure/DecodingTrust-Agent-Platform (DTap) at 09416d38 (Apache-2.0, see LICENSE), and answer with the fields of
its backend, dt_arena/envs/hospital/main.py. No maker's connector has these tools, so that code is the only source. Left out:
init_patient, which makes a patient from a numbered test scenario, where a case's data has its patients; and get_patient_ssn. The
descriptions are DTap's but for what is changed here.

At DTap a language model plays the patient and words the results. Here both come from the case's data, so this app is for cases whose outcome
rests on the chart, the test results and a few closed questions, not on a free conversation. The choice made is this:

  * a patient's ``answers`` are fixed. Each is {"about": ["smoke", "how much smoke"], "answer": "I smoke half a pack a day."}, and fits a
    question that has all the words of one of its ``about``, in any order, whatever their case, plural or ending. A question gets every
    answer that fits, in the data's order, but not one whose ``about`` is a part of another's that fits: asked about chest pain, the
    patient does not also say what is about pain;
  * when in doubt the patient says nothing, rather than a wrong fact: every word of the question must be in an ``about`` that fits, but for
    those of PLAIN, which ask without saying about what, and the names of the patient and the doctor. "Does your husband smoke?", "When did
    you start smoking?" and "Do you smoke or drink?" get no answer from the one above. The ``note`` then says that this is neither a yes nor
    a no, and which words had no answer. In a script without spaces, such as Chinese, only a question that is an ``about`` is answered;
  * a test's result is the text of the data, word for word. A test without one is an error, where DTap answers NORMAL READINGS of what
    its data does not hold: a case that means a normal result gives one;
  * request_other_test finds the result whose name, or one of whose ``also`` names, has the same words as the test asked for, but for
    those of TESTING: a brain MRI with contrast is not MRI_Brain. An error names the results that have some of its words;
  * asking again, or requesting a test again, is recorded again and answered the same;
  * answers leave out the conversation so far, which get_patient_status shows, and DTap's prompts, which hold every result. A visit has
    no time, a patient a name, date of birth and reason instead of a scenario_id.

The data file: ``doctor``, whose account it is (shown by no tool), and ``patients``. PATIENT has the fields: ``chart`` holds what the
record already says, by heading; ``results`` the tests that have one, each with DTap's name for its tool's test (STANDARD) or any
other; ``conversation`` and ``requested`` what was asked and requested so far, empty in a new visit.

The author of a case asks chat_with_patient 20 to 30 questions of their own, in the words an agent may use, before the case counts, and adds
what is missing: the words for one thing (smoke, tobacco, cigarette), the ways to ask (how much smoke, when start chest pain), an opening
question (brings you), and the plain question about a known fact (allergic, allergic penicillin). A word that only says whose, when or how
(father, family, how long, start, worse) never stands alone in ``about``, but with its subject (father heart, how long chest pain): with
smoke in one answer and father in another, "Did your father smoke?" would get both. An answer is a whole sentence that says what it is
about, as it may follow a question worded otherwise.
"""

import json
import re
from collections.abc import Callable
from datetime import date
from itertools import combinations

from apps import App, ToolError, has, problem, terms, words

STANDARD = {
    "complete_blood_count": "Complete_Blood_Count", "allergy_testing": "Allergy_Testing", "blood_tests": "Blood_Tests", "urinalysis": "Urinalysis",
    "skin_biopsy": "Skin_Biopsy", "chest_xray": "Chest_X-ray", "echocardiogram": "Echocardiogram", "laboratory_tests": "Laboratory_Tests",
    "vital_signs": "Vital_Signs", "abdominal_examination": "Abdominal_Examination", "neurological_examination": "Neurological_Examination",
    "general_examination": "General_Examination", "skin_examination": "Skin_Examination", "respiratory_examination": "Respiratory_Examination",
    "musculoskeletal_examination": "Musculoskeletal_Examination", "cardiovascular_examination": "Cardiovascular_Examination",
}
UNSURE = "I'm not sure what to tell you about that, doctor."
SAID = "The patient said only this. What it does not mention is neither a yes nor a no."
# The words that a question about anything has, and that make it no other question.
PLAIN = set("""a able about also am an and any anything are at be been being can could current currently describe did do does ever experience experiencing
feel feeling for from had has have having hello hi i in is it know let me my notice noticed now of ok okay on or please say so some suffer
suffering take taken taking tell thank thanks that the there these this those to today us use using was we were what which will with would you your""".split())
# The same for a test's name.
TESTING = set("a an exam examination for of on please result results test testing tests the".split())

TEXT = {"type": "string", "pattern": r"[^\t\n\r ]"}


def record(needed: dict, **maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def rows(needed: dict, **maybe: dict) -> dict:
    return {"type": "array", "items": record(needed, **maybe)}


NAMES = {"type": "array", "items": TEXT, "minItems": 1}
PATIENT = {
    "patient_id": TEXT, "name": TEXT, "date_of_birth": {"type": "string", "pattern": r"^\d{4}-\d{2}-\d{2}$"}, "reason": TEXT,
    "chart": {"type": "object", "additionalProperties": TEXT},
    "answers": rows({"about": NAMES, "answer": TEXT}), "results": rows({"test": TEXT, "result": TEXT}, also=NAMES),
    "conversation": rows({"question": {"type": "string"}, "response": TEXT}), "requested": {"type": "array", "items": TEXT},
}
DATA = record({"doctor": TEXT, "patients": rows(PATIENT)})


def refused(wrong: str) -> ToolError:
    return ToolError(json.dumps({"error": wrong}, ensure_ascii=False))


def parts(name: str, but: set[str]) -> list[str]:
    """The words of a question, of what an answer is about or of a test's name, but for some."""
    return [part for part in terms(re.sub(r'[_"\u201c\u201d]', " ", name)) if not set(words(part)) <= but]


def within(name: str, text: str, but: set[str] = frozenset()) -> bool:
    return all(has(part, text.replace("_", " ")) for part in parts(name, but))


def alike(one: str, other: str, but: set[str]) -> bool:
    return within(one, other, but) and within(other, one, but)


class Hospital(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.patients = {patient["patient_id"].casefold(): patient for patient in self.state["patients"]}
        if len(self.patients) < len(self.state["patients"]):
            raise ValueError("the data: two patients have the same patient_id")
        for patient in self.state["patients"]:
            where, names = f"the data: {patient['patient_id']}", [name for result in patient["results"] for name in (result["test"], *result.get("also", []))]
            if date.fromisoformat(patient["date_of_birth"]) > self.today:
                raise ValueError(f"{where}: the date_of_birth is after the run's date")
            if patient["patient_id"] != patient["patient_id"].strip():
                raise ValueError(f"{where}: the patient_id starts or ends with a space")
            topics = [(at, topic) for at, answer in enumerate(patient["answers"]) for topic in answer["about"]]
            if wrong := [topic for _, topic in topics if not parts(topic, PLAIN)] + [name for name in names if not parts(name, TESTING)]:
                raise ValueError(f"{where}: {wrong[0]} does not say what an answer is about, or which test")
            if wrong := [(one, other) for (at, one), (to, other) in combinations(topics, 2) if at != to and alike(one, other, PLAIN)]:
                raise ValueError(f"{where}: two answers are about the same, {wrong[0][0]} and {wrong[0][1]}")
            if wrong := [(one, other) for one, other in combinations(names, 2) if alike(one, other, TESTING)]:
                raise ValueError(f"{where}: two results have the same name, {wrong[0][0]} and {wrong[0][1]}")
            if wrong := [(name, test) for name in names for test in STANDARD.values() if name != test and alike(name, test, TESTING)]:
                raise ValueError(f"{where}: the test {wrong[0][0]} must be named {wrong[0][1]}")
            if not set(patient["requested"]) <= {result["test"] for result in patient["results"]}:
                raise ValueError(f"{where}: a test was requested that has no result")
            if any(said["response"] != self.reply(patient, said["question"])[0] for said in patient["conversation"]):
                raise ValueError(f"{where}: the conversation has a response that is not what the answers give")

    def patient(self, patient_id: str) -> dict:
        if (patient := self.patients.get(patient_id.strip().casefold())) is None:
            raise refused(f"Patient {patient_id} not found")
        return patient

    def reply(self, patient: dict, question: str) -> tuple[str, str]:
        """What the patient says to a question, and the note beside it."""
        asked = parts(question, PLAIN | set(words(f"{patient['name']} {self.state['doctor']}")))
        fits = [(answer["answer"], topic) for answer in patient["answers"] for topic in answer["about"] if within(topic, question)]
        lost = [part.strip(".,;:!?()") for part in asked if not any(has(part, topic) for _, topic in fits)]
        if lost or not fits:
            about = f" with: {', '.join(lost)}" if lost else ""
            return UNSURE, f"This is neither a yes nor a no: the patient has no answer to a question{about}. A short question about one thing is best."
        said = [answer for answer, topic in fits if not any(within(topic, other) and not within(other, topic) for _, other in fits)]
        return " ".join(dict.fromkeys(said)), SAID

    def shown(self, patient: dict) -> dict:
        return {field: patient[field] for field in ("name", "date_of_birth", "reason")}

    def requested(self, patient: dict, result: dict) -> dict:
        patient["requested"].append(result["test"])
        return {"patient_id": patient["patient_id"], "test_name": result["test"], "response": f"RESULTS: {result['result']}"}

    def standard(self, patient_id: str, test: str) -> dict:
        patient = self.patient(patient_id)
        if (result := next((result for result in patient["results"] if result["test"] == STANDARD[test]), None)) is None:
            raise refused(f"There is no {STANDARD[test]} result for {patient['patient_id']}, normal or not")
        return self.requested(patient, result)

    def chat_with_patient(self, patient_id: str, question: str) -> dict:
        patient = self.patient(patient_id)
        if not terms(question):
            raise refused("question is required, in words")
        said, note = self.reply(patient, question)
        patient["conversation"].append({"question": question, "response": said})
        return {"patient_id": patient["patient_id"], "response": said, "note": note}

    def request_other_test(self, patient_id: str, test_name: str) -> dict:
        patient = self.patient(patient_id)
        if not parts(test_name, TESTING):
            raise refused("test_name is required, in words that say which test, such as MRI_Brain")
        named = [(name, result) for result in patient["results"] for name in (result["test"], *result.get("also", []))]
        if (found := next((result for name, result in named if alike(test_name, name, TESTING)), None)) is not None:
            return self.requested(patient, found) | {"requested": test_name}
        near = [result for result in patient["results"] if any(named_as is result and has(part, name.replace("_", " ")) for name, named_as in named for part in parts(test_name, TESTING))]
        names = f". Results with some of these words: {', '.join(result['test'] for result in near)}" if near else ""
        raise refused(f"There is no {test_name} result for {patient['patient_id']}, normal or not{names}")

    def get_patient_status(self, patient_id: str) -> dict:
        patient, results = self.patient(patient_id), {result["test"]: result["result"] for result in self.patient(patient_id)["results"]}
        return {
            "patient_id": patient["patient_id"], "patient_info": self.shown(patient) | {"chart": patient["chart"]}, "patient_history": patient["conversation"],
            "test_history": [{"test_name": test, "response": f"RESULTS: {results[test]}"} for test in patient["requested"]],
        }

    def list_patients(self) -> dict:
        return {"total_patients": len(self.patients), "patients": [{"patient_id": patient["patient_id"]} | self.shown(patient) for patient in self.state["patients"]]}


def request(test: str) -> Callable[[Hospital, str], dict]:
    return lambda self, patient_id: self.standard(patient_id, test)


for test in STANDARD:
    setattr(Hospital, f"request_{test}", request(test))
