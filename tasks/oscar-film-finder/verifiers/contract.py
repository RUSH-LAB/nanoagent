"""The types of the student's contract.py that the solver uses, copied unchanged but for slimconfig's Output base."""

from enum import Enum


class Award(Enum):
    BEST_PICTURE = "best_picture"
    DIRECTING = "directing"
    ACTOR = "actor"
    ACTRESS = "actress"
    SUPPORTING_ACTOR = "supporting_actor"
    SUPPORTING_ACTRESS = "supporting_actress"
    ORIGINAL_SCREENPLAY = "original_screenplay"
    ADAPTED_SCREENPLAY = "adapted_screenplay"
    INTERNATIONAL_FEATURE = "international_feature"
    ANIMATED_FEATURE = "animated_feature"
    DOCUMENTARY_FEATURE = "documentary_feature"
    CINEMATOGRAPHY = "cinematography"
    FILM_EDITING = "film_editing"
    PRODUCTION_DESIGN = "production_design"
    COSTUME_DESIGN = "costume_design"
    MAKEUP_AND_HAIRSTYLING = "makeup_and_hairstyling"
    ORIGINAL_SCORE = "original_score"
    ORIGINAL_SONG = "original_song"
    SOUND = "sound"
    SOUND_EDITING = "sound_editing"
    VISUAL_EFFECTS = "visual_effects"
    CASTING = "casting"
    ANIMATED_SHORT = "animated_short"
    LIVE_ACTION_SHORT = "live_action_short"
    DOCUMENTARY_SHORT = "documentary_short"


class Status(Enum):
    FOUND = "found"
    NO_MATCHES = "no_matches"
    INVALID_YEARS = "invalid_years"
    OUT_OF_RANGE = "out_of_range"
