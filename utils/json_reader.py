import json
from pathlib import Path

from config.config_reader import config
from utils.exceptions import TestDataError
from utils.logger import get_logger

logger = get_logger("JSONReader")

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class JSONReader:
    def __init__(self, file_name):

        data_directory = config.get("json", "test_data_directory")

        self.encoding = config.get("json", "encoding")

        base_directory = (PROJECT_ROOT / data_directory).resolve()

        self.file_path = (base_directory / file_name).resolve()

        if not self.file_path.is_relative_to(base_directory):
            raise TestDataError(
                message="JSON file must be inside the test data directory",
                operation="JSONReader initialization",
            )

        if self.file_path.suffix.lower() != ".json":
            raise TestDataError(
                message="File must have .json extension",
                operation="JSONReader initialization",
            )

        if not self.file_path.is_file():
            raise TestDataError(
                message=f"JSON file not found: {self.file_path}",
                operation="JSONReader initialization",
            )

    @staticmethod
    def _validate_duplicate_keys(pairs):

        result = {}

        for key, value in pairs:
            if key in result:
                raise TestDataError(
                    message=f"Duplicate JSON key: {key}",
                    operation="validate_json",
                )

            result[key] = value

        return result

    @staticmethod
    def _reject_invalid_constant(value):

        raise TestDataError(
            message=f"Invalid JSON constant: {value}",
            operation="validate_json",
        )

    def read_data(self):

        try:
            with self.file_path.open(
                mode="r",
                encoding=self.encoding,
            ) as file:
                data = json.load(
                    file,
                    object_pairs_hook=self._validate_duplicate_keys,
                    parse_constant=self._reject_invalid_constant,
                )

            logger.info(
                "JSON data loaded successfully: %s",
                self.file_path.name,
            )

            return data

        except TestDataError:
            raise

        except json.JSONDecodeError as error:
            logger.exception(
                "Invalid JSON file: %s",
                self.file_path,
            )

            raise TestDataError(
                message=(f"Invalid JSON at line {error.lineno}, column {error.colno}"),
                operation="read_data",
            ) from error

        except Exception as error:
            logger.exception("JSON reading operation failed")

            raise TestDataError(
                message=f"Unable to read JSON file: {self.file_path}",
                operation="read_data",
            ) from error

    def get_value(self, key):

        data = self.read_data()

        if not isinstance(data, dict):
            raise TestDataError(
                message="JSON root must be an object",
                operation="get_value",
            )

        if key not in data:
            raise TestDataError(
                message=f"JSON key not found: {key}",
                operation="get_value",
            )

        return data[key]

    def get_nested_value(self, *keys):

        if not keys:
            raise ValueError("At least one JSON key is required")

        data = self.read_data()

        for key in keys:
            if not isinstance(data, dict):
                raise TestDataError(
                    message=f"Expected JSON object before key: {key}",
                    operation="get_nested_value",
                )

            if key not in data:
                raise TestDataError(
                    message=f"Nested JSON key not found: {key}",
                    operation="get_nested_value",
                )

            data = data[key]

        return data

    def get_test_data(self, test_case_id):

        test_data = self.get_value(test_case_id)

        if not isinstance(test_data, dict):
            raise TestDataError(
                message=f"Invalid test data for: {test_case_id}",
                operation="get_test_data",
            )

        logger.info(
            "JSON test data retrieved: %s",
            test_case_id,
        )

        return test_data

    def get_all_test_cases(self):

        data = self.read_data()

        if not isinstance(data, dict):
            raise TestDataError(
                message="JSON root must be an object",
                operation="get_all_test_cases",
            )

        return list(data.keys())

    def key_exists(self, key):

        data = self.read_data()

        if not isinstance(data, dict):
            raise TestDataError(
                message="JSON root must be an object",
                operation="key_exists",
            )

        return key in data

    def get_record_count(self):

        data = self.read_data()

        if not isinstance(data, (dict, list)):
            raise TestDataError(
                message="JSON root must be an object or array",
                operation="get_record_count",
            )

        return len(data)
