import json
from pathlib import Path
from uuid import uuid4

from config.config_reader import config
from utils.exceptions import TestDataError
from utils.logger import get_logger

logger = get_logger("JSONWriter")

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class JSONWriter:
    def __init__(self, file_name):

        report_directory = config.get("json", "report_directory")

        self.encoding = config.get("json", "encoding")

        base_directory = (PROJECT_ROOT / report_directory).resolve()

        self.file_path = (base_directory / file_name).resolve()

        if not self.file_path.is_relative_to(base_directory):
            raise TestDataError(
                message="JSON file must be inside the report directory",
                operation="JSONWriter initialization",
            )

        if self.file_path.suffix.lower() != ".json":
            raise TestDataError(
                message="File must have .json extension",
                operation="JSONWriter initialization",
            )

    def write_data(self, data):

        temporary_path = self.file_path.with_name(f".{self.file_path.stem}_{uuid4().hex}.json")

        try:
            self.file_path.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            with temporary_path.open(
                mode="w",
                encoding=self.encoding,
            ) as file:
                json.dump(
                    data,
                    file,
                    indent=4,
                    ensure_ascii=False,
                    allow_nan=False,
                )

            temporary_path.replace(self.file_path)

            logger.info(
                "JSON file saved: %s",
                self.file_path,
            )

            return self.file_path

        except Exception as error:
            logger.exception("JSON writing operation failed")

            raise TestDataError(
                message=f"Unable to write JSON file: {self.file_path}",
                operation="write_data",
            ) from error

        finally:
            temporary_path.unlink(missing_ok=True)

    def read_existing_data(self):

        if not self.file_path.is_file():
            raise TestDataError(
                message=f"JSON file not found: {self.file_path}",
                operation="read_existing_data",
            )

        try:
            with self.file_path.open(
                mode="r",
                encoding=self.encoding,
            ) as file:
                return json.load(file)

        except Exception as error:
            logger.exception("Unable to read existing JSON data")

            raise TestDataError(
                message="Unable to read existing JSON file",
                operation="read_existing_data",
            ) from error

    def create_file(self, initial_data=None):

        if self.file_path.exists():
            logger.info(
                "JSON file already exists: %s",
                self.file_path,
            )

            return self.file_path

        if initial_data is None:
            initial_data = {}

        return self.write_data(initial_data)

    def update_value(self, key, value):

        data = self.read_existing_data()

        if not isinstance(data, dict):
            raise TestDataError(
                message="JSON root must be an object",
                operation="update_value",
            )

        data[key] = value

        return self.write_data(data)

    def update_nested_value(self, keys, value):

        if not keys:
            raise ValueError("At least one JSON key is required")

        data = self.read_existing_data()

        current = data

        for key in keys[:-1]:
            if not isinstance(current, dict):
                raise TestDataError(
                    message=f"Invalid JSON object before key: {key}",
                    operation="update_nested_value",
                )

            if key not in current:
                raise TestDataError(
                    message=f"Nested JSON key not found: {key}",
                    operation="update_nested_value",
                )

            current = current[key]

        if not isinstance(current, dict):
            raise TestDataError(
                message="Target JSON value must be an object",
                operation="update_nested_value",
            )

        current[keys[-1]] = value

        return self.write_data(data)

    def append_record(self, record):

        if self.file_path.exists():
            data = self.read_existing_data()

        else:
            data = []

        if not isinstance(data, list):
            raise TestDataError(
                message="JSON root must be an array",
                operation="append_record",
            )

        data.append(record)

        return self.write_data(data)

    def append_records(self, records):

        if self.file_path.exists():
            data = self.read_existing_data()

        else:
            data = []

        if not isinstance(data, list):
            raise TestDataError(
                message="JSON root must be an array",
                operation="append_records",
            )

        data.extend(records)

        return self.write_data(data)

    def delete_key(self, key):

        data = self.read_existing_data()

        if not isinstance(data, dict):
            raise TestDataError(
                message="JSON root must be an object",
                operation="delete_key",
            )

        if key not in data:
            raise TestDataError(
                message=f"JSON key not found: {key}",
                operation="delete_key",
            )

        del data[key]

        return self.write_data(data)
