"""Use case 005 of keyword-rubric: every answer's score under the rubric the prompt gives."""

from grades import check_answer, lines, rubric

# The answers, as the prompt gives them.
ANSWERS = [
    ('Jonas', 'Gehen Sie geradeaus bis zur Ampel, dann links abbiegen. Das Café ist in der Bahnhofstraße.'),
    ('Mia', 'Geradeaus, dann LINKS ABBIEGEN in die Strasse am Cafe.'),
    ('Ben', 'Biegen Sie links ab und gehen Sie die Straße entlang, das Café ist rechts.'),
    ('Lara', 'Gehen Sie\ngeradeaus, die Straße hoch. Links  abbiegen beim Café.'),
]
# The rubric, as the prompt gives it.
RUBRIC = rubric(["geradeaus"], ["links abbiegen", "biegen sie links ab"], ["straße"], ["café"])
EXPECTED = lines(ANSWERS, RUBRIC)


def check(run):
    return check_answer(run, EXPECTED)
