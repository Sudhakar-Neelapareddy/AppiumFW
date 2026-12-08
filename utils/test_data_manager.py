from config.config_reader import config
from utils.excel_reader import ExcelReader
from utils.exceptions import TestDataError
from utils.json_reader import JSONReader
from utils.logger import get_logger

logger = get_logger("TestDataManager")


class TestDataManager:
    SUPPORTED_SOURCES = ("json", "excel")

    def __init__(
        self,
        source=None,
        file_name=None,
        sheet_name=None,
    ):

        self.source = (source or config.get("test_data", "source")).strip().lower()

        if self.source not in self.SUPPORTED_SOURCES:
            raise TestDataError(
                message=f"Unsupported test data source: {self.source}",
                operation="TestDataManager initialization",
            )

        if self.source == "json":
            self.file_name = file_name or config.get("test_data", "json_file")

            self.reader = JSONReader(self.file_name)

        else:
            self.file_name = file_name or config.get("test_data", "excel_file")

            self.sheet_name = sheet_name or config.get("test_data", "excel_sheet")

            self.reader = ExcelReader(
                file_name=self.file_name,
                sheet_name=self.sheet_name,
            )

        logger.info(
            "Test Data Manager initialized | Source: %s | File: %s",
            self.source,
            self.file_name,
        )

    def get_test_data(
        self,
        test_case_id,
        required_fields=None,
    ):

        if not isinstance(test_case_id, str) or not test_case_id.strip():
            raise TestDataError(
                message="Test Case ID cannot be empty",
                operation="get_test_data",
            )

        test_case_id = test_case_id.strip()

        test_data = self.reader.get_test_data(test_case_id)

        if not isinstance(test_data, dict):
            raise TestDataError(
                message=f"Invalid test data for {test_case_id}",
                operation="get_test_data",
            )

        if required_fields:
            self.validate_required_fields(
                test_data,
                required_fields,
            )

        logger.info(
            "Test data loaded | Test Case: %s | Source: %s",
            test_case_id,
            self.source,
        )

        return test_data

    def get_all_test_data(self):

        if self.source == "json":
            data = self.reader.read_data()

            if not isinstance(data, dict):
                raise TestDataError(
                    message="JSON test data must be an object",
                    operation="get_all_test_data",
                )

            records = []

            for test_case_id, test_data in data.items():
                if not isinstance(test_data, dict):
                    raise TestDataError(
                        message=f"Invalid test data for {test_case_id}",
                        operation="get_all_test_data",
                    )

                record = {
                    **test_data,
                    "TestCaseID": test_case_id,
                }

                records.append(record)

            return records

        return self.reader.read_all_data()

    def get_test_case_ids(self):

        records = self.get_all_test_data()

        id_column = "TestCaseID" if self.source == "json" else self.reader.test_id_column

        test_case_ids = []

        for record in records:
            self.validate_required_fields(
                record,
                [id_column],
            )

            test_case_ids.append(str(record[id_column]).strip())

        if len(test_case_ids) != len(set(test_case_ids)):
            raise TestDataError(
                message="Duplicate Test Case IDs found",
                operation="get_test_case_ids",
            )

        return test_case_ids

    def get_value(self, test_case_id, field_name):

        test_data = self.get_test_data(test_case_id)

        if field_name not in test_data:
            raise TestDataError(
                message=f"Test data field not found: {field_name}",
                operation="get_value",
            )

        return test_data[field_name]

    @staticmethod
    def validate_required_fields(
        test_data,
        required_fields,
    ):

        missing_fields = []

        for field in required_fields:
            if field not in test_data:
                missing_fields.append(field)

                continue

            value = test_data[field]

            if value is None:
                missing_fields.append(field)

            elif isinstance(value, str) and not value.strip():
                missing_fields.append(field)

        if missing_fields:
            raise TestDataError(
                message=("Missing mandatory test data fields: " + ", ".join(missing_fields)),
                operation="validate_required_fields",
            )

        return True

    def get_data_source(self):

        return self.source

    def get_datasets(
        self,
        test_case_id,
        required_fields=None,
        enabled_only=True,
    ):

        test_data = self.get_test_data(test_case_id)

        if "datasets" in test_data:
            datasets = test_data["datasets"]

        else:
            datasets = [
                {
                    "dataset_id": "default",
                    **test_data,
                }
            ]

        if not isinstance(datasets, list) or not datasets:
            raise TestDataError(
                message=f"Invalid datasets for: {test_case_id}",
                operation="get_datasets",
            )

        validated_datasets = []

        dataset_ids = set()

        for dataset in datasets:
            if not isinstance(dataset, dict):
                raise TestDataError(
                    message=f"Invalid dataset for: {test_case_id}",
                    operation="get_datasets",
                )

            self.validate_required_fields(
                dataset,
                ["dataset_id"],
            )

            dataset_id = dataset["dataset_id"]

            if not isinstance(dataset_id, str):
                raise TestDataError(
                    message="Dataset ID must be a string",
                    operation="get_datasets",
                )

            dataset_id = dataset_id.strip()

            if dataset_id in dataset_ids:
                raise TestDataError(
                    message=f"Duplicate dataset ID: {dataset_id}",
                    operation="get_datasets",
                )

            dataset_ids.add(dataset_id)

            enabled = dataset.get(
                "enabled",
                True,
            )

            if not isinstance(enabled, bool):
                raise TestDataError(
                    message=f"Invalid enabled flag: {dataset_id}",
                    operation="get_datasets",
                )

            if enabled_only and not enabled:
                logger.info(
                    "Disabled dataset excluded: %s",
                    dataset_id,
                )

                continue

            if required_fields:
                self.validate_required_fields(
                    dataset,
                    required_fields,
                )

            validated_datasets.append(
                {
                    **dataset,
                    "dataset_id": dataset_id,
                    "enabled": enabled,
                }
            )

        if not validated_datasets:
            raise TestDataError(
                message=f"No eligible datasets found for: {test_case_id}",
                operation="get_datasets",
            )

        logger.info(
            "Datasets loaded | Test Case: %s | Count: %s",
            test_case_id,
            len(validated_datasets),
        )

        return validated_datasets

    def get_dataset(
        self,
        test_case_id,
        dataset_id,
        required_fields=None,
    ):

        datasets = self.get_datasets(
            test_case_id=test_case_id,
            enabled_only=False,
        )

        for dataset in datasets:
            if dataset["dataset_id"] == dataset_id:
                if required_fields:
                    self.validate_required_fields(
                        dataset,
                        required_fields,
                    )

                return dataset

        raise TestDataError(
            message=f"Dataset not found: {test_case_id}/{dataset_id}",
            operation="get_dataset",
        )
