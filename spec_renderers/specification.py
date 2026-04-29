from __future__ import annotations

import os
from dataclasses import dataclass

from kompas_api import CellValue, KompasClient, SpecificationColumn, SpecificationEditor, SpecificationSection


@dataclass
class ComponentRow:
    part_number: str
    component_type: str
    designator: str
    quantity_by_variant: dict[str, int | str]


@dataclass
class RenderRow:
    section: SpecificationSection
    columns: dict[SpecificationColumn, str | int | float | list[CellValue]]
    auxiliary: bool = False


@dataclass
class SpecificationData:
    parameters: dict[str, str]
    bom_files: list[tuple[str, str]]
    rows: list[RenderRow]


class SpecificationRenderer:
    def render(self, project_path: str, data: SpecificationData) -> str:  # pragma: no cover
        raise NotImplementedError


class KompasSpecificationRenderer(SpecificationRenderer):
    def __init__(self, choose_style) -> None:
        self.choose_style = choose_style

    def render(self, project_path: str, data: SpecificationData) -> str:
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

            self._render_documentation(editor, parameters, bom_count)
            self._render_details(editor, parameters)
            self._render_rows(editor, data.rows)

            base_mark = parameters.get("prj_documentnumber", "АБВГ.000000.000")
            doc_name = parameters.get("prj_title", "") or f"{parameters.get('prj_title1str', 'no_doc_name')} {parameters.get('prj_title2str', '')}".strip()
            out_name = f"{base_mark} СП - {doc_name}.spw"
            kd_directory = os.path.join(project_path, "КД")
            os.makedirs(kd_directory, exist_ok=True)
            out_path = os.path.abspath(os.path.join(kd_directory, out_name))
            editor.save_as(out_path)
            return out_path

    def _render_rows(self, editor: SpecificationEditor, rows: list[RenderRow]) -> None:
        base_obj = 0
        for row in rows:
            base_obj = self._render_row(editor, row, base_obj)

    def _render_row(self, editor: SpecificationEditor, row: RenderRow, base_obj: int) -> int:
        if row.auxiliary:
            return editor.add_auxiliary_object(int(row.section), base_obj, row.columns)

        is_multi = any(isinstance(value, list) for value in row.columns.values())
        if is_multi:
            return editor.add_object_multicolumn(int(row.section), row.columns)
        return editor.add_object(int(row.section), row.columns)

    def _render_documentation(self, editor: SpecificationEditor, parameters: dict[str, str], bom_count: int) -> None:
        base_mark = parameters.get("prj_documentnumber", "АБВГ.000000.000")
        editor.add_object(int(SpecificationSection.DOCUMENTATION), {
            SpecificationColumn.FORMAT: parameters.get("prj_assemblyformat", ""),
            SpecificationColumn.MARK: f"{base_mark} СБ",
            SpecificationColumn.NAME: "Сборочный чертеж",
            SpecificationColumn.NOTE: parameters.get("prj_assemblynote", ""),
        })
        editor.add_object(int(SpecificationSection.DOCUMENTATION), {
            SpecificationColumn.FORMAT: parameters.get("prj_schemeformat", ""),
            SpecificationColumn.MARK: f"{base_mark} Э3",
            SpecificationColumn.NAME: "Схема электрическая\nпринципиальная",
            SpecificationColumn.NOTE: parameters.get("prj_schemenote", ""),
        })
        for i in range(bom_count):
            suffix = "" if i == 0 else f"-{i:02d}"
            editor.add_object(int(SpecificationSection.DOCUMENTATION), {
                SpecificationColumn.FORMAT: "А4",
                SpecificationColumn.MARK: f"{base_mark}{suffix} ПЭ3",
                SpecificationColumn.NAME: "Перечень элементов",
                SpecificationColumn.NOTE: "",
            })

    def _render_details(self, editor: SpecificationEditor, parameters: dict[str, str]) -> None:
        editor.add_object(int(SpecificationSection.DETAILS), {
            SpecificationColumn.FORMAT: parameters.get("prj_pcbformat", ""),
            SpecificationColumn.MARK: f"{parameters.get('prj_pcbnumber', 'АБВГ.000000.000')} {parameters.get('prj_pcbversion', 'v.0.0')}",
            SpecificationColumn.NAME: "Плата печатная",
            SpecificationColumn.COUNT: 1,
        })
