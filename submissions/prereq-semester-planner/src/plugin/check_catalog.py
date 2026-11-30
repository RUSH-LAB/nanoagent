from __future__ import annotations

from pathlib import Path

from contract import Blocker, CatalogInput, CatalogOutput
from plugin.catalog import check_cap, check_catalog_shape, never_ready


def check_catalog(request: CatalogInput, workspace: Path) -> CatalogOutput:
    check_catalog_shape(request.courses)
    check_cap(request.max_credits)
    codes = {course.code for course in request.courses}
    unknown = [course.code for course in request.courses if not set(course.prereqs) <= codes]
    if unknown:
        return CatalogOutput(blocker=Blocker.UNKNOWN_PREREQUISITE, courses=unknown)
    over = [course.code for course in request.courses if course.credits > request.max_credits]
    if over:
        return CatalogOutput(blocker=Blocker.COURSE_OVER_CAP, courses=over)
    stuck = never_ready(request.courses)
    if stuck:
        return CatalogOutput(blocker=Blocker.CYCLE, courses=[c.code for c in request.courses if c.code in stuck])
    return CatalogOutput(blocker=None, courses=[])
