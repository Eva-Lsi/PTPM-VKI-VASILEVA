import unittest

from selenium import webdriver

from pages.search_filter_page import SearchFilterPage


class TestSearchFilter(unittest.TestCase):

    def setUp(self):
        self.driver = webdriver.Chrome()
        self.page = SearchFilterPage(self.driver).open()

    def tearDown(self):
        self.driver.quit()

    def test_all_transactions_shown_without_filters(self):
        self.assertEqual(
            self.page.get_payees(),
            ["HouseRent", "InternetBill", "InternetBill", "Salary", "PowerBill"],
        )

    def test_search_by_payee(self):
        self.page.search_by_payee("Internet")
        self.assertEqual(self.page.get_payees(), ["InternetBill", "InternetBill"])

    def test_search_by_payee_ignores_case(self):
        self.page.search_by_payee("HOUSE")
        self.assertEqual(self.page.get_payees(), ["HouseRent"])

    def test_search_by_account_cash(self):
        self.page.select_account("Cash")
        rows = self.page.get_rows()
        self.assertEqual(len(rows), 3)
        self.assertTrue(all(row["account"] == "Cash" for row in rows))

    def test_search_by_account_bank_savings(self):
        self.page.select_account("Bank Savings")
        self.assertEqual(self.page.get_payees(), ["InternetBill", "Salary"])

    def test_search_by_type_income(self):
        self.page.select_type("INCOME")
        self.assertEqual(self.page.get_rows(), [
            {"account": "Bank Savings", "type": "INCOME", "payee": "Salary", "amount": 5000}
        ])

    def test_search_by_type_expenditure(self):
        self.page.select_type("EXPENDITURE")
        rows = self.page.get_rows()
        self.assertEqual(len(rows), 4)
        self.assertNotIn("Salary", [row["payee"] for row in rows])

    def test_search_by_expenditure_payee(self):
        self.page.search_by_expenditure_payee("bill")
        self.assertEqual(self.page.get_payees(), ["InternetBill", "InternetBill", "PowerBill"])

    def test_expenditure_payee_search_skips_income(self):
        self.page.search_by_expenditure_payee("Salary")
        self.assertEqual(self.page.get_rows(), [])

    def test_combined_filters(self):
        self.page.select_account("Cash")
        self.page.select_type("EXPENDITURE")
        self.page.search_by_payee("Internet")
        self.assertEqual(self.page.get_rows(), [
            {"account": "Cash", "type": "EXPENDITURE", "payee": "InternetBill", "amount": 1200}
        ])

    def test_reset_filters(self):
        self.page.select_account("Bank Savings")
        self.page.select_type("INCOME")
        self.page.search_by_payee("Sal")
        self.assertEqual(len(self.page.get_rows()), 1)

        self.page.reset_filters()
        self.assertEqual(len(self.page.get_rows()), 5)

    def test_empty_result(self):
        self.page.search_by_payee("Nothing")
        self.assertEqual(self.page.get_rows(), [])

    def test_no_result_for_amount(self):
        self.page.search_by_payee("500")
        self.assertEqual(self.page.get_rows(), [])


if __name__ == "__main__":
    unittest.main()
