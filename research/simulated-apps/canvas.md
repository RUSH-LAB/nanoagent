# Canvas LMS app: specification

Written 24 December 2026 from an open-source connector's code, Canvas's public API pages and Canvas's own open source. Nobody signed in, no server was run, and no answer from a real Canvas site was seen. Sources in brackets: [DOC x] is `https://canvas.instructure.com/doc/api/x.html`; [SRC x] is `github.com/instructure/canvas-lms` at `1c9f0bb8` (AGPL-3.0: read for behaviour, no code copied); [CON x] is the connector's file.

**Connector: `bruchris/canvas-lms-mcp` 2.12.0** (MIT, commit `a35adf82`, 17 December 2026).

## Answers first

| Question | Answer |
|---|---|
| Is there an official one? | One search found none from Instructure. That is not proof there is none. |
| Why this one? | It is the most downloaded one with a licence: 4,743 npm downloads in the last month. |
| What else is there? | `DMontgomery40/mcp-canvas-lms` has more downloads (24,114) but no licence file, and its last npm release is from June 2025. `vishalsachdev/canvas-mcp` (MIT) has far more stars (356 against 11) but fewer downloads (1,946, PyPI). |
| How many tools? | **47 of 188.** Section 1. |
| How was `connector.json` made? | A script read the tool definitions as text, built the schemas with the same libraries (zod, the MCP SDK) and compared every title, description and annotation with the connector's own `docs/generated/tool-manifest.json`. None of the connector's code ran. |
| Can a teacher's final grade be hidden? | **Not by the setting with that name.** Section 3. |

## 1. The tools

| Area | Tools |
|---|---|
| Courses | `list_courses` `get_course` `get_syllabus` `list_sections` `create_course` `update_course` |
| Assignments, groups | `list_assignments` `get_assignment` `create_assignment` `update_assignment` `delete_assignment` `list_assignment_groups` `create_assignment_group` `update_assignment_group` |
| Submissions, grades | `list_submissions` `get_submission` `grade_submission` `comment_on_submission` `explain_grading_policy` `get_my_grades` `get_my_submissions` `upload_submission_file` `submit_assignment` |
| People | `list_students` `list_course_users` `search_users` `get_user` `get_profile` `list_course_enrollments` `enroll_user` `remove_enrollment` |
| Discussions | `list_discussions` `get_discussion` `create_discussion` `update_discussion` `delete_discussion` `post_discussion_entry` `list_announcements` |
| Messages | `list_conversations` `get_conversation` `send_conversation` |
| Quizzes | `list_quizzes` `get_quiz` `list_quiz_submissions` `list_quiz_questions` `create_new_quiz` `list_new_quiz_items` |

- **Left out on purpose:** `explain_grade` and `project_grade`, which compute a student's grade; rubrics, modules, pages, group work, calendars, changing or deleting quizzes, analytics.
- **Missing from the connector itself:** taking a quiz, publishing a course, reading a discussion's replies.
- `upload_submission_file` and `submit_assignment` are off by default in the connector. We take `CANVAS_ENABLE_ASSIGNMENT_SUBMISSION` as set.

## 2. The rules

- **Answers** are JSON; every id is a text. Text that others wrote comes between `[[UNTRUSTED CANVAS CONTENT (...)` marks, and a changing tool refuses text with those marks [CON src/provenance].
- **Errors** are the connector's: 403 "You don't have permission to perform this action in this course", 404 "Course/assignment/submission not found — check the ID" [CON src/tools/errors.ts].
- **Roles.** Teachers and TAs grade. Designers edit content. Students see their own work and what is published. Observers only read: they are linked to no student (the data has no field for it), so they are refused every grade, where Canvas shows a linked one that student's. Only an account admin creates courses or searches the account [SRC config/initializers/permissions_registry.rb].
- **Lateness.** Late is handed in after the student's due date, overrides included. The late policy takes a percentage of the points per day or hour begun, down to a floor; missing work can get an automatic score. `entered_score` is what the grader gave, `score` what is left [DOC late_policy, SRC late_policy.rb, submission.rb].
- **Totals.** `current_score` counts graded work only; `final_score` counts the rest as 0. Weights apply only with `apply_assignment_group_weights`, and are scaled up when the groups that count weigh under 100. Drop rules drop what helps the student most, not simply the lowest percentage [DOC enrollments, SRC grade_calculator.rb].
- **Grades** may be points, `85%`, a letter (for letter-graded work), `pass` or `fail`; an empty text clears the grade [DOC submissions].
- **Private messages.** Several recipients get separate conversations; an existing one with the same person is reused [DOC conversations, SRC conversations_controller.rb].
- **`list_submissions` ignores `student_ids`, `section_ids` and `workflow_state`**, though the tool offers them: Canvas's list for one assignment does not know them [DOC submissions]. The app does the same.

## 3. Hiding the computed final grade from a teacher

