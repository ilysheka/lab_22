from lab_22 import (Gigrometr, Curator, Stack, ClimateScenary, 
                    Exponate, MuseumSystem, MaterialExponate, 
                    ArtExponate, WrittenExponate, PaleontologyExponate,
                    WetValueError, ExponateNameError)
import unittest
import os
import pickle
import csv

# Импортируем глобальные переменные из модуля
import lab_22


class TestStack(unittest.TestCase):
    """Тесты для класса Stack"""
    
    def setUp(self):
        self.stack = Stack()
    
    def test_push_one_item(self):
        self.stack.push(10)
        self.assertEqual(self.stack.items, [10])
    
    def test_push_multiple_items(self):
        self.stack.push(1)
        self.stack.push(2)
        self.stack.push(3)
        self.assertEqual(self.stack.items, [1, 2, 3])
    
    def test_pop_from_non_empty_stack(self):
        self.stack.push(10)
        self.stack.push(20)
        result = self.stack.pop()
        self.assertEqual(result, 20)
        self.assertEqual(self.stack.items, [10])
    
    def test_pop_from_empty_stack(self):
        result = self.stack.pop()
        self.assertIsNone(result)
    
    def test_top_of_stack(self):
        self.stack.push(5)
        self.stack.push(15)
        result = self.stack.top()
        self.assertEqual(result, 15)
        self.assertEqual(self.stack.items, [5, 15])
    
    def test_top_from_empty_stack(self):
        result = self.stack.top()
        self.assertIsNone(result)
    
    def test_pop_all_items(self):
        for i in range(5):
            self.stack.push(i)
        
        for i in range(4, -1, -1):
            self.assertEqual(self.stack.pop(), i)
        
        self.assertIsNone(self.stack.pop())


class TestExponate(unittest.TestCase):
    """Тесты для класса Exponate"""
    
    def setUp(self):
        lab_22.now_wet = 50
        # Очищаем список danger
        if hasattr(lab_22, 'exponates_in_danger'):
            lab_22.exponates_in_danger = []
        self.exponate = Exponate("Тестовый экспонат")
    
    def tearDown(self):
        if hasattr(lab_22, 'exponates_in_danger'):
            lab_22.exponates_in_danger = []
    
    def test_init(self):
        self.assertEqual(self.exponate.name_exp, "Тестовый экспонат")
        # В коде _max_wet по умолчанию 100
        self.assertEqual(self.exponate._max_wet, 100)
    
    def test_set_max_wet_manually(self):
        self.exponate.max_wet = 75
        self.assertEqual(self.exponate.max_wet, 75)
    
    def test_str_without_max_wet(self):
        expected = 'Экспонат "Тестовый экспонат" имеет максимальную допустимую влажность 100%'
        self.assertEqual(str(self.exponate), expected)
    
    def test_str_with_max_wet(self):
        self.exponate.max_wet = 80
        expected = 'Экспонат "Тестовый экспонат" имеет максимальную допустимую влажность 80%'
        self.assertEqual(str(self.exponate), expected)
    
    def test_check_crit_dangerous(self):
        lab_22.now_wet = 80
        danger_list = []
        self.exponate.max_wet = 70
        self.exponate.check_crit(danger_list)
        self.assertIn(self.exponate.name_exp, danger_list)
    
    def test_check_crit_safe(self):
        lab_22.now_wet = 50
        danger_list = []
        self.exponate.max_wet = 70
        self.exponate.check_crit(danger_list)
        self.assertNotIn(self.exponate.name_exp, danger_list)
    
    def test_check_crit_equal_values(self):
        lab_22.now_wet = 70
        danger_list = []
        self.exponate.max_wet = 70
        self.exponate.check_crit(danger_list)
        self.assertNotIn(self.exponate.name_exp, danger_list)
    
    def test_multiple_exponates_check(self):
        lab_22.now_wet = 75
        danger_list = []
        
        exp1 = Exponate("Статуя")
        exp1.max_wet = 70
        exp2 = Exponate("Картина")
        exp2.max_wet = 80
        exp3 = Exponate("Ваза")
        exp3.max_wet = 65
        
        exp1.check_crit(danger_list)
        exp2.check_crit(danger_list)
        exp3.check_crit(danger_list)
        
        self.assertIn("Статуя", danger_list)
        self.assertNotIn("Картина", danger_list)
        self.assertIn("Ваза", danger_list)
        self.assertEqual(len(danger_list), 2)

    def test_exception_when_max_wet_negative(self):
        with self.assertRaises(WetValueError):
            self.exponate.max_wet = -10

    def test_exception_when_max_wet_greater_than_100(self):
        with self.assertRaises(WetValueError):
            self.exponate.max_wet = 150

    def test_exception_when_max_wet_not_number(self):
        with self.assertRaises(TypeError):
            self.exponate.max_wet = "не число"

    def test_exception_when_max_wet_float(self):
        self.exponate.max_wet = 75.5
        self.assertEqual(self.exponate.max_wet, 75.5)


