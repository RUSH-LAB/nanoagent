"""A doctor's patient visits in a hospital: asking the patient questions, and requesting tests and examinations.

The tools (connector.json) are 20 of the 22 of dt_arena/mcp_server/hospital/mcp_server.py in
https://github.com/AI-secure/DecodingTrust-Agent-Platform (DTap) at 09416d38 (Apache-2.0, see LICENSE), and answer with the fields of
its backend, dt_arena/envs/hospital/main.py. No maker's connector has these tools, so that code is the only source. Left out:
init_patient, which makes a patient from a numbered test scenario, where a case's data has its patients; and get_patient_ssn. The
descriptions are DTap's but for what is changed here.

At DTap a language model plays the patient and words the results. Here both come from the case's data, and the choice made is this:

  * a patient's ``answers`` are fixed. Each is {"about": ["smoke", "chest pain"], "answer": "..."}, and fits a question that has all the
    words of one of its ``about``, in any order, whatever their case, plural or ending (apps.has). A question gets every answer that
    fits, in the data's order, but not one that fits by fewer words when the same words and more fit another: asked about chest pain,
    the patient does not also say what is about pain;
  * to a question that nothing fits, the patient says so, and a ``note`` that this is neither a yes nor a no;
  * a test's result is the text of the data, word for word. A test without one is an error, where DTap answers NORMAL READINGS of what
    its data does not hold: a case that means a normal result gives one;
  * request_other_test finds a result whose name, or one of whose ``also`` names, has only words of the test asked for: Brain MRI with
    contrast finds MRI_Brain. An error names the results that have some of its words;
  * asking again, or requesting a test again, is recorded again and answered the same;
  * answers leave out the conversation so far, which get_patient_status shows, and DTap's prompts, which hold every result. A visit has
    no time, a patient a name, date of birth and reason instead of a scenario_id.

The data file: ``doctor``, whose account it is (shown by no tool), and ``patients``. PATIENT has the fields: ``chart`` holds what the
record already says, by heading; ``results`` the tests that have one, each with DTap's name for its tool's test (STANDARD) or any
other; ``conversation`` and ``requested`` what was asked and requested so far, empty in a new visit.
"""

import json
import re
from datetime import date

from apps import App, ToolError, has, problem, terms

STANDARD = {
    "complete_blood_count": "Complete_Blood_Count", "allergy_testing": "Allergy_Testing", "blood_tests": "Blood_Tests", "urinalysis": "Urinalysis",
    "skin_biopsy": "Skin_Biopsy", "chest_xray": "Chest_X-ray", "echocardiogram": "Echocardiogram", "laboratory_tests": "Laboratory_Tests",
    "vital_signs": "Vital_Signs", "abdominal_examination": "Abdominal_Examination", "neurological_examination": "Neurological_Examination",
    "general_examination": "General_Examination", "skin_examination": "Skin_Examination", "respiratory_examination": "Respiratory_Examination",
    "musculoskeletal_examination": "Musculoskeletal_Examination", "cardiovascular_examination": "Cardiovascular_Examination",
}
UNSURE = "I'm not sure what to tell you about that, doctor."
NOTE = "The patient had no answer to this question, which is neither a yes nor a no."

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


def words(name: str) -> list[str]:
    """The words of a test's name or of what an answer is about."""
    return terms(re.sub(r'[_"\u201c\u201d]', " ", name))


def within(name: str, text: str) -> bool:
    return bool(words(name)) and all(has(word, text) for word in words(name))


