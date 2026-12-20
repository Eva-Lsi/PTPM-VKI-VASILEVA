import unittest  # Подключаем unittest, встроенную библиотеку Python для запуска проверок.

from src.delivery_service import calculate_delivery_cost as rasschitat_dostavku  # Импортируем учебную функцию расчёта под понятным именем. as означает «назовём здесь».

OSHIBKA = (-1, "0000-00-00")  # Задаём ожидаемую пару для ошибочного ввода.
DATA_OTPRAVKI = "2026-09-03"  # Запоминаем дату отправки для сравнения со сроком доставки.


class TestRaschetDostavki(unittest.TestCase):  # TestCase даёт тестам готовые способы сравнения результатов.
    """Проверка расчета стоимости и даты доставки."""  # Общее описание группы тестов на стоимость и сроки.

    def test_ves_i_rasstoyanie_vne_granic_vydayut_oshibku(self):  # Проверяем нарушение нижней границы веса и верхней границы пути.
        self.assertEqual(rasschitat_dostavku(0.09, 100, "обычный"), OSHIBKA)  # assertEqual сравнивает ответ для 0.09 кг с ожидаемым отказом.
        self.assertEqual(rasschitat_dostavku(1.0, 5001, "обычный"), OSHIBKA)  # Для пути 5001 км тоже ожидаем отказ.

    def test_neizvestnyy_tip_posylki_vydaet_oshibku(self):  # Проверяем незнакомый вид посылки.
        self.assertEqual(rasschitat_dostavku(1.0, 100, "стеклянный"), OSHIBKA)  # «Стеклянный» отсутствует в списке разрешённых видов.

    # !!! ТЕСТ ПАДАЕТ (ERROR) — ошибка в src/delivery_service.py, строка 12:
    # сравнение "abc" < 0.1 вызывает TypeError вместо возврата (-1, "0000-00-00").
    # Исправление строки 12:
    # if not isinstance(weight, (int, float)) or not isinstance(distance, int) or weight < 0.1 or weight > 50.0 or distance < 1 or distance > 5000:
    def test_ves_ne_chislom_vydaet_oshibku(self):  # Проверяем обработку текста вместо веса.
        self.assertEqual(rasschitat_dostavku("abc", 100, "обычный"), OSHIBKA)  # Ожидаем отказ, но строка 12 выдаёт TypeError, потому что текст сравнивают с числом.

    def test_legkaya_obychnaya_posylka_cena_i_data(self):  # Проверяем цену и дату простой доставки.
        self.assertEqual(rasschitat_dostavku(1.0, 100, "обычный"), (700, "2026-09-04"))  # За 100 км получаем 200 плюс 500 рублей. Дата на день позже отправки.

    def test_sredniy_ves_umnozhaet_cenu_na_1_2(self):  # Проверяем надбавку для среднего веса.
        self.assertEqual(rasschitat_dostavku(10.0, 100, "обычный")[0], 840)  # Берём цену по индексу 0. Для 10 кг ожидаем 700 умножить на 1.2.

    def test_tyazhelyy_ves_umnozhaet_cenu_na_1_5(self):  # Проверяем начало тарифа для тяжёлых посылок.
        self.assertEqual(rasschitat_dostavku(20.0, 100, "обычный")[0], 1050)  # При 20 кг цена уже равна 700 умножить на 1.5.

    def test_hrupkaya_posylka_plyus_300(self):  # Проверяем плату за хрупкость.
        self.assertEqual(rasschitat_dostavku(1.0, 100, "хрупкий")[0], 1000)  # Ждём 700 плюс 300 рублей.

    def test_opasnaya_posylka_plyus_1000(self):  # Проверяем плату за опасный груз.
        self.assertEqual(rasschitat_dostavku(1.0, 100, "опасный")[0], 1700)  # Ждём 700 плюс 1000 рублей.

    # !!! ТЕСТ ПАДАЕТ (FAIL) — ошибка в src/delivery_service.py, строка 36:
    # total_cost *= 0.5 делает экспресс в 2 раза ДЕШЕВЛЕ (350 вместо 700).
    # Исправление строки 36: total_cost *= 1.5
    def test_express_dorozhe_obychnoy_dostavki(self):  # Проверяем, что срочная доставка дороже обычной.
        obychnaya_tsena = rasschitat_dostavku(1.0, 100, "обычный")[0]  # Сохраняем обычную цену одной и той же посылки.
        srochnaya_tsena = rasschitat_dostavku(1.0, 100, "обычный", True)[0]  # True включает срочную доставку. Сохраняем её цену.
        self.assertGreater(srochnaya_tsena, obychnaya_tsena)  # assertGreater требует, чтобы первое число было больше. Получаем 350 вместо суммы выше 700.

    # !!! ТЕСТ ПАДАЕТ (FAIL) — ошибка в src/delivery_service.py, строка 44:
    # при 1 дне доставки 1 // 2 = 0, экспресс "приходит" в день отправки (2026-09-03).
    # Исправление строки 44: days_needed = max(1, days_needed // 2)
    def test_express_ne_v_den_otpravki(self):  # Проверяем минимальный срок срочной доставки.
        data_dostavki = rasschitat_dostavku(1.0, 100, "обычный", True)[1]  # Берём дату из второй части пары, её индекс равен 1.
        self.assertGreater(data_dostavki, DATA_OTPRAVKI)  # Требуем дату позже отправки. Из-за строки 44 обе даты одинаковые.


    # --- Крайние (граничные) случаи ---
    def test_minimalnyy_ves_0_1_kg_prinimaetsya(self):  # Проверяем самую лёгкую допустимую посылку.
        self.assertEqual(rasschitat_dostavku(0.1, 100, "обычный"), (700, "2026-09-04"))  # Ровно 0.1 кг принимается с обычной ценой и сроком.

    def test_maksimalnyy_ves_50_kg_prinimaetsya(self):  # Проверяем максимальный допустимый вес.
        self.assertEqual(rasschitat_dostavku(50.0, 100, "обычный")[0], 1050)  # При 50 кг должна примениться надбавка за тяжёлый груз.

    def test_ves_bolshe_50_kg_vydaet_oshibku(self):  # Проверяем превышение допустимого веса.
        self.assertEqual(rasschitat_dostavku(50.1, 100, "обычный"), OSHIBKA)  # Для 50.1 кг ожидаем отказ.

    def test_nulevoe_rasstoyanie_vydaet_oshibku(self):  # Проверяем путь нулевой длины.
        self.assertEqual(rasschitat_dostavku(1.0, 0, "обычный"), OSHIBKA)  # Для 0 км ожидаем код ошибки.

    def test_minimalnoe_rasstoyanie_1_km_prinimaetsya(self):  # Проверяем кратчайший разрешённый путь.
        self.assertEqual(rasschitat_dostavku(1.0, 1, "обычный"), (205, "2026-09-04"))  # За 1 км берём 200 плюс 5 рублей. Срок один день.

    def test_maksimalnoe_rasstoyanie_5000_km_prinimaetsya(self):  # Проверяем самый длинный допустимый путь.
        self.assertEqual(rasschitat_dostavku(1.0, 5000, "обычный"), (25200, "2026-09-13"))  # За 5000 км ожидаем 25200 рублей и десять дней пути.

    def test_ves_rovno_5_kg_bez_koefficienta(self):  # Проверяем границу между лёгкой и средней посылкой.
        self.assertEqual(rasschitat_dostavku(5.0, 100, "обычный")[0], 700)  # При 5 кг цена ещё без надбавки, то есть 700 рублей.

    def test_odin_den_dostavki_na_kazhdye_500_km(self):  # Проверяем расчёт срока для обычной доставки.
        self.assertEqual(rasschitat_dostavku(1.0, 1000, "обычный")[1], "2026-09-05")  # Для 1000 км прибавляем к 3 сентября два дня.

    def test_express_sokrashchaet_srok_vdvoe(self):  # Проверяем сокращение срока для длинного маршрута.
        self.assertEqual(rasschitat_dostavku(1.0, 2000, "обычный", True)[1], "2026-09-05")  # На 2000 км обычный срок четыре дня, срочный два дня.


if __name__ == "__main__":  # Если файл запустили напрямую, выполняем следующую строку.
    unittest.main()  # unittest находит и запускает тесты в этом файле.
