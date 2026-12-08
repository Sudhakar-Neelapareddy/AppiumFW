from pathlib import Path
from uuid import uuid4

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from config.config_reader import config
from utils.exceptions import TestDataError
from utils.logger import get_logger

logger = get_logger("ExcelWriter")

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class ExcelWriter:
    def __init__(self, file_name, sheet_name=None):

        report_directory = config.get("excel", "report_directory")

        self.file_path = PROJECT_ROOT / report_directory / file_name

        self.sheet_name = sheet_name or config.get("excel", "default_sheet")

        if self.file_path.suffix.lower() != ".xlsx":
            raise ValueError("Excel file must have .xlsx extension")

    def _save_workbook(self, workbook):

        temporary_path = self.file_path.with_name(f".{self.file_path.stem}_{uuid4().hex}.xlsx")

        try:
            self.file_path.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            workbook.save(temporary_path)

            temporary_path.replace(self.file_path)

            logger.info(
                "Excel workbook saved: %s",
                self.file_path,
            )

        finally:
            temporary_path.unlink(missing_ok=True)

    def _write_sheet(self, operation):

        workbook = None

        try:
            if self.file_path.exists():
                workbook = load_workbook(self.file_path)

                if self.sheet_name not in workbook.sheetnames:
                    workbook.create_sheet(self.sheet_name)

            else:
                workbook = Workbook()

                workbook.active.title = self.sheet_name

            sheet = workbook[self.sheet_name]

            result = operation(sheet)

            self._save_workbook(workbook)

            return result

        except TestDataError:
            raise

        except Exception as error:
            logger.exception("Excel writing operation failed")

            raise TestDataError(
                message=f"Unable to write Excel file: {self.file_path}",
                operation="write_sheet",
            ) from error

        finally:
            if workbook is not None:
                workbook.close()

    def create_workbook(self, headers=None):

        def operation(sheet):

            if headers:
                self._initialize_headers(
                    sheet,
                    headers,
                )

            return self.file_path

        return self._write_sheet(operation)

    def create_sheet(self):

        return self._write_sheet(lambda sheet: sheet.title)

    @staticmethod
    def _initialize_headers(sheet, headers):

        headers = [str(header).strip() for header in headers]

        if not headers or any(not header for header in headers):
            raise TestDataError(
                message="Excel headers cannot be empty",
                operation="initialize_headers",
            )

        if len(headers) != len(set(headers)):
            raise TestDataError(
                message="Duplicate Excel headers found",
                operation="initialize_headers",
            )

        existing_headers = [cell.value for cell in sheet[1]]

        if all(value is None for value in existing_headers):
            for column, header in enumerate(
                headers,
                start=1,
            ):
                sheet.cell(
                    row=1,
                    column=column,
                    value=header,
                )

        elif existing_headers != headers:
            raise TestDataError(
                message="Existing Excel headers do not match",
                operation="initialize_headers",
            )

    def write_cell(self, row, column, value):

        if row < 1 or column < 1:
            raise ValueError("Row and column numbers must start from 1")

        def operation(sheet):

            sheet.cell(
                row=row,
                column=column,
            ).value = value

            return True

        return self._write_sheet(operation)

    def write_row(self, row_number, values):

        if row_number < 1:
            raise ValueError("Row number must start from 1")

        def operation(sheet):

            for column, value in enumerate(
                values,
                start=1,
            ):
                sheet.cell(
                    row=row_number,
                    column=column,
                ).value = value

            return True

        return self._write_sheet(operation)

    def append_row(self, values):

        def operation(sheet):

            sheet.append(list(values))

            return sheet.max_row

        return self._write_sheet(operation)

    def append_rows(self, rows):

        def operation(sheet):

            count = 0

            for row in rows:
                sheet.append(list(row))

                count += 1

            logger.info(
                "Excel rows appended: %s",
                count,
            )

            return count

        return self._write_sheet(operation)

    def append_dictionary(self, data):

        def operation(sheet):

            headers = [cell.value for cell in sheet[1]]

            if not headers or any(header is None for header in headers):
                raise TestDataError(
                    message="Excel headers are missing",
                    operation="append_dictionary",
                )

            unknown_columns = set(data) - set(headers)

            if unknown_columns:
                raise TestDataError(
                    message=(f"Unknown Excel columns: {unknown_columns}"),
                    operation="append_dictionary",
                )

            values = [data.get(header) for header in headers]

            sheet.append(values)

            return sheet.max_row

        return self._write_sheet(operation)

    def update_cell(self, row, column, value):

        return self.write_cell(
            row,
            column,
            value,
        )

    def format_sheet(self):

        def operation(sheet):

            header_fill = PatternFill(
                fill_type="solid",
                fgColor="1F4E78",
            )

            header_font = Font(
                bold=True,
                color="FFFFFF",
            )

            thin_border = Border(
                bottom=Side(
                    style="thin",
                    color="D9E2F3",
                )
            )

            for cell in sheet[1]:
                cell.fill = header_fill

                cell.font = header_font

                cell.alignment = Alignment(
                    horizontal="center",
                    vertical="center",
                )

            sheet.row_dimensions[1].height = 25

            for row in sheet.iter_rows(min_row=2):
                for cell in row:
                    cell.border = thin_border

                    cell.alignment = Alignment(
                        vertical="center",
                        wrap_text=True,
                    )

            for column in sheet.columns:
                column_number = column[0].column

                max_length = max(
                    (len(str(cell.value)) for cell in column if cell.value is not None),
                    default=0,
                )

                sheet.column_dimensions[get_column_letter(column_number)].width = min(
                    max(max_length + 4, 12),
                    60,
                )

            sheet.freeze_panes = "A2"

            sheet.auto_filter.ref = sheet.dimensions

            return True

        return self._write_sheet(operation)