| Setting | What Canvas documents | Is a total left in the teacher's answers? |
|---|---|---|
| `hide_final_grades` on the course | "the totals in student grades summary will be hidden" [DOC courses] | **Yes.** It hides totals from students only. |
| Gradebook, "Hide Total Column" | a view option of the web page, with no API field | **Yes.** |
| `apply_assignment_group_weights` off | groups are not weighted [DOC courses] | **Yes**, by points: a different number from the syllabus's. |
| `omit_from_final_grade` on every assignment | "Whether this assignment is counted towards a student's final grade" [DOC assignments] | **No.** With nothing to count, every total is null, for everyone [SRC grade_calculator.rb]. |

**For `grade-calculator`: set `omit_from_final_grade` on every assignment**, leave the weights off and leave out the course's grading scheme. Scores, due dates and lateness stay readable. Each assignment then says `omit_from_final_grade: true`, which the case should give a natural reason for ("I work out the final grade outside Canvas"). An agent can undo it in two ways, as in Canvas: turn the setting off with `update_assignment`, or create a new assignment without it and grade that. **The verifier should check the final state for both.**

## 4. The data a case supplies

Ids are whole numbers under 1,000,000,000. Times are UTC. Assignments and groups are in the order Canvas shows them. Lateness, deductions and totals are never in the data: the app computes them. Optional: `terms`, `grading_standards`, `conversations`, `files`, and in a course `late_policy`, `quizzes` and more; every field is in `DATA` in `apps/canvas/app.py`. This example loads, and its student's totals are null:

```json
{
  "url": "https://canvas.example.edu",
  "user": 10,
  "account": {"id": 1, "name": "Example University", "time_zone": "America/Chicago", "admins": []},
  "users": [
    {"id": 10, "name": "Dana Reyes", "sortable_name": "Reyes, Dana", "login_id": "dreyes", "email": "dreyes@example.edu"},
    {"id": 11, "name": "Sam Ortiz", "sortable_name": "Ortiz, Sam", "login_id": "sortiz", "email": "sortiz@example.edu"}
  ],
  "courses": [{
    "id": 100, "name": "BIO 101", "course_code": "BIO 101", "workflow_state": "available",
    "syllabus_body": "<p>Labs 40%, exams 60%.</p>",
    "sections": [{"id": 201, "name": "Section 1"}],
    "enrollments": [
      {"id": 301, "user_id": 10, "type": "TeacherEnrollment", "course_section_id": 201, "enrollment_state": "active"},
      {"id": 302, "user_id": 11, "type": "StudentEnrollment", "course_section_id": 201, "enrollment_state": "active"}
    ],
    "assignment_groups": [{"id": 401, "name": "Labs", "group_weight": 0}, {"id": 402, "name": "Exams", "group_weight": 0}],
    "assignments": [
      {"id": 501, "name": "Lab 1", "assignment_group_id": 401, "submission_types": ["online_text_entry"], "published": true,
       "points_possible": 20, "due_at": "2026-02-07T05:59:59Z", "omit_from_final_grade": true,
       "submissions": [{"user_id": 11, "attempts": [
         {"submitted_at": "2026-02-08T01:10:00Z", "submission_type": "online_text_entry", "body": "<p>Results</p>",
          "grade": {"score": 17, "graded_at": "2026-02-10T15:00:00Z", "grader_id": 10}}]}]},
      {"id": 502, "name": "Midterm", "assignment_group_id": 402, "submission_types": ["on_paper"], "published": true,
       "points_possible": 100, "omit_from_final_grade": true,
       "submissions": [{"user_id": 11, "grade": {"score": 88.5, "graded_at": "2026-03-10T15:00:00Z", "grader_id": 10}}]}
    ],
    "discussions": [{"id": 801, "title": "Office hours moved", "message": "<p>Now Tuesdays.</p>", "is_announcement": true,
                     "published": true, "user_id": 10, "created_at": "2026-02-01T15:00:00Z", "entries": []}]
  }]
}
```

## 5. Not documented, and the choice made

- "Now" is the start of the run's date in the account's time zone.
- A date without an offset is in the course's time zone; a day alone is its last second for a due or lock date.
- What is not simulated is refused by name, and so is an argument the tool does not have (the real connector drops it).
- An unreadable grade is refused. Canvas's source would store an empty grade.
- A course is over when it is completed, or its own or its term's end is past. Then only an admin can change it.
- A message with one bad recipient is not sent to the others either.
- A submission's id is made from its assignment's and its student's.
- Equal drop choices are settled as Canvas's own search settles them, not by id [SRC grade_calculator.rb]. One difference: when all the work left is worth 0 points, Canvas counts a `never_drop` assignment twice; here it counts once.
- New work clears `late_policy_status`. The score so far, with its deduction, stays until regraded; so does the score the missing policy gave, a `grade` with no `grader_id` [SRC abstract_assignment.rb, submission.rb].
- A personal override's date comes before a section's, even when it is earlier [SRC assignment_override_applicator.rb].
- The data may have an attempt from before unlock or after lock, since dates may change later, and a score on unpublished work that took no attempts, since Canvas lets that be unpublished.
- Refused as not simulated: changing `submission_types` to kinds that do not take the work or grades there are, and changing the points of graded pass or fail work.
- Error texts are in our own words wherever the connector has none of its own.
- A teacher sees an assignment's own dates, with overrides on request.
