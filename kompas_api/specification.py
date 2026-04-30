# -*- coding: utf-8 -*-

import LDefin2D

from .constants import (
    DEFAULT_TEXT_COLOR_BLACK,
    STAMP_FIELDS,
    TEXT_FONT_REGULAR_BITVECTOR,
    TEXT_ITEM_DEFAULT_HEIGHT,
    TEXT_ITEM_FONT_GOST_A,
    TEXT_ITEM_PLAIN,
    TEXT_LINE_STYLE_PLAIN,
)


class CellValue(object):
    def __init__(self, text, execution=1):
        self.text = text
        self.execution = execution


class SpecificationEditor(object):
    def __init__(self, **kwargs):
        self.kompas_object = kwargs['kompas_object']
        self.api5 = kwargs['api5_module']
        self.constants = kwargs['constants']
        self.document = kwargs['document']
        self.document_spc = kwargs['document_spc']
        self.spc = self.document_spc.GetSpecification()

    def fill_stamp(self, values):
        layout_sheet = self.document.LayoutSheets.Item(0)
        stamp = layout_sheet.Stamp
        for key, value in values.items():
            text_id = STAMP_FIELDS.get(key)
            if text_id is None:
                continue
            stamp.Text(text_id).Str = value
        stamp.Update()

    def set_style(self, style):
        spec_desc = self.document.SpecificationDescriptions.Active
        spec_desc.StyleID = int(style)
        spec_desc.Update()

    def set_performance_count(self, count):
        tuning = self.document.SpecificationDescriptions.Active.SpecificationTuning
        tuning.PerformanceCount = count
        tuning.Update()

    def disable_sorting_all_sections(self):
        tuning = self.document.SpecificationDescriptions.Active.SpecificationTuning
        for section in tuning.Sections:
            section.SortObjects = False
        tuning.Update()

    def add_object(self, section, columns):
        self.spc.ksSpcObjectCreate("", 0, section, 0, 0, 0)
        obj = self.spc.ksSpcObjectEnd()
        self.spc.ksSpcObjectEdit(obj)
        self._configure_object(obj, 1, 1, 0)
        for column_id, value in columns.items():
            self._set_column_text(int(column_id), str(value), 1)
        end_obj = self.spc.ksSpcObjectEnd()
        return self.spc.ksGetSpcObjectNumber(end_obj)

    def add_object_multicolumn(self, section, columns):
        self.spc.ksSpcObjectCreate("", 0, section, 0, 0, 0)
        obj = self.spc.ksSpcObjectEnd()
        self.spc.ksSpcObjectEdit(obj)
        self._configure_object(obj, 1, 1, 0)
        for column_id, values in columns.items():
            for value in values:
                self._set_column_text(int(column_id), str(value.text), value.execution)
        end_obj = self.spc.ksSpcObjectEnd()
        return self.spc.ksGetSpcObjectNumber(end_obj)

    def add_auxiliary_object(self, section, base_obj_number, columns):
        self.spc.ksSpcObjectCreate("", 0, section, 0, base_obj_number, 1)
        obj = self.spc.ksSpcObjectEnd()
        self.spc.ksSpcObjectEdit(obj)
        self._configure_object(obj, 0, 0, 1)
        for column_id, value in columns.items():
            self._set_column_text(int(column_id), value, 1)
        end_obj = self.spc.ksSpcObjectEnd()
        return self.spc.ksGetSpcObjectNumber(end_obj)

    def save_as(self, absolute_path):
        self.document.SaveAs(absolute_path)

    def _configure_object(self, obj_ref, draw, pos_inc, auxiliary):
        obj_param = self.api5.ksSpcObjParam(self.kompas_object.GetParamStruct(self.constants.ko_SpcObjParam))
        self.document_spc.ksGetObjParam(obj_ref, obj_param, LDefin2D.ALLPARAM)
        obj_param.blockNumber = 0
        obj_param.draw = draw
        obj_param.firstOnSheet = 0
        obj_param.ispoln = 0
        obj_param.posInc = pos_inc
        obj_param.posNotDraw = auxiliary
        self.document_spc.ksSetObjParam(obj_ref, obj_param, LDefin2D.ALLPARAM)

    def _create_text_item(self, text):
        text_item = self.api5.ksTextItemParam(self.kompas_object.GetParamStruct(self.constants.ko_TextItemParam))
        text_item.Init()
        text_item.iSNumb = 0
        text_item.s = text
        text_item.type = TEXT_ITEM_PLAIN
        item_font = self.api5.ksTextItemFont(text_item.GetItemFont())
        item_font.Init()
        item_font.bitVector = TEXT_FONT_REGULAR_BITVECTOR
        item_font.color = DEFAULT_TEXT_COLOR_BLACK
        item_font.fontName = TEXT_ITEM_FONT_GOST_A
        item_font.height = TEXT_ITEM_DEFAULT_HEIGHT
        item_font.ksu = 1
        return text_item

    def _set_column_text(self, column_index, text, execution):
        line_array = self.kompas_object.GetDynamicArray(LDefin2D.TEXT_LINE_ARR)
        line_param = self.api5.ksTextLineParam(self.kompas_object.GetParamStruct(self.constants.ko_TextLineParam))
        line_param.Init()
        line_param.style = TEXT_LINE_STYLE_PLAIN
        item_array = self.kompas_object.GetDynamicArray(LDefin2D.TEXT_ITEM_ARR)
        text_item = self._create_text_item(text)
        item_array.ksAddArrayItem(-1, text_item)
        line_param.SetTextItemArr(item_array)
        line_array.ksAddArrayItem(-1, line_param)
        self.spc.ksSetSpcObjectColumnTextEx(column_index, execution, 0, line_array)
