"""Use case 005 of triage-similar-incidents: the checkout team's history; one past incident repeats the new one."""

from similar import check as check_answer
from similar import closest

NOTES = "Checkout error rate jumped to 18 percent at 10:32, right after cart-service 3.14.0 went out. Errors are 500s from POST /cart/checkout with 'promo code lookup failed: context deadline exceeded'. The promotions service looks healthy on its own dashboard."  # the new incident's notes, as the prompt quotes them
EXPECTED = closest("005", NOTES)


def check(run):
    return check_answer(run, EXPECTED)
