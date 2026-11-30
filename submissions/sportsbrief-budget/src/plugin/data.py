"""The bundled briefings: candidate snippets for a fan's update on the Gulf Coast Basketball League, an
invented league whose teams, players and results are made up. Each snippet carries an editor's
importance (1 to 10); its size is its word count. The sets are built so that the greedy choices
(most important first, or most importance per token first) are not always the best within a
budget: a brief has to be packed."""

BRIEFINGS = {
    "morning-brief": [
        {"id": "s01", "importance": 10, "text": "The Harbor Lynx beat the Bayou Herons 104-97 on opening night behind 31 points from Mara Okafor, who also grabbed 9 rebounds and hit the go-ahead jumper with 48 seconds left."},
        {"id": "s02", "importance": 7, "text": "Summit Foxes beat the Prairie Bison 88-80 as Teo Lindqvist scored 24 points and hit four three-pointers after halftime."},
        {"id": "s03", "importance": 7, "text": "Delta Otters guard Rosa Quintero is questionable for Friday with a sore left ankle, the team said on Wednesday."},
        {"id": "s04", "importance": 4, "text": "The Ridge Wolves signed center Dmitri Achebe to a two-year contract."},
        {"id": "s05", "importance": 6, "text": "Lakeside Cranes forward Noor Halvorsen was named player of the week after averaging 24 points and 13 rebounds over three wins."},
        {"id": "s06", "importance": 3, "text": "Ticket sales for the Canyon Hawks home opener passed 9,000 on Tuesday, the club said."},
        {"id": "s07", "importance": 5, "text": "Prairie Bison coach Ines Varga said rookie guard Luca Marsh will start on Friday after a 0-3 start."},
        {"id": "s08", "importance": 2, "text": "The league will test a 14-second shot clock reset in preseason games next year."},
        {"id": "s09", "importance": 8, "text": "Canyon Hawks traded forward Kofi Brennan to the Lakeside Cranes for two future second-round picks, both clubs confirmed on Tuesday afternoon."},
    ],
    "late-night": [
        {"id": "s01", "importance": 9, "text": "The Bayou Herons beat the Prairie Bison 110-106 in overtime on Tuesday; Jalen Petrov missed a jumper at the buzzer that would have won it for the Bison in regulation."},
        {"id": "s02", "importance": 6, "text": "Harbor Lynx forward Mara Okafor left Monday's loss in the third quarter with a bruised right knee and is day-to-day."},
        {"id": "s03", "importance": 6, "text": "Summit Foxes clinched the top seed with a 96-90 win over the Harbor Lynx, closing the game on a 12-2 run."},
        {"id": "s04", "importance": 5, "text": "Delta Otters beat the Ridge Wolves 101-95 as Rosa Quintero returned from her ankle injury to score 22 points."},
        {"id": "s05", "importance": 3, "text": "The Canyon Hawks and Ridge Wolves game on Saturday was postponed."},
        {"id": "s06", "importance": 4, "text": "Lakeside Cranes center Noor Halvorsen will miss two weeks with a sprained wrist, the team said."},
        {"id": "s07", "importance": 2, "text": "Playoffs begin on November 14, with the top four teams hosting the first round."},
        {"id": "s08", "importance": 8, "text": "League officials upheld the Herons' overtime win after reviewing the final possession, denying the Bison's protest over the clock."},
    ],
    "weekend": [
        {"id": "s01", "importance": 8, "text": "Harbor Lynx 103, Lakeside Cranes 97: Okafor 28 points."},
        {"id": "s02", "importance": 8, "text": "Bayou Herons 95, Delta Otters 90: Herons move into a tie for first place with the Lynx."},
        {"id": "s03", "importance": 7, "text": "Summit Foxes 91, Prairie Bison 88: Lindqvist 26 points, the Foxes' fourth straight win."},
        {"id": "s04", "importance": 5, "text": "Ridge Wolves 99, Canyon Hawks 96: the Wolves' second win of the season."},
        {"id": "s05", "importance": 9, "text": "Bayou Herons at Harbor Lynx on Saturday was postponed by the storm; the league will announce a new date on Monday, and the teams' head-to-head record stays 1-1 until then."},
        {"id": "s06", "importance": 6, "text": "Rosa Quintero is listed as available for Sunday after missing two games with a sore ankle."},
        {"id": "s07", "importance": 4, "text": "Delta Otters 100, Lakeside Cranes 94 in the rescheduled game."},
        {"id": "s08", "importance": 3, "text": "Teo Lindqvist was fined for a late technical foul on Friday."},
        {"id": "s09", "importance": 1, "text": "The league's annual fan vote opens Monday."},
        {"id": "s10", "importance": 6, "text": "Mara Okafor is listed as available for Saturday's game after a week with a bruised knee that kept her out of two games and limited her to 22 minutes on Wednesday."},
    ],
}
