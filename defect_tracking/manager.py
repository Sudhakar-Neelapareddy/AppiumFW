"""Configured dispatch to the existing approval-gated submission engine."""

from uuid import uuid4

from openpyxl import Workbook
from openpyxl.styles import Font

from ai.advanced import read_json
from ai.enterprise import submit
from ai.provider import AIError
from defect_tracking.duplicate_guard import check_candidates


def export_excel(source, output):
    draft = read_json(source)
    if draft.get("kind") != "defects" or not isinstance(draft.get("items"), list):
        raise AIError("Expected defect draft")
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Defect Drafts"
    fields = ("test_case_id", "title", "status", "steps", "priority", "flaky", "diagnostic")
    sheet.append(fields)
    for cell in sheet[1]:
        cell.font = Font(bold=True)
    for item in draft["items"]:
        sheet.append([str(item.get(field, ""))[:32767] for field in fields])
        for cell in sheet[sheet.max_row]:
            cell.data_type = "s"
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    for column, width in zip("ABCDEFG", (22, 45, 20, 65, 28, 14, 14)):
        sheet.column_dimensions[column].width = width
    output.mkdir(parents=True, exist_ok=True)
    path = output / f"defects_{uuid4().hex}.xlsx"
    workbook.save(path)
    return path


def dispatch(config, source, output, index=0, approval=None, execute=False):
    if not config.enabled or config.provider == "none":
        raise AIError("Configured defect tracking is disabled")
    if config.provider == "excel":
        if execute:
            raise AIError("Excel export does not submit tickets")
        return export_excel(source, output)
    if execute and config.remote_duplicate_check:
        if not approval:
            raise AIError("Approved preview required")
        draft = read_json(source)
        items = draft.get("items", [])
        if draft.get("kind") != "defects" or not 0 <= index < len(items):
            raise AIError("Select an existing defect draft")
        check_candidates(config, str(items[index].get("title", "Investigate failure"))[:180])
    return submit(
        config.provider,
        source,
        index,
        config.project,
        config.site,
        config.assignee or None,
        output,
        approval,
        execute,
    )
