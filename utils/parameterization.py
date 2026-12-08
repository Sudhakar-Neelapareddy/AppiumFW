import pytest

from utils.logger import get_logger
from utils.test_data_manager import TestDataManager

logger = get_logger("Parameterization")


def load_test_parameters(
    test_case_id,
    required_fields=None,
    source=None,
    file_name=None,
    sheet_name=None,
):

    manager = TestDataManager(
        source=source,
        file_name=file_name,
        sheet_name=sheet_name,
    )

    datasets = manager.get_datasets(
        test_case_id=test_case_id,
        required_fields=required_fields,
        enabled_only=True,
    )

    parameters = []

    for dataset in datasets:
        dataset_id = dataset["dataset_id"]

        parameter = pytest.param(
            dataset,
            id=f"{test_case_id}_{dataset_id}",
        )

        parameters.append(parameter)

    logger.info(
        "Pytest parameters generated | Test Case: %s | Count: %s",
        test_case_id,
        len(parameters),
    )

    return parameters
