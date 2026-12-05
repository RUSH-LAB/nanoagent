"""Use case 005 of mnist-math."""

from answer import check_answer, solve

# The digits each image was drawn from, cell by cell, in the order the prompt names the images.
DIGITS = [
    "0814", "0157", "0356", "0683", "0112", "0091", "0571", "0052", "0293", "0205",
    "0384", "0899", "0512", "0275", "0550", "0767", "0921", "0747", "0200", "0363",
    "0427", "0007", "0794", "0679", "0582", "0489", "0045", "0179", "0279", "0051",
    "0877", "0403", "0605", "0166", "0231", "0749", "0122", "0510", "0280", "0328",
]
EXPECTED = solve("add", DIGITS)


def check(run):
    return check_answer(run, EXPECTED)