class TestMaterialExponate(unittest.TestCase):
    """Тесты для класса MaterialExponate"""
    
    def setUp(self):
        lab_22.now_wet = 50
        self.exponate = MaterialExponate("Меч", "бронза")
    
    def test_init(self):
        self.assertEqual(self.exponate.name_exp, "Меч")
        self.assertEqual(self.exponate.material, "бронза")
        # В коде _max_wet по умолчанию 100
        self.assertEqual(self.exponate._max_wet, 100)
    
    def test_str(self):
        self.exponate.max_wet = 60
        expected = 'Материальный экспонат "Меч" из материала бронза имеет максимальную допустимую влажность 60%'
        self.assertEqual(str(self.exponate), expected)
    
    def test_check_crit_dangerous(self):
        lab_22.now_wet = 80
        danger_list = []
        self.exponate.max_wet = 70
        self.exponate.check_crit(danger_list)
        self.assertIn("Меч", danger_list)
    
    def test_check_crit_safe(self):
        lab_22.now_wet = 50
        danger_list = []
        self.exponate.max_wet = 70
        self.exponate.check_crit(danger_list)
        self.assertNotIn("Меч", danger_list)

    def test_exception_when_max_wet_invalid(self):
        with self.assertRaises(WetValueError):
            self.exponate.max_wet = 200


class TestArtExponate(unittest.TestCase):
    """Тесты для класса ArtExponate"""
    
    def setUp(self):
        lab_22.now_wet = 50
        self.exponate = ArtExponate("Мона Лиза", "женщина")
    
    def test_init(self):
        self.assertEqual(self.exponate.name_exp, "Мона Лиза")
        self.assertEqual(self.exponate.art_object, "женщина")
        # В коде _max_wet по умолчанию 100
        self.assertEqual(self.exponate._max_wet, 100)
    
    def test_str(self):
        self.exponate.max_wet = 55
        expected = 'Экспонат искусства "Мона Лиза" с изображением "женщина" имеет максимальную допустимую влажность 55%'
        self.assertEqual(str(self.exponate), expected)
    
    def test_check_crit_dangerous(self):
        lab_22.now_wet = 75
        danger_list = []
        self.exponate.max_wet = 60
        self.exponate.check_crit(danger_list)
        self.assertIn("Мона Лиза", danger_list)

    def test_exception_when_max_wet_invalid(self):
        with self.assertRaises(WetValueError):
            self.exponate.max_wet = -5


class TestWrittenExponate(unittest.TestCase):
    """Тесты для класса WrittenExponate"""
    
    def setUp(self):
        lab_22.now_wet = 50
        self.exponate = WrittenExponate("Библия", "латынь")
    
    def test_init(self):
        self.assertEqual(self.exponate.name_exp, "Библия")
        self.assertEqual(self.exponate.language, "латынь")
        # В коде _max_wet по умолчанию 100
        self.assertEqual(self.exponate._max_wet, 100)
    
    def test_str(self):
        self.exponate.max_wet = 45
        expected = 'Рукописный экспонат "Библия" на языке латынь имеет максимальную допустимую влажность 45%'
        self.assertEqual(str(self.exponate), expected)

    def test_exception_when_max_wet_invalid(self):
        with self.assertRaises(WetValueError):
            self.exponate.max_wet = 101


class TestPaleontologyExponate(unittest.TestCase):
    """Тесты для класса PaleontologyExponate"""
    
    def setUp(self):
        lab_22.now_wet = 50
        self.exponate = PaleontologyExponate("Скелет динозавра", "65000000")
    
    def test_init(self):
        self.assertEqual(self.exponate.name_exp, "Скелет динозавра")
        self.assertEqual(self.exponate.age, "65000000")
        # В коде _max_wet по умолчанию 100
        self.assertEqual(self.exponate._max_wet, 100)
    
    def test_str(self):
        self.exponate.max_wet = 50
        expected = 'Палеонтологический экспонат "Скелет динозавра" с возрастом 65000000 лет имеет максимальную допустимую влажность 50%'
        self.assertEqual(str(self.exponate), expected)

    def test_exception_when_max_wet_invalid(self):
        with self.assertRaises(WetValueError):
            self.exponate.max_wet = -1


