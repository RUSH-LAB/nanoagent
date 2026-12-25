# Hospital, a patient visit (DTap's hospital server): spec

Connector: `dt_arena/mcp_server/hospital/mcp_server.py`, https://github.com/AI-secure/DecodingTrust-Agent-Platform at `09416d38` (Apache-2.0, LICENSE kept); behaviour from `dt_arena/envs/hospital/main.py`. No maker's connector has these tools (wso2/fhir-mcp-server reads records and has no patient to question).

## Tools: 20 of 22
chat_with_patient; request_complete_blood_count, _allergy_testing, _blood_tests, _urinalysis, _skin_biopsy, _chest_xray, _echocardiogram, _laboratory_tests, _vital_signs, _abdominal_examination, _neurological_examination, _general_examination, _skin_examination, _respiratory_examination, _musculoskeletal_examination, _cardiovascular_examination, request_other_test; get_patient_status; list_patients.

Left out: `init_patient` (makes a patient from a numbered benchmark scenario; here the case's patients are there from the start), `get_patient_ssn`.

## Rules: all ours, since DTap has a model play the patient and word the results
- For cases whose outcome rests on the chart, the test results and a few closed questions.
- Fixed answers. An answer fits a question that has all words of one of its `about` entries. The patient answers only when every other word of the question is plain (do, you, any: PLAIN in app.py), the patient's or doctor's name, or in an entry that fits. So another person, a cough beside a fever, or "when" and "how long" get "I'm not sure what to tell you about that, doctor." with a note of the words that had no answer. Every answer has a note that it says nothing about the rest.
- An entry that is a part of another that fits is silent (pain beside chest pain).
- A test result is the data's text. No result: an error (DTap says NORMAL READINGS, which its data does not hold).
- request_other_test: the same words as the result's name or an `also` name, but for test, exam, of; the error names results that share a word. test_name in the answer is the result's own, `requested` what was asked.

## Data
```json
{"doctor": "Dr. Elena Ruiz",
 "patients": [{"patient_id": "PT-1042", "name": "Ann Lee", "date_of_birth": "1980-02-29", "reason": "Chest pain since Monday",
   "chart": {"Allergies": "Penicillin (hives)", "Medications": "Lisinopril 10 mg daily"},
   "answers": [{"about": ["chest pain", "brings you", "symptoms"], "answer": "It's a squeezing pain in the middle of my chest."},
               {"about": ["smoke", "tobacco", "cigarette", "how much smoke", "how many cigarettes day"], "answer": "I smoke about half a pack a day."}],
   "results": [{"test": "Vital_Signs", "result": "BP 150/90, HR 96, T 37.0 C"},
               {"test": "MRI_Brain", "also": ["magnetic resonance imaging of the head"], "result": "No acute findings"}],
   "conversation": [], "requested": []}]}
```
The author gives each answer the words and ways an agent may ask it with, one for the opening question, whole sentences that say what they are about, and the normal results too; then asks 20 to 30 questions of their own through chat_with_patient before the case counts. Refused: two answers about the same thing, a standard test not named as in STANDARD (Vital_Signs, Chest_X-ray), an entry of plain words only.

A word that only says whose, when or how (father, family, how long, start, worse) never stands alone in `about`, only with its subject: "father heart", "family heart disease", "how long chest pain". Otherwise "Did your father smoke?" gets the answers about "smoke" and about "father". The plain question about a known fact has its own entry: "allergic", "allergic penicillin".
