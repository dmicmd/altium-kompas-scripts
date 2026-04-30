# -*- coding: utf-8 -*-

import LDefin2D


class _EnumValue(int):
    pass


class DocumentType(object):
    DRAWING = _EnumValue(1)
    FRAGMENT = _EnumValue(2)
    SPECIFICATION = _EnumValue(3)
    PART = _EnumValue(4)
    ASSEMBLY = _EnumValue(5)
    TEXT = _EnumValue(6)


class SpecificationSection(object):
    DOCUMENTATION = _EnumValue(5)
    DETAILS = _EnumValue(20)
    STANDARD_PRODUCTS = _EnumValue(25)
    OTHER_PRODUCTS = _EnumValue(30)
    MATERIALS = _EnumValue(35)


class SpecificationColumn(object):
    FORMAT = _EnumValue(LDefin2D.SPC_CLM_FORMAT)
    ZONE = _EnumValue(LDefin2D.SPC_CLM_ZONE)
    POSITION = _EnumValue(LDefin2D.SPC_CLM_POS)
    MARK = _EnumValue(LDefin2D.SPC_CLM_MARK)
    NAME = _EnumValue(LDefin2D.SPC_CLM_NAME)
    COUNT = _EnumValue(LDefin2D.SPC_CLM_COUNT)
    NOTE = _EnumValue(LDefin2D.SPC_CLM_NOTE)


class SpecificationStyle(object):
    SIMPLE = _EnumValue(1)
    GROUPED_SMALL = _EnumValue(4)
    GROUPED_VARIANT_B = _EnumValue(18)


STAMP_FIELDS = {
    "prj_title": 1,
    "prj_documentnumber": 2,
    "prj_companyname": 9,
    "prj_letter1column": 40,
    "prj_author": 110,
    "prj_checkedby": 111,
    "prj_processinspection": 112,
    "prj_norminspection": 114,
    "prj_approvedby": 115,
}

TEXT_ITEM_FONT_GOST_A = "GOST type A"
TEXT_ITEM_DEFAULT_HEIGHT = 5.0
TEXT_ITEM_PLAIN = 0
TEXT_LINE_STYLE_PLAIN = 0
TEXT_FONT_REGULAR_BITVECTOR = 4096
DEFAULT_TEXT_COLOR_BLACK = 0
