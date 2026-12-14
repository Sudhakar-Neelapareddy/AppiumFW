from pathlib import Path

from openpyxl import load_workbook

from config.config_reader import config
from utils.exceptions import TestDataError
from utils.logger import get_logger

logger = get_logger("ExcelReader")

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class ExcelReader:
    def __init__(self, file_name, sheet_name=None):

        data_directory = config.get("excel", "test_data_directory")

        base_directory = (PROJECT_ROOT / data_directory).resolve()
        self.file_path = (base_directory / file_name).resolve()
        if not self.file_path.is_relative_to(base_directory):
            raise TestDataError(
                message="Excel file must be inside the test data directory",
                operation="ExcelReader initialization",
            )

        self.sheet_name = sheet_name or config.get("excel", "default_sheet")

        self.test_id_column = config.get("excel", "test_id_column")

        if not self.file_path.is_file():
            raise TestDataError(
                message=f"Excel file not found: {self.file_path}",
                operation="ExcelReader initialization",
            )

    def _read_sheet(self, operation):

        workbook = None

        try:
            workbook = load_workbook(
                self.file_path,
                read_only=True,
                data_only=True,
            )

            if self.sheet_name not in workbook.sheetnames:
                raise TestDataError(
                    message=f"Worksheet not found: {self.sheet_name}",
                    operation="read_sheet",
                )

            sheet = workbook[self.sheet_name]

            return operation(sheet)

        except TestDataError:
            raise

        except Exception as error:
            logger.exception("Excel reading operation failed")

            raise TestDataError(
                message=f"Unable to read Excel file: {self.file_path}",
                operation="read_sheet",
            ) from error

        finally:
            if workbook is not None:
                workbook.close()

    def get_row_count(self):

        return self._read_sheet(lambda sheet: sheet.max_row)

    def get_column_count(self):

        return self._read_sheet(lambda sheet: sheet.max_column)

    def read_cell(self, row, column):

        if row < 1 or column < 1:
            raise ValueError("Row and column numbers must start from 1")

        return self._read_sheet(
            lambda sheet: (
                sheet.cell(
                    row=row,
                    column=column,
                ).value
            )
        )

    def read_row(self, row_number):

        if row_number < 1:
            raise ValueError("Row number must start from 1")

        return self._read_sheet(lambda sheet: [cell.value for cell in sheet[row_number]])

    def read_column(self, column_number):

        if column_number < 1:
            raise ValueError("Column number must start from 1")

        return self._read_sheet(
            lambda sheet: [
                row[0]
                for row in sheet.iter_rows(
                    min_col=column_number,
                    max_col=column_number,
                    values_only=True,
                )
            ]
        )

    def read_all_rows(self):

        return self._read_sheet(
            lambda sheet: [list(row) for row in sheet.iter_rows(values_only=True)]
        )

    def get_headers(self):

        headers = self.read_row(1)

        return self._validate_headers(headers)

    @staticmethod
    def _validate_headers(headers):

        if not headers or any(header is None or not str(header).strip() for header in headers):
            raise TestDataError(
                message="Excel contains empty column headers",
                operation="validate_headers",
            )

        headers = [str(header).strip() for header in headers]

        if len(headers) != len(set(headers)):
            raise TestDataError(
                message="Excel contains duplicate column headers",
                operation="validate_headers",
            )

        return headers

    def read_all_data(self):

        rows = self.read_all_rows()

        if not rows:
            return []

        headers = self._validate_headers(rows[0])

        test_data = []

        for row in rows[1:]:
            if all(value is None for value in row):
                continue

            row_data = dict(zip(headers, row))

            test_data.append(row_data)

        logger.info(
            "Excel records loaded: %s | Sheet: %s",
            len(test_data),
            self.sheet_name,
        )

        return test_data

    def get_test_data(self, test_case_id):

        all_data = self.read_all_data()

        if self.test_id_column not in self.get_headers():
            raise TestDataError(
                message=(f"Test ID column not found: {self.test_id_column}"),
                operation="get_test_data",
            )

        matching_records = [
            record
            for record in all_data
            if str(record.get(self.test_id_column, "")).strip() == str(test_case_id).strip()
        ]

        if not matching_records:
            raise TestDataError(
                message=f"Test data not found: {test_case_id}",
                operation="get_test_data",
            )

        if len(matching_records) > 1:
            raise TestDataError(
                message=f"Duplicate Test Case ID: {test_case_id}",
                operation="get_test_data",
            )

        logger.info(
            "Test data retrieved: %s",
            test_case_id,
        )

        return matching_records[0]

    def get_sheet_names(self):

        workbook = None

        try:
            workbook = load_workbook(
                self.file_path,
                read_only=True,
            )

            return workbook.sheetnames

        except Exception as error:
            logger.exception("Unable to retrieve worksheet names")

            raise TestDataError(
                message="Unable to retrieve worksheet names",
                operation="get_sheet_names",
            ) from error

        finally:
            if workbook is not None:
                workbook.close()
