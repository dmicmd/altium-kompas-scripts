from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum
from typing import Final

import LDefin2D


class DocumentType(IntEnum):
    """KOMPAS document types (DocumentTypeEnum)."""

    DRAWING = 1
    FRAGMENT = 2
    SPECIFICATION = 3
    PART = 4
    ASSEMBLY = 5
    TEXT = 6


class SpecificationSection(IntEnum):
    """Common section ids in specification documents."""

    DOCUMENTATION = 5
    DETAILS = 20
    STANDARD_PRODUCTS = 25
    OTHER_PRODUCTS = 30
    MATERIALS = 35




class SpecificationColumn(IntEnum):
    """Specification table columns mapped from LDefin2D constants."""

    FORMAT = LDefin2D.SPC_CLM_FORMAT
    ZONE = LDefin2D.SPC_CLM_ZONE
    POSITION = LDefin2D.SPC_CLM_POS
    MARK = LDefin2D.SPC_CLM_MARK
    NAME = LDefin2D.SPC_CLM_NAME
    COUNT = LDefin2D.SPC_CLM_COUNT
    NOTE = LDefin2D.SPC_CLM_NOTE

class SpecificationStyle(IntEnum):
    """Style IDs used by the existing workflow.

    These IDs are values from a selected style library and are project-specific.
    Keep them centralized and named to avoid magic numbers in business logic.
    """

    SIMPLE = 1
    GROUPED_SMALL = 4
    GROUPED_VARIANT_B = 18


@dataclass(frozen=True)
class StampField:
    key: str
    text_id: int


STAMP_FIELDS: Final[dict[str, StampField]] = {
    "prj_title": StampField("prj_title", 1),
    "prj_documentnumber": StampField("prj_documentnumber", 2),
    "prj_companyname": StampField("prj_companyname", 9),
    "prj_letter1column": StampField("prj_letter1column", 40),
    "prj_author": StampField("prj_author", 110),
    "prj_checkedby": StampField("prj_checkedby", 111),
    "prj_processinspection": StampField("prj_processinspection", 112),
    "prj_norminspection": StampField("prj_norminspection", 114),
    "prj_approvedby": StampField("prj_approvedby", 115),
}


TEXT_ITEM_FONT_GOST_A: Final[str] = "GOST type A"
TEXT_ITEM_DEFAULT_HEIGHT: Final[float] = 5.0
TEXT_ITEM_PLAIN: Final[int] = 0
TEXT_LINE_STYLE_PLAIN: Final[int] = 0
TEXT_FONT_REGULAR_BITVECTOR: Final[int] = 4096
DEFAULT_TEXT_COLOR_BLACK: Final[int] = 0