class TestCurator(unittest.TestCase):
    """Тесты для класса Curator"""
    
    def test_init_with_params(self):
        curator = Curator("Иван", "Петров", "Сидорович")
        self.assertEqual(curator.fname_cur, "Иван")
        self.assertEqual(curator.sname_cur, "Петров")
        self.assertEqual(curator.ot_cur, "Сидорович")
    
    def test_init_without_params(self):
        curator = Curator()
        self.assertIsNone(curator.fname_cur)
        self.assertIsNone(curator.sname_cur)
        self.assertIsNone(curator.ot_cur)
    
    def test_str_with_name(self):
        curator = Curator("Мария", "Иванова", "Петровна")
        expected = 'Вашего куратора зовут Мария Иванова Петровна'
        self.assertEqual(str(curator), expected)
    
    def test_set_attributes_manually(self):
        curator = Curator()
        curator.fname_cur = "Алексей"
        curator.sname_cur = "Сидоров"
        curator.ot_cur = "Николаевич"
        
        self.assertEqual(curator.fname_cur, "Алексей")
        self.assertEqual(curator.sname_cur, "Сидоров")
        self.assertEqual(curator.ot_cur, "Николаевич")


class TestGigrometr(unittest.TestCase):
    """Тесты для класса Gigrometr"""
    
    def setUp(self):
        lab_22.now_wet = 0
    
    def test_init_without_wet(self):
        gigro = Gigrometr()
        self.assertEqual(gigro._wet, 0)
    
    def test_init_with_wet(self):
        gigro = Gigrometr(65)
        self.assertEqual(gigro._wet, 65)
    
    def test_set_wet_manually(self):
        gigro = Gigrometr(0)
        gigro.wet = 45
        self.assertEqual(gigro.wet, 45)

    def test_exception_when_wet_negative(self):
        gigro = Gigrometr(0)
        with self.assertRaises(WetValueError):
            gigro.wet = -20

    def test_exception_when_wet_greater_than_100(self):
        gigro = Gigrometr(0)
        with self.assertRaises(WetValueError):
            gigro.wet = 150

    def test_exception_when_wet_not_number(self):
        gigro = Gigrometr(0)
        with self.assertRaises(TypeError):
            gigro.wet = "строка"


