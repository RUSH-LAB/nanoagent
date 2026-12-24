# [ ] survivor-alliance

**Decision: Drop. Not a real need: the cases are fan hypotheticals (group-chat games, fan fiction, a watch-party thought experiment) while the show itself decides real councils; once the rules are written out it is counting votes any model can do, and the rules are the skill's own summary of a TV show's twists, which change from season to season**

Author: JC Cheng (chengostalgic)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, reality tv

Skill summary: It resolves a hypothetical Survivor tribal council from a fan's description, including votes, idols, extra votes, blocks, revotes, rocks and fire, and says what the outcome means for the fan's alliance

Background (non-technical general description): Survivor is a long-running reality TV competition in which contestants are voted out at a ceremony called tribal council, and strategic tools such as hidden immunity idols, extra votes and tie-break rules change the outcome. Fans and players work out how a vote will play out and what it means for their alliance. The rules are summarized in the skill.

## [ ] Task prompt

- Example: Our group chat runs a fantasy tribal every week and this one got messy. Six left: Megan (that's me), Josh, Tasha, Rob, Lindsay and Carlos. I'm with Tasha and Lindsay. Nobody won immunity. I wrote Josh, Josh wrote Tasha, Tasha wrote Rob, Rob wrote Tasha, and Lindsay and Carlos both wrote Josh. Then the chaos: Lindsay played her idol on Josh, long story, I used my extra vote on Rob, and Rob blocked Lindsay's vote. We'd agreed that if it came to a revote, Josh, Lindsay and I would go Tasha and Carlos would go Rob. So who's gone?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows this game's own rules for idols, extra votes, blocks, revotes, rocks and fire, which are summarized in the skill
    - Why bundle: Any fan group that plays out tribal councils can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any hypothetical tribal council, not just these contestants
- Reasonable: No
  - Reason: Fan hypotheticals about a TV show, not a real need
- Why this specific skill: The rules for blocks, idols and what a council is waiting on are stated only in the skill
- Could other common skills do it: No
  - Reason: The rules are summarized in the skill, and the prompts do not say them, so another skill could not know them

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks who goes home, how it was decided and the alliance and personal outcome. The expected lines come from a replay solver (council.py resolve) fed with the facts of each prompt, which are typed into each verifier by hand. All four line formats are in the skill
- Too vague, what it would miss: Not too vague; all four lines are compared exactly, so a wrong name, method or waiting-on list is rejected
- Corner cases: The facts of each case are copied from the prompt by hand, so a mistake there would not show. The solver does not check that the tied contestants did not revote

Feedback from human on verifiers:

TBA
