# -*- coding: utf-8 -*-

import os

from kompas_api import CellValue, KompasClient, SpecificationColumn, SpecificationEditor, SpecificationSection


class ComponentRow(object):
    def __init__(self, part_number, component_type, designator, quantity_by_variant):
        self.part_number = part_number
        self.component_type = component_type
        self.designator = designator
        self.quantity_by_variant = quantity_by_variant


class RenderRow(object):
    def __init__(self, section, columns, auxiliary=False):
        self.section = section
        self.columns = columns
        self.auxiliary = auxiliary


class SpecificationData(object):
    def __init__(self, parameters, bom_files, rows):
        self.parameters = parameters
        self.bom_files = bom_files
        self.rows = rows


class SpecificationRenderer(object):
    def render(self, project_path, data):
        raise NotImplementedError


class KompasSpecificationRenderer(SpecificationRenderer):
    def __init__(self, choose_style):
        self.choose_style = choose_style

    def render(self, project_path, data):
        parameters = data.parameters
        bom_count = len(data.bom_files)

        with KompasClient(visible=True) as client:
            doc = client.create_specification_document()
            doc_spc = client.get_active_specification_api5()
            editor = SpecificationEditor(
                kompas_object=client.kompas_object,
                api5_module=client.modules.api5,
                constants=client.modules.constants,
                document=doc,
                document_spc=doc_spc,
            )

            editor.fill_stamp(parameters)
            editor.set_style(self.choose_style(bom_count))
            editor.set_performance_count(bom_count)
            editor.disable_sorting_all_sections()

            base_rows = self._build_static_rows(parameters, bom_count)
            self._render_rows(editor, base_rows + data.rows)

            base_mark = parameters.get("prj_documentnumber", "АБВГ.000000.000")
            doc_name = parameters.get("prj_title", "") or ("%s %s" % (parameters.get('prj_title1str', 'no_doc_name'), parameters.get('prj_title2str', '')).strip())
            out_name = u"%s СП - %s.spw" % (base_mark, doc_name)
            kd_directory = os.path.join(project_path, u"КД")
            if not os.path.exists(kd_directory):
                os.makedirs(kd_directory)
            out_path = os.path.abspath(os.path.join(kd_directory, out_name))
            editor.save_as(out_path)
            return out_path

    def _render_rows(self, editor, rows):
        base_obj = 0
        for row in rows:
            base_obj = self._render_row(editor, row, base_obj)

    def _render_row(self, editor, row, base_obj):
        if row.auxiliary:
            return editor.add_auxiliary_object(int(row.section), base_obj, row.columns)

        is_multi = False
        for value in row.columns.values():
            if isinstance(value, list):
                is_multi = True
                break
        if is_multi:
            return editor.add_object_multicolumn(int(row.section), row.columns)
        return editor.add_object(int(row.section), row.columns)

    def _build_static_rows(self, parameters, bom_count):
        base_mark = parameters.get("prj_documentnumber", "АБВГ.000000.000")
        rows = [
            RenderRow(SpecificationSection.DOCUMENTATION, {
                SpecificationColumn.FORMAT: parameters.get("prj_assemblyformat", ""),
                SpecificationColumn.MARK: u"%s СБ" % base_mark,
                SpecificationColumn.NAME: u"Сборочный чертеж",
                SpecificationColumn.NOTE: parameters.get("prj_assemblynote", ""),
            }),
            RenderRow(SpecificationSection.DOCUMENTATION, {
                SpecificationColumn.FORMAT: parameters.get("prj_schemeformat", ""),
                SpecificationColumn.MARK: u"%s Э3" % base_mark,
                SpecificationColumn.NAME: u"Схема электрическая\nпринципиальная",
                SpecificationColumn.NOTE: parameters.get("prj_schemenote", ""),
            }),
            RenderRow(SpecificationSection.DETAILS, {
                SpecificationColumn.FORMAT: parameters.get("prj_pcbformat", ""),
                SpecificationColumn.MARK: u"%s %s" % (parameters.get('prj_pcbnumber', 'АБВГ.000000.000'), parameters.get('prj_pcbversion', 'v.0.0')),
                SpecificationColumn.NAME: u"Плата печатная",
                SpecificationColumn.COUNT: 1,
            }),
        ]
        for i in range(bom_count):
            suffix = "" if i == 0 else "-%02d" % i
            rows.append(RenderRow(SpecificationSection.DOCUMENTATION, {
                SpecificationColumn.FORMAT: u"А4",
                SpecificationColumn.MARK: u"%s%s ПЭ3" % (base_mark, suffix),
                SpecificationColumn.NAME: u"Перечень элементов",
                SpecificationColumn.NOTE: "",
            }))
        return rows
