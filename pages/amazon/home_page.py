from pages.base_page import BasePage


class AmazonHomePage(BasePage):

    SEARCH_HINT = (
        "id",
        "in.amazon.mShop.android.shopping:id/chrome_search_hint_view"
    )

    SEARCH_HINT_TEXT = "Search or ask a question"

    def assert_home_page(self):
        self.assert_text_equals(
            self.SEARCH_HINT,
            self.SEARCH_HINT_TEXT
        )