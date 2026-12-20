import unittest  # Подключаем unittest, встроенную библиотеку Python для запуска проверок.

from src.converter import Converter  # Берём из файла converter.py проверяемый класс.


class TestPreobrazovaniya(unittest.TestCase):  # TestCase даёт классу тестов команды для сравнения результатов.

    def test_ot_100_7_poluchaem_1000(self):  # Проверяем верхнюю область, начиная с 100.7.
        self.assertEqual(Converter.do(100.7), 1000)  # assertEqual сравнивает ответ метода с 1000 на самой границе.
        self.assertEqual(Converter.do(100.8), 1000)  # Проверяем число на одну десятую выше границы.
        self.assertEqual(Converter.do(5000.4), 1000)  # Проверяем, что большое число тоже даёт 1000.

    def test_polozhitelnye_bez_drobi(self):  # Проверяем отбрасывание дроби между нулём и 100.7.
        self.assertEqual(Converter.do(0.1), 0)  # У числа чуть больше нуля целая часть равна нулю.
        self.assertEqual(Converter.do(65.7), 65)  # Ожидаем 65, потому что дробь отбрасывается без округления.
        self.assertEqual(Converter.do(100.6), 100)  # Проверяем число чуть ниже верхней границы.

    def test_nol_vyzyvaet_oshibku(self):  # Проверяем запрет на входное значение ноль.
        with self.assertRaises(ValueError):  # assertRaises ждёт ошибку ValueError внутри блока. Без неё тест упадёт.
            Converter.do(0.0)  # Передаём ноль, чтобы вызвать ожидаемую ошибку.

    def test_otritsatelnye_bez_drobi_minus_5(self):  # Проверяем вычитание пяти для отрицательных чисел выше −30.5.
        self.assertEqual(Converter.do(-0.1), -5)  # После отбрасывания дроби остаётся 0. Вычитаем 5.
        self.assertEqual(Converter.do(-12.9), -17)  # Получаем −12 и вычитаем 5. Ожидаем −17.
        self.assertEqual(Converter.do(-30.4), -35)  # Чуть выше нижней границы получаем −30 минус 5.

    def test_ot_minus_30_5_i_nizhe_poluchaem_minus_2000(self):  # Проверяем нижнюю область, включая −30.5.
        self.assertEqual(Converter.do(-30.5), -2000)  # На самой границе ответ уже равен −2000.
        self.assertEqual(Converter.do(-30.6), -2000)  # На одну десятую ниже границы ответ тот же.
        self.assertEqual(Converter.do(-94.5), -2000)  # Проверяем значение далеко за нижней границей.


if __name__ == "__main__":  # Если файл запустили напрямую, выполняем следующую строку.
    unittest.main()  # unittest находит и запускает тесты в этом файле.
