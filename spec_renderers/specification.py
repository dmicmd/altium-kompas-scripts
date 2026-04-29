from __future__ import annotations

import os
from collections import Counter
from dataclasses import dataclass

from kompas_api import CellValue, KompasClient, SpecificationColumn, SpecificationEditor, SpecificationSection, SpecificationStyle


@dataclass
class ComponentRow:
    part_number: str
    component_type: str
    designator: str
    quantity_by_variant: dict[str, int | str]


@dataclass
class SpecificationData:
    parameters: dict[str, str]
    bom_files: list[tuple[str, str]]
    rows: list[ComponentRow]


class SpecificationRenderer:
    def render(self, project_path: str, data: SpecificationData) -> str:  # pragma: no cover
        raise NotImplementedError


class KompasSpecificationRenderer(SpecificationRenderer):
    def __init__(self, choose_style, parse_wires_part_number, add_line_breaks) -> None:
        self.choose_style = choose_style
        self.parse_wires_part_number = parse_wires_part_number
        self.add_line_breaks = add_line_breaks

    def render(self, project_path: str, data: SpecificationData) -> str:
        parameters = data.parameters
        rows = data.rows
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
            self._render_components(editor, rows)

            base_mark = parameters.get("prj_documentnumber", "АБВГ.000000.000")
            doc_name = parameters.get("prj_title", "") or f"{parameters.get('prj_title1str', 'no_doc_name')} {parameters.get('prj_title2str', '')}".strip()
            out_name = f"{base_mark} СП - {doc_name}.spw"
            kd_directory = os.path.join(project_path, "КД")
            os.makedirs(kd_directory, exist_ok=True)
            out_path = os.path.abspath(os.path.join(kd_directory, out_name))
            editor.save_as(out_path)
            return out_path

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

    def _render_components(self, editor: SpecificationEditor, rows: list[ComponentRow]) -> None:
        type_counts = Counter(row.component_type for row in rows)
        plural_map = {
            "Конденсатор": "Конденсаторы", "Микросхема": "Микросхемы", "Диод": "Диоды",
            "Диодная сборка": "Диодные сборки", "Светодиод": "Светодиоды", "Резистор": "Резисторы",
            "Транзистор": "Транзисторы", "Соединитель": "Соединители", "Кварцевый резонатор": "Кварцевые резонаторы",
        }
        previous_type = None
        base_obj = 0
        for row in rows:
            if row.component_type == "WIRES":
                wires_count, wire_designator, tube_colors, _ = self.parse_wires_part_number(row.part_number)
                if not wires_count or not wire_designator:
                    continue
                qty_values = [CellValue(int(qty) * wires_count, 1 + int(variant)) for variant, qty in row.quantity_by_variant.items() if qty != "-"]
                editor.add_object_multicolumn(int(SpecificationSection.OTHER_PRODUCTS), {
                    SpecificationColumn.MARK: [CellValue(wire_designator, 1)],
                    SpecificationColumn.NAME: [CellValue("Провод монтажный", 1)],
                    SpecificationColumn.COUNT: qty_values,
                })
                for color in tube_colors:
                    tube_qty = [CellValue(int(qty) * 0.01, 1 + int(variant)) for variant, qty in row.quantity_by_variant.items() if qty != "-"]
                    editor.add_object_multicolumn(int(SpecificationSection.MATERIALS), {
                        SpecificationColumn.NAME: [CellValue(f"Трубка термоусадочная D=1мм, {color}", 1)],
                        SpecificationColumn.COUNT: tube_qty,
                        SpecificationColumn.NOTE: [CellValue("м", 1)],
                    })
                continue

            if row.component_type != previous_type:
                name = plural_map.get(row.component_type, row.component_type) if type_counts[row.component_type] > 1 else row.component_type
                editor.add_auxiliary_object(int(SpecificationSection.OTHER_PRODUCTS), base_obj, {
                    SpecificationColumn.NAME: f"\n{name.center(14)}\n",
                })
                previous_type = row.component_type

            qty_values = [CellValue(qty, 1 + int(variant)) for variant, qty in row.quantity_by_variant.items()]
            base_obj = editor.add_object_multicolumn(int(SpecificationSection.OTHER_PRODUCTS), {
                SpecificationColumn.NAME: [CellValue(row.part_number, 1)],
                SpecificationColumn.NOTE: [CellValue(self.add_line_breaks(row.designator, 12), 1)],
                SpecificationColumn.COUNT: qty_values,
            })
