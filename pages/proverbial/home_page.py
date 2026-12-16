from pages.base_page import BasePage


class ProverbialHomePage(BasePage):
    WELCOME = ("id", "com.lambdatest.proverbial:id/Textbox")
    WELCOME_TEXT = "Hello! Welcome to lambdatest Sample App called Proverbial"

    def assert_welcome(self):
        self.assert_text_equals(self.WELCOME, self.WELCOME_TEXT)
