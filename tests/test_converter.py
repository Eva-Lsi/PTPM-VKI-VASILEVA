import unittest

from src.converter import Converter


class TestConverter(unittest.TestCase):

    def test_from_100_7_returns_1000(self):
        self.assertEqual(Converter.do(100.7), 1000)
        self.assertEqual(Converter.do(100.8), 1000)
        self.assertEqual(Converter.do(5000.4), 1000)

    def test_from_0_to_100_7_returns_integer_part(self):
        self.assertEqual(Converter.do(0.1), 0)
        self.assertEqual(Converter.do(65.7), 65)
        self.assertEqual(Converter.do(100.6), 100)

    def test_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            Converter.do(0.0)

    def test_from_minus_30_4_to_0_returns_integer_part_minus_5(self):
        self.assertEqual(Converter.do(-0.1), -5)
        self.assertEqual(Converter.do(-12.9), -17)
        self.assertEqual(Converter.do(-30.4), -35)

    def test_to_minus_30_5_returns_minus_2000(self):
        self.assertEqual(Converter.do(-30.5), -2000)
        self.assertEqual(Converter.do(-30.6), -2000)
        self.assertEqual(Converter.do(-94.5), -2000)

    def test_result_is_int(self):
        for x in (150.2, 42.9, -3.3, -77.7):
            with self.subTest(x=x):
                self.assertIs(type(Converter.do(x)), int)


if __name__ == "__main__":
    unittest.main()