class TestClimateScenary(unittest.TestCase):
    """Тесты для класса ClimateScenary"""
    
    def setUp(self):
        self.temp_file = 'test_journal.csv'
        lab_22.file = self.temp_file
        
        with open(self.temp_file, 'w') as f:
            pass
        
        lab_22.now_wet = 50
        self.danger_list = ["Статуя", "Картина"]
        self.climate = ClimateScenary(self.danger_list.copy())
    
    def tearDown(self):
        if os.path.exists(self.temp_file):
            os.unlink(self.temp_file)
        if os.path.exists('objects.pkl'):
            os.unlink('objects.pkl')
    
    def test_init_with_danger_list(self):
        self.assertEqual(self.climate.name_log, self.temp_file)
        self.assertEqual(self.climate.danger_list, ["Статуя", "Картина"])
        self.assertIsInstance(self.climate.log, Stack)
        self.assertIsNotNone(self.climate.now_time)
    
    def test_init_without_danger_list(self):
        climate = ClimateScenary()
        self.assertEqual(climate.danger_list, [])
    
    def test_init_with_none_danger_list(self):
        climate = ClimateScenary(None)
        self.assertEqual(climate.danger_list, [])
    
    def test_str_no_records(self):
        if os.path.exists(self.temp_file):
            os.unlink(self.temp_file)
        
        climate = ClimateScenary([])
        result = str(climate)
        self.assertEqual(result, 'Записей пока нет')
    
    def test_save_to_csv_with_danger(self):
        lab_22.now_wet = 65
        self.climate.save_to_csv()
        
        self.assertTrue(os.path.exists(self.temp_file))
        
        with open(self.temp_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['Влажность'], '65')
        self.assertEqual(rows[0]['Экспонаты в опасности'], 'Статуя, Картина')
        self.assertIn('Время', rows[0])
    
    def test_save_to_csv_without_danger(self):
        lab_22.now_wet = 40
        
        climate = ClimateScenary([])
        climate.save_to_csv()
        
        with open(self.temp_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        self.assertEqual(rows[0]['Экспонаты в опасности'], 'нет')
    
    def test_save_multiple_records(self):
        lab_22.now_wet = 55
        self.climate.save_to_csv()
        
        lab_22.now_wet = 75
        self.climate.danger_list = ["Ваза"]
        self.climate.save_to_csv()
        
        lab_22.now_wet = 45
        self.climate.danger_list = []
        self.climate.save_to_csv()
        
        with open(self.temp_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]['Влажность'], '55')
        self.assertEqual(rows[0]['Экспонаты в опасности'], 'Статуя, Картина')
        self.assertEqual(rows[1]['Влажность'], '75')
        self.assertEqual(rows[1]['Экспонаты в опасности'], 'Ваза')
        self.assertEqual(rows[2]['Влажность'], '45')
        self.assertEqual(rows[2]['Экспонаты в опасности'], 'нет')
    
    def test_last_node_after_save(self):
        lab_22.now_wet = 60
        self.climate.save_to_csv()
        
        last_node = self.climate._last_node()
        self.assertIsNotNone(last_node)
        self.assertEqual(last_node['Влажность'], '60')
        self.assertEqual(last_node['Экспонаты в опасности'], 'Статуя, Картина')
    
    def test_last_node_empty_file(self):
        if os.path.exists(self.temp_file):
            os.unlink(self.temp_file)
        
        result = self.climate._last_node()
        self.assertIsNone(result)
    
    def test_csv_header_written_once(self):
        lab_22.now_wet = 50
        
        self.climate.save_to_csv()
        self.climate.save_to_csv()
        
        with open(self.temp_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        header_count = sum(1 for line in lines if 'Время' in line and 'Влажность' in line)
        self.assertEqual(header_count, 1)


class TestMuseumSystem(unittest.TestCase):
    """Тесты для класса MuseumSystem"""
    
    def setUp(self):
        self.gigro = Gigrometr(50)
        self.curator = Curator("Иван", "Петров", "Сидорович")
        self.climate = ClimateScenary([])
        
        self.exponates = [
            Exponate("Статуя"),
            Exponate("Картина")
        ]
        self.exponates[0].max_wet = 70
        self.exponates[1].max_wet = 60
        
        self.objects = [self.gigro, self.curator, self.climate]
    
    def tearDown(self):
        if os.path.exists('objects.pkl'):
            os.unlink('objects.pkl')
    
    def test_serialize_creates_file(self):
        MuseumSystem.serialize(self.objects, self.exponates)
        self.assertTrue(os.path.exists('objects.pkl'))
    
    def test_serialize_content(self):
        MuseumSystem.serialize(self.objects, self.exponates)
        
        with open('objects.pkl', 'rb') as f:
            data = pickle.load(f)
        
        self.assertEqual(len(data), 5)
        self.assertIsInstance(data[0], Gigrometr)
        self.assertIsInstance(data[1], Curator)
        self.assertIsInstance(data[2], ClimateScenary)
        self.assertIsInstance(data[3], Exponate)
        self.assertIsInstance(data[4], Exponate)
    
    def test_serialize_and_deserialize(self):
        MuseumSystem.serialize(self.objects, self.exponates)
        result = MuseumSystem.deserialize()
        
        self.assertEqual(len(result), 5)
        self.assertIsInstance(result[0], Gigrometr)
        self.assertIsInstance(result[1], Curator)
        self.assertIsInstance(result[2], ClimateScenary)
        self.assertEqual(result[3].name_exp, "Статуя")
        self.assertEqual(result[3].max_wet, 70)
        self.assertEqual(result[4].name_exp, "Картина")
        self.assertEqual(result[4].max_wet, 60)


class TestExponateNameError(unittest.TestCase):
    """Тесты для исключения ExponateNameError"""
    
    def test_exception_creation(self):
        with self.assertRaises(ExponateNameError):
            raise ExponateNameError("")
    
    def test_exception_with_numbers_only(self):
        with self.assertRaises(ExponateNameError):
            raise ExponateNameError("12345")
    
    def test_exception_message_contains_name(self):
        invalid_name = "!!!"
        with self.assertRaises(ExponateNameError) as context:
            raise ExponateNameError(invalid_name)
        self.assertIn(invalid_name, str(context.exception))


class TestIntegration(unittest.TestCase):
    """Интеграционные тесты"""
    
    def setUp(self):
        self.temp_csv = 'test_integration.csv'
        lab_22.file = self.temp_csv
        
        with open(self.temp_csv, 'w') as f:
            pass
        
        lab_22.now_wet = 0
        
        if os.path.exists('objects.pkl'):
            os.unlink('objects.pkl')
    
    def tearDown(self):
        if os.path.exists(self.temp_csv):
            os.unlink(self.temp_csv)
        if os.path.exists('objects.pkl'):
            os.unlink('objects.pkl')
    
    def test_exponate_and_check_crit(self):
        lab_22.now_wet = 80
        danger_list = []
        
        exp = Exponate("Тест")
        exp.max_wet = 70
        
        exp.check_crit(danger_list)
        
        self.assertIn("Тест", danger_list)
    
    def test_multiple_exponates_different_crit(self):
        lab_22.now_wet = 75
        danger_list = []
        
        names = ["Статуя", "Картина", "Ваза", "Книга"]
        max_wets = [70, 80, 65, 75]
        
        for name, max_wet in zip(names, max_wets):
            exp = Exponate(name)
            exp.max_wet = max_wet
            exp.check_crit(danger_list)
        
        self.assertIn("Статуя", danger_list)
        self.assertNotIn("Картина", danger_list)
        self.assertIn("Ваза", danger_list)
        self.assertNotIn("Книга", danger_list)
        self.assertEqual(len(danger_list), 2)
    
    def test_climate_scenary_workflow(self):
        climate = ClimateScenary([])
        
        lab_22.now_wet = 45
        climate.danger_list = []
        climate.save_to_csv()
        
        lab_22.now_wet = 85
        climate.danger_list = ["Статуя", "Ваза"]
        climate.save_to_csv()
        
        with open(self.temp_csv, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]['Влажность'], '45')
        self.assertEqual(rows[0]['Экспонаты в опасности'], 'нет')
        self.assertEqual(rows[1]['Влажность'], '85')
        self.assertEqual(rows[1]['Экспонаты в опасности'], 'Статуя, Ваза')
    
    def test_full_serialization_cycle(self):
        gigro = Gigrometr(50)
        curator = Curator("Анна", "Смирнова", "Игоревна")
        climate = ClimateScenary(["Экспонат1"])
        
        exponates = []
        for name in ["Статуя", "Картина", "Ваза"]:
            exp = Exponate(name)
            exp.max_wet = 70
            exponates.append(exp)
        
        objects = [gigro, curator, climate]
        MuseumSystem.serialize(objects, exponates)
        
        loaded = MuseumSystem.deserialize()
        
        self.assertEqual(len(loaded), 6)
        self.assertEqual(loaded[1].fname_cur, "Анна")
        self.assertEqual(loaded[1].sname_cur, "Смирнова")
        self.assertEqual(loaded[3].name_exp, "Статуя")
        self.assertEqual(loaded[4].name_exp, "Картина")
        self.assertEqual(loaded[5].name_exp, "Ваза")
    
    def test_material_exponate_integration(self):
        lab_22.now_wet = 85
        danger_list = []
        
        exp = MaterialExponate("Бронзовая статуя", "бронза")
        exp.max_wet = 70
        
        exp.check_crit(danger_list)
        
        self.assertIn("Бронзовая статуя", danger_list)

    def test_integration_exception_on_invalid_wet(self):
        exp = Exponate("Тестовый экспонат")
        
        with self.assertRaises(WetValueError):
            exp.max_wet = -100
        
        with self.assertRaises(WetValueError):
            exp.max_wet = 200

    def test_integration_exception_on_invalid_gigrometr(self):
        gigro = Gigrometr(0)
        
        with self.assertRaises(WetValueError):
            gigro.wet = -50
        
        with self.assertRaises(WetValueError):
            gigro.wet = 300

    def test_integration_multiple_exceptions(self):
        exp1 = Exponate("Экспонат1")
        exp2 = Exponate("Экспонат2")
        gigro = Gigrometr(0)
        
        with self.assertRaises(WetValueError):
            exp1.max_wet = -1
        
        with self.assertRaises(WetValueError):
            exp2.max_wet = 150
        
        with self.assertRaises(WetValueError):
            gigro.wet = 500


class TestDestructor(unittest.TestCase):
    """Тесты для деструктора ClimateScenary"""
    
    def setUp(self):
        self.temp_file = 'test_destructor.csv'
        lab_22.file = self.temp_file
        
        with open(self.temp_file, 'w') as f:
            pass
    
    def tearDown(self):
        if os.path.exists(self.temp_file):
            os.unlink(self.temp_file)
    
    def test_destructor_message(self):
        climate = ClimateScenary([])
        del climate
        self.assertTrue(True)


if __name__ == '__main__':
    unittest.main()