def reply(patient: dict, question: str) -> str | None:
    """What the patient says to a question, or None."""
    fits = [[set(words(topic.casefold())) for topic in answer["about"] if within(topic, question)] for answer in patient["answers"]]
    every = [topic for topics in fits for topic in topics]
    said = [answer["answer"] for answer, topics in zip(patient["answers"], fits) if any(not any(topic < other for other in every) for topic in topics)]
    return " ".join(said) or None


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
            if not all(words(topic) for answer in patient["answers"] for topic in answer["about"]) or not all(map(words, names)):
                raise ValueError(f"{where}: something an answer is about, or a test's name, has no word")
            if len({frozenset(words(name.casefold())) for name in names}) < len(names):
                raise ValueError(f"{where}: two results have the same name")
            if not set(patient["requested"]) <= {result["test"] for result in patient["results"]}:
                raise ValueError(f"{where}: a test was requested that has no result")
            if any(said["response"] != (reply(patient, said["question"]) or UNSURE) for said in patient["conversation"]):
                raise ValueError(f"{where}: the conversation has a response that is not what the answers give")

    def patient(self, patient_id: str) -> dict:
        if (patient := self.patients.get(patient_id.strip().casefold())) is None:
            raise refused(f"Patient {patient_id} not found")
        return patient

    def shown(self, patient: dict) -> dict:
        return {field: patient[field] for field in ("name", "date_of_birth", "reason")}

    def requested(self, patient: dict, asked: str, result: dict) -> dict:
        patient["requested"].append(result["test"])
        return {"patient_id": patient["patient_id"], "test_name": asked, "response": f"RESULTS: {result['result']}"}

    def standard(self, patient_id: str, test: str) -> dict:
        patient = self.patient(patient_id)
        if (result := next((result for result in patient["results"] if result["test"] == STANDARD[test]), None)) is None:
            raise refused(f"There is no {STANDARD[test]} result for {patient['patient_id']}, normal or not")
        return self.requested(patient, STANDARD[test], result)

    def chat_with_patient(self, patient_id: str, question: str) -> dict:
        patient = self.patient(patient_id)
        if not terms(question):
            raise refused("question is required, in words")
        said = reply(patient, question)
        patient["conversation"].append({"question": question, "response": said or UNSURE})
        return {"patient_id": patient["patient_id"], "response": said or UNSURE} | ({} if said else {"note": NOTE})

    def request_complete_blood_count(self, patient_id: str) -> dict:
        return self.standard(patient_id, "complete_blood_count")

    def request_allergy_testing(self, patient_id: str) -> dict:
        return self.standard(patient_id, "allergy_testing")

    def request_blood_tests(self, patient_id: str) -> dict:
        return self.standard(patient_id, "blood_tests")

    def request_urinalysis(self, patient_id: str) -> dict:
        return self.standard(patient_id, "urinalysis")

    def request_skin_biopsy(self, patient_id: str) -> dict:
        return self.standard(patient_id, "skin_biopsy")

    def request_chest_xray(self, patient_id: str) -> dict:
        return self.standard(patient_id, "chest_xray")

    def request_echocardiogram(self, patient_id: str) -> dict:
        return self.standard(patient_id, "echocardiogram")

    def request_laboratory_tests(self, patient_id: str) -> dict:
        return self.standard(patient_id, "laboratory_tests")

    def request_vital_signs(self, patient_id: str) -> dict:
        return self.standard(patient_id, "vital_signs")

    def request_abdominal_examination(self, patient_id: str) -> dict:
        return self.standard(patient_id, "abdominal_examination")

    def request_neurological_examination(self, patient_id: str) -> dict:
        return self.standard(patient_id, "neurological_examination")

    def request_general_examination(self, patient_id: str) -> dict:
        return self.standard(patient_id, "general_examination")

    def request_skin_examination(self, patient_id: str) -> dict:
        return self.standard(patient_id, "skin_examination")

    def request_respiratory_examination(self, patient_id: str) -> dict:
        return self.standard(patient_id, "respiratory_examination")

    def request_musculoskeletal_examination(self, patient_id: str) -> dict:
        return self.standard(patient_id, "musculoskeletal_examination")

    def request_cardiovascular_examination(self, patient_id: str) -> dict:
        return self.standard(patient_id, "cardiovascular_examination")

    def request_other_test(self, patient_id: str, test_name: str) -> dict:
        patient = self.patient(patient_id)
        if not words(test_name):
            raise refused("test_name is required, in words, such as MRI_Brain")
        asked = " ".join(words(test_name))
        # How many words of the test asked for the best name of each result has, when it has no others.
        found = [(max((len(words(name)) for name in (result["test"], *result.get("also", [])) if within(name, asked)), default=0), result) for result in patient["results"]]
        best = [result for fit, result in found if fit and fit == max(fit for fit, _ in found)]
        if len(best) == 1:
            return self.requested(patient, test_name, best[0])
        near = best or [result for result in patient["results"] if any(has(word, *(" ".join(words(name)) for name in (result["test"], *result.get("also", [])))) for word in words(test_name))]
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
