from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait


class SearchFilterPage:
    URL = "https://www.globalsqa.com/angularJs-protractor/SearchFilter/"

    _PAYEE_INPUT = (By.ID, "input1")
    _ACCOUNT_SELECT = (By.ID, "input2")
    _TYPE_SELECT = (By.ID, "input3")
    _EXPENDITURE_PAYEE_INPUT = (By.ID, "input4")
    _ROWS = (By.CSS_SELECTOR, "table tbody tr")

    def __init__(self, driver):
        self._driver = driver

    def open(self):
        self._driver.get(self.URL)
        WebDriverWait(self._driver, 10).until(EC.presence_of_all_elements_located(self._ROWS))
        return self

    def _type_text(self, locator, text):
        field = self._driver.find_element(*locator)
        field.clear()
        field.send_keys(text)

    def search_by_payee(self, text):
        self._type_text(self._PAYEE_INPUT, text)

    def search_by_expenditure_payee(self, text):
        self._type_text(self._EXPENDITURE_PAYEE_INPUT, text)

    def select_account(self, account):
        Select(self._driver.find_element(*self._ACCOUNT_SELECT)).select_by_visible_text(account)

    def select_type(self, txn_type):
        Select(self._driver.find_element(*self._TYPE_SELECT)).select_by_visible_text(txn_type)

    def reset_filters(self):
        self._type_text(self._PAYEE_INPUT, "")
        self._type_text(self._EXPENDITURE_PAYEE_INPUT, "")
        self.select_account("All Accounts")
        self.select_type("All Types")

    def get_rows(self):
        rows = []
        for row in self._driver.find_elements(*self._ROWS):
            cells = [cell.text for cell in row.find_elements(By.TAG_NAME, "td")]
            rows.append({"account": cells[1], "type": cells[2], "payee": cells[3], "amount": int(cells[4])})
        return rows

    def get_payees(self):
        return [row["payee"] for row in self.get_rows()]
