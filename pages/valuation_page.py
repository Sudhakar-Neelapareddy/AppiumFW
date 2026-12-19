from components.valuation_state import ValuationState, probe_valuation
from pages.base_page import BasePage


class ValuationPage(BasePage):
    def validate_valuation(self, model_name, storage_variant=None):
        expected = f"{model_name} ({storage_variant})" if storage_variant else model_name
        state = self.get_wait().until(
            lambda driver: probe_valuation(driver, expected),
            message=f"Expected Cashify valuation or confirmed authentication gate for {expected}",
        )
        if state is ValuationState.AUTHENTICATION_REQUIRED:
            self.logger.info("Valuation blocked by confirmed authentication gate for %s", expected)
        else:
            self.logger.info("Verified positive Cashify valuation for %s", expected)
        return state
