"""The bundled event feeds of the Gulf Coast Basketball League, an invented eight-team league: every
team, player, date and score is made up. A feed is a log of what the league published, in order:
finals (sometimes corrected minutes later), postponements and reschedulings (sometimes followed
by the game's final), and players' availability (which changes back and forth). Events are in
feed order, which is also time order."""

HER, HAWK, OTT, LYNX, CRANE, BIS, WOLF, FOX = (
    "Bayou Herons",
    "Canyon Hawks",
    "Delta Otters",
    "Harbor Lynx",
    "Lakeside Cranes",
    "Prairie Bison",
    "Ridge Wolves",
    "Summit Foxes",
)


def event(seq, at, kind, **fields):
    return {
        "seq": seq,
        "at": at,
        "kind": kind,
        "game": fields.get("game"),
        "home": fields.get("home"),
        "away": fields.get("away"),
        "home_score": fields.get("home_score"),
        "away_score": fields.get("away_score"),
        "new_date": fields.get("new_date"),
        "player": fields.get("player"),
        "team": fields.get("team"),
        "status": fields.get("status"),
    }


def final(seq, at, game, home, home_score, away_score, away):
    return event(seq, at, "final", game=game, home=home, away=away, home_score=home_score, away_score=away_score)


def postponed(seq, at, game, home, away):
    return event(seq, at, "postponed", game=game, home=home, away=away)


def rescheduled(seq, at, game, home, away, new_date):
    return event(seq, at, "rescheduled", game=game, home=home, away=away, new_date=new_date)


def availability(seq, at, player, team, status):
    return event(seq, at, "availability", player=player, team=team, status=status)


FEEDS = {
    "feed-a": [
        final(1, "2026-11-01T02:05:00Z", "g21", LYNX, 99, 92, HAWK),
        final(2, "2026-11-01T02:40:00Z", "g22", HER, 108, 104, BIS),
        final(3, "2026-11-01T03:10:00Z", "g23", OTT, 96, 93, FOX),
        final(4, "2026-11-01T03:30:00Z", "g24", CRANE, 101, 95, WOLF),
        availability(5, "2026-11-01T15:00:00Z", "Rosa Quintero", OTT, "questionable"),
        postponed(6, "2026-11-02T14:00:00Z", "g27", OTT, CRANE),
        availability(7, "2026-11-02T16:30:00Z", "Mara Okafor", LYNX, "out"),
        availability(8, "2026-11-03T00:00:00Z", "Priya Castellanos", OTT, "questionable"),
        final(9, "2026-11-03T02:00:00Z", "g25", FOX, 87, 83, WOLF),
        final(10, "2026-11-03T02:20:00Z", "g26", HAWK, 92, 89, HER),
        final(11, "2026-11-03T02:45:00Z", "g28", BIS, 98, 96, LYNX),
        final(12, "2026-11-03T03:05:00Z", "g28", BIS, 98, 95, LYNX),
        rescheduled(13, "2026-11-03T18:00:00Z", "g27", OTT, CRANE, "2026-11-06"),
        availability(14, "2026-11-04T12:00:00Z", "Teo Lindqvist", FOX, "probable"),
        availability(15, "2026-11-04T20:00:00Z", "Mara Okafor", LYNX, "questionable"),
        final(16, "2026-11-05T02:10:00Z", "g29", LYNX, 103, 97, CRANE),
        final(17, "2026-11-05T02:30:00Z", "g30", HER, 95, 90, OTT),
        final(18, "2026-11-05T02:50:00Z", "g31", FOX, 91, 88, BIS),
        final(19, "2026-11-05T03:00:00Z", "g32", WOLF, 99, 96, HAWK),
        postponed(20, "2026-11-05T13:00:00Z", "g33", HER, LYNX),
        final(21, "2026-11-06T02:00:00Z", "g27", OTT, 100, 94, CRANE),
        availability(22, "2026-11-06T15:00:00Z", "Rosa Quintero", OTT, "available"),
        final(23, "2026-11-07T02:15:00Z", "g33", HER, 102, 98, LYNX),
        final(24, "2026-11-07T02:40:00Z", "g34", OTT, 94, 90, BIS),
        availability(25, "2026-11-07T14:00:00Z", "Mara Okafor", LYNX, "available"),
        postponed(26, "2026-11-07T20:00:00Z", "g35", FOX, OTT),
        postponed(27, "2026-11-08T12:00:00Z", "g36", HAWK, WOLF),
        availability(28, "2026-11-08T13:00:00Z", "Noor Halvorsen", CRANE, "out"),
    ],
    "feed-b": [
        final(1, "2026-11-10T02:00:00Z", "g41", WOLF, 90, 88, FOX),
        final(2, "2026-11-10T02:30:00Z", "g42", HAWK, 101, 99, CRANE),
        availability(3, "2026-11-10T13:00:00Z", "Teo Lindqvist", FOX, "out"),
        final(4, "2026-11-11T02:10:00Z", "g43", BIS, 97, 93, OTT),
        final(5, "2026-11-11T02:35:00Z", "g44", HER, 110, 100, WOLF),
        final(6, "2026-11-11T03:00:00Z", "g44", HER, 110, 102, WOLF),
        postponed(7, "2026-11-12T10:00:00Z", "g45", FOX, LYNX),
        availability(8, "2026-11-12T18:00:00Z", "Teo Lindqvist", FOX, "questionable"),
        final(9, "2026-11-13T02:00:00Z", "g46", CRANE, 95, 92, BIS),
        final(10, "2026-11-13T02:30:00Z", "g47", OTT, 104, 98, HAWK),
        rescheduled(11, "2026-11-13T15:00:00Z", "g45", FOX, LYNX, "2026-11-20"),
        final(12, "2026-11-14T02:00:00Z", "g48", LYNX, 99, 97, WOLF),
        availability(13, "2026-11-14T12:00:00Z", "Teo Lindqvist", FOX, "out"),
        availability(14, "2026-11-14T13:00:00Z", "Jalen Petrov", BIS, "probable"),
    ],
}
