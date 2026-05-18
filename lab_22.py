# Контроль влажности в музеях. 
# Предметная область: Сохранение культурного наследия.
# Функционал: Мониторинг влажности для каждого экспоната (у каждого свои требования), 
# запись истории климата в журнал, оповещение куратора о критических рисках. 
# Возможные сущности: Гигрометр, Экспонат, Климатический сценарий, Куратор

# Задания:
# • создайте документацию как для самих разработанных классов, так и для их методов, 
# согласно варианта индивидуального задания;
# • используйте перегрузку арифметических операций (+, -, *, /) в своих классах;
# • протестируйте корректность выполнения перегруженных операций с помощью 
# unittest. 

from datetime import datetime
import csv
import pickle
import os


file = 'journal.csv'
fio_curator = []
now_wet = 0
_time = None


def _date_now():
    '''
    Функция возвращает сегодняшнюю дату и время в глобальную переменную _time
    '''
    global _time
    now = datetime.now()
    month = ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля',
             'августа', 'сентября', 'октября', 'ноября', 'декабря']
    _time = f'{now.day} {month[now.month - 1]} {now.year} {now.hour}:{now.minute}'
    return _time


def main():
    global now_wet

    def check(Exponate):
        Exponate.question_about_max_wet()

    def inp_inf(Exponate):
        Exponate.input_info()

    def remove_exponate(list_exponates):
        '''
        Функция для удаления экспоната
        '''
        if len(list_exponates) > 0:
            name = input('Введите название экспоната: ')
            for i in range(len(list_exponates)):
                if list_exponates[i].name_exp.lower() == name.lower():
                    list_exponates.pop(i)  # Удаляем элемент из существующего списка
                    print(f'Экспонат "{name}" удален')
                    return
                print(f'Экспонат "{name}" не найден')
        else:
            print('Список пуст')

    def add_exponate(list_exponates):
        '''
        Функция для добавления экспоната
        '''
        types_exp = {'1': MaterialExponate,
                     '2': ArtExponate,
                     '3': WrittenExponate,
                     '4': PaleontologyExponate}
        type_exp = input(
            '\nВыберите вид экспоната\n1 - материальный(созданный людьми) экспонат\n2 - рисованный экспонат\n3 - рукописный экспонат\n4 - палеонтологический экспонат\nВаш ответ(введите цифру): ')
        name = input('Введите название экспоната: ')
        if name == '' or not any(char.isalpha() for char in name):
            raise ExponateNameError(name)
        new_exponate = types_exp[type_exp](name)
        inp_inf(new_exponate)
        check(new_exponate)
        list_exponates.append(new_exponate)

    def output_info(list_exponates):
        '''
        Функция для вывода более подробной информации об экспонатах
        '''
        for i in list_exponates:
            print(i)

    if not os.path.exists('objects.pkl'):
        
        # Если файла ещё нет, значит программа работает впервые(обрабатываем первый запуск кода)
        
        exponates_in_danger = []
        exponates = []
        cur = Curator()
        gigro = Gigrometr()
        climate = ClimateScenary(exponates_in_danger)
        cur.question_about_fio_cur()
        
        # Статуя, книга и ракушка созданы для примера
        
        coin = MaterialExponate('монетка')
        ancient_book = WrittenExponate('древняя книга')
        art = ArtExponate('Мона Лиза')
        ancient_shell = PaleontologyExponate('древняя ракушка')
        exponates.append(coin)
        exponates.append(ancient_book)
        exponates.append(ancient_shell)
        exponates.append(art)
        
        # У каждого нового экспоната узнаём максимальную влажность и проверяем на критическую
        
        for i in exponates:
            i.question_about_max_wet()
        
        current_wet = gigro.check_wet()
        sum_exponates = Exponate('тестовый экспонат', 100)
        for i in exponates:
            sum_exponates._max_wet = sum_exponates + i
        if current_wet > sum_exponates._max_wet:
            print('Есть экспонаты в опасности! Уведомите куратора!')
            for n in exponates:
                n.check_crit(exponates_in_danger)
        
        
        # Выводим информацию о кураторе, записываем статистику в файл csv и сериализируем

        climate.danger_list = exponates_in_danger
        print(cur)
        objects = [gigro, cur, climate]
        climate.get_transaction()
        climate.save_to_csv()
        MuseumSystem.serialize(objects, exponates)
    else:
        
        # Файл существует, а значит объекты заново создавать не нужно, десериализируем
        
        objects = MuseumSystem.deserialize()
        gigro, cur, climate, exponates = objects[0], objects[1], objects[2], objects[3:]
        exponates_in_danger = []
        climate.now_time = _date_now()
        actions = {
            '1': remove_exponate,
            '2': add_exponate,
            '3': output_info,
            '0': None
        }
        if len(exponates) == 0:
            print('Экспонатов пока нет')
        else:
            print('Экспонаты в музее:')
            for i in exponates:
                print(f'{i.name_exp}, максимальная влажность - {i.max_wet}%')
        answer = input(
            f'Выберите действие из перечня:\n1 - удалить экспонат\n2 - добавить экспонат\n3 - вывести более подробную информацию\n4 - вывести последнюю запись в журнале\n0 - далее\nВаш ответ: ')
        while answer != '0':
            if answer in actions.keys():
                try:
                    actions[answer](exponates)
                except:
                    print('Что-то пошло не так. Давайте начнём заново')
                    answer = input(
                        f'Выберите действие из перечня:\n1 - удалить экспонат\n2 - добавить экспонат\n0 - далее\nВаш ответ: ')
                else:
                    answer = input(
                        f'\nДействие выполнено успешно. Выберите действие из перечня:\n1 - удалить экспонат\n2 - добавить экспонат\n3 - вывести более подробную информацию\n4 - вывести последнюю запись в журнале\n0 - далее\nВаш ответ: ')
            elif answer == '4':
                print(climate)
                answer = input(f'\nДействие выполнено успешно. Выберите действие из перечня:\n1 - удалить экспонат\n2 - добавить экспонат\n3 - вывести более подробную информацию\n4 - вывести последнюю запись в журнале\n0 - далее\nВаш ответ: ')
            else:
                answer = input(f'Введено некорректное значение. Повторите: ')
        new_answer = input('Нужно ли выводить ФИО куратора?(Y/N) ')
        if new_answer.lower() == 'y':
            print(cur)
        current_wet = gigro.check_wet()
        sum_exponates = Exponate('тестовый экспонат', 100)
        for i in exponates:
            sum_exponates._max_wet = sum_exponates + i
        if current_wet > sum_exponates._max_wet:
            print('Есть экспонаты в опасности! Уведомите куратора!')
            for n in exponates:
                n.check_crit(exponates_in_danger)
        climate.danger_list = exponates_in_danger
        new_answer = input('Нужно ли выводить все записи ранее(транзакции)?(Y/N) ')
        if new_answer.lower() == 'y':
            climate.get_transaction()
        objects = [gigro, cur, climate]
        climate.save_to_csv()
        MuseumSystem.serialize(objects, exponates)


class Gigrometr:
    '''
    Гигрометр необходим для измерения влажности в помещении(музее). 
    Обладает атрибутом влажность(_wet) и методом проверить влажность(check_wet)
    '''
    def __init__(self, wet = 0):
        self._wet = wet

    def check_wet(self):
        '''
        Ввод влажности в атрибут wet
        '''
        global now_wet
        try:
            now_wet = int(input('Проверьте влажность на гигрометре и введите текущую влажность: '))
            self.wet = now_wet
            return now_wet
        except ValueError:  # ошибка преобразования в int
            print('Введены некорректные данные (не число). Попробуем снова!')
            return self.check_wet()
        except WetValueError as e: # ошибка в вводе(от 0 до 100)
            print(f'{e.message}. Попробуем снова!')
            return self.check_wet()

    @property #геттер
    def wet(self):
        return self._wet

    @wet.setter #сеттер
    def wet(self, value):
        '''
        Метод необходим для корректного ввода влажности
        '''
        if not isinstance(value, int):
            raise TypeError('Влажность может быть только числом')
        elif not(0 <= value and value < 100):
            raise WetValueError(value)
        self._wet = value


class Stack:
    '''
    Динамическая структура данных - стек. Необходим для получения последней записи в журнале.
    '''
    def __init__(self):
        self.items = []

    def push(self, item):
        self.items.append(item)

    def pop(self):
        if len(self.items) > 0:
            return self.items.pop()
        return None

    def top(self):
        if len(self.items) > 0:
            return self.items[-1]
        return None


class ClimateScenary:
    '''
    Климатический сценарий необходим для сохранения и получения данных о влажности и экспонатах.
    Обладает атрибутами "дата и время в данный момент (now_time)", "название журнала(name_log)",
    "журнал"(log - стек), "список экспонатов в опасности"(danger_list),
    методами "сохранить в журнале(save_to_csv)", "получить все записи(транзакции)(get_transaction)",
    а также перегрузкой методов str и del.
    '''
    def __init__(self, danger_list=None):
        global file
        self.now_time = _date_now()
        self.name_log = file
        self.log = Stack()
        self.danger_list = danger_list if danger_list is not None else []

    def __str__(self):
        '''
        Выводит последнюю запись в журнале
        '''
        last_node = self._last_node()
        if last_node is not None:
            info = last_node.get('Экспонаты в опасности', '')
            if info != 'нет':
                output = f"Последняя запись в журнале:\n{last_node.get('Время', '')} влажность составляла {last_node.get('Влажность', '')}%, что критично для {last_node.get('Экспонаты в опасности', '')}"
            else:
                output = f"Последняя запись в журнале:\n{last_node.get('Время', '')} влажность составляла {last_node.get('Влажность', '')}%, экспонатов в опасности нет"
            return output
        return 'Записей пока нет'

    def _last_node(self):
        try:
            with open(self.name_log, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for i in reader:
                    self.log.push(i)
            return self.log.top()
        except:
            return None

    def save_to_csv(self):
        '''
        Сохраняет запись об экспонатах в опасности, влажности и экспонатах в опасности в журнале
        '''
        global now_wet
        if not self.danger_list:
            self.danger_list = ['нет']
        self._save_to_csv()

    def _save_to_csv(self):
        try:
            data = {
                'Время': self.now_time,
                'Влажность': now_wet,
                'Экспонаты в опасности': ', '.join(self.danger_list)
            }
            with open(self.name_log, 'a', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f,
                                        fieldnames=data.keys())  # Ключи словаря используются как названия колонок, в нашем случае - self.now_time
                if f.tell() == 0:
                    writer.writeheader()
                writer.writerow(data)
        except:
            return False

    def get_transaction(self):
        '''
        Метод необходим для получения транзакций
        '''
        if self.log.top() is None:
            self._last_node()

        while self.log.top() is not None:
            node = self.log.pop()
            info = node.get('Экспонаты в опасности', '')
            if info != 'нет':
                output = f"\n{node.get('Время', '')} влажность составляла {node.get('Влажность', '')}%, что критично для {node.get('Экспонаты в опасности', '')}"
            else:
                output = f"\n{node.get('Время', '')} влажность составляла {node.get('Влажность', '')}%, экспонатов в опасности нет"
            print(output)

    def __del__(self):
        print(f'Объект ClimateScenary удалён. Журнал: {self.name_log}')


class Curator:
    '''
    Класс для сохранения информации о кураторе.
    Обладает атрибутами: ФИО куратора(first name - fname_cur, second name - sname_cur, surname - ot_cur)
    а также методом "вопрос о ФИО куратора(question_about_fio_cur)"
    '''
    def __init__(self, f_cur=None, s_cur=None, o_cur=None):
        self.fname_cur = f_cur
        self.sname_cur = s_cur
        self.ot_cur = o_cur

    def __str__(self):
        return 'Вашего куратора зовут {0} {1} {2}'.format(self.fname_cur, self.sname_cur, self.ot_cur)

    def question_about_fio_cur(self):
        '''
        Вводим ФИО куратора
        '''
        try:
            self.fname_cur, self.sname_cur, self.ot_cur = input('Введите ФИО куратора: ').split()
        except:
            print('Неверный ввод данных. Повторим!')
            return self.question_about_fio_cur()

        global fio_curator
        fio_curator.append(self.fname_cur)
        fio_curator.append(self.sname_cur)
        fio_curator.append(self.ot_cur)
        return ' '.join(fio_curator)


class Exponate:
    '''
    Экспонат в музее.
    Обладает атрибутами: название экспоната(name_exp), максимальная влажность(_max_wet)
    а также методами "вопрос о максимальной влажности экспоната(question_about_max_wet)"
    и "проверить критическую влажность, т.е. влажность в данный момент превышает ли максимальную экспоната(check_crit)".
    Является родительским классом для следующих
    '''
    def __init__(self, name_exp, max_wet = 100):
        '''
        Экспонат с названием и максимальной влажностью
        '''
        self.name_exp = name_exp
        self._max_wet = max_wet

    def __str__(self):
        return 'Экспонат "{0}" имеет максимальную допустимую влажность {1}%'.format(self.name_exp, self.max_wet)
    
    def __add__(self, other_exponate):
        return min(self.max_wet, other_exponate.max_wet)

    @property  # геттер
    def max_wet(self):
        return self._max_wet

    @max_wet.setter  # сеттер
    def max_wet(self, value):
        if not isinstance(value, (int, float)):
            raise TypeError('Влажность может быть только числом')
        elif not (0 <= value and value < 100):
            raise WetValueError(value)
        self._max_wet = value

    def question_about_max_wet(self):
        '''
        Ввод максимальной допустимой влажности в атрибут max_wet
        '''
        try:
            value = int(
                input(f'Спросите у куратора, какова наибольшая влажность у экспоната "{self.name_exp}", и напишите: '))
            self.max_wet = value
        except:
            print('Данные введены некорректно. Повторим')
            self.question_about_max_wet()
        return self.max_wet

    def check_crit(self, danger_list):
        global now_wet
        # message = 'Влажность экспоната "{0}" в пределах нормы.'.format(self.name_exp)
        if now_wet > self.max_wet:
            danger_list.append(self.name_exp)
        #     message = 'Влажность экспоната "{0}" превысила норму! Нужно уведомить куратора'.format(self.name_exp)
        # print(message)


class MaterialExponate(Exponate):
    '''
    Экспонаты, созданные древними людьми(инструменты, посуда, и тд.).
    Дочерний класс от Exponate.
    Дополняется атрибутом материал(material) и изменяет метод check_crit(в основном вывод).
    Для полиморфизма добавлен метод input_info(в следующих он также добавлен)
    '''

    def __init__(self, name_exp, mat='железо'):
        super().__init__(name_exp)
        self.material = mat

    def __str__(self):
        return f'Материальный экспонат "{self.name_exp}" из материала {self.material} имеет максимальную допустимую влажность {self.max_wet}%'

    # def check_crit(self, danger_list):
    #     global now_wet
    #     message = 'Материальный экспонат "{0}" в норме.'.format(self.name_exp)
    #     if now_wet > self.max_wet:
    #         danger_list.append(self.name_exp)
    #         message = 'Влажность материального экспоната "{0}" превысила норму! Необходимо вмешательство'.format(
    #             self.name_exp)
    #     print(message)

    def input_info(self):
        try:
            self.material = input('Введите материал, из которого создан экспонат: ')
        except:
            print('Данные введены некорректно. Повторим')
            return self.input_info()
        return self.material


class ArtExponate(Exponate):
    '''
    Рисунки людей любой эпохи.
    Дочерний класс от Exponate.
    Дополняется атрибутом объект рисунка(art_object) и изменяет метод check_crit(в основном вывод).
    '''

    def __init__(self, name_exp, art='женщина'):
        super().__init__(name_exp)
        self.art_object = art

    def __str__(self):
        return f'Экспонат искусства "{self.name_exp}" с изображением "{self.art_object}" имеет максимальную допустимую влажность {self.max_wet}%'

    # def check_crit(self, danger_list):
    #     global now_wet
    #     message = 'Экспонат искусства "{0}" в норме.'.format(self.name_exp)
    #     if now_wet > self.max_wet:
    #         danger_list.append(self.name_exp)
    #         message = 'Влажность экспоната искусства "{0}" превысила норму! Нужно вмешательство реставратора!'.format(
    #             self.name_exp)
    #     print(message)

    def input_info(self):
        try:
            self.art_object = input('Введите то, что изображено на экспонате: ')
        except:
            print('Данные введены некорректно. Повторим')
            return self.input_info()
        return self.art_object


class WrittenExponate(Exponate):
    '''
    Рукописные экспонаты людей любой эпохи.
    Дочерний класс от Exponate.
    Дополняется атрибутом язык, на котором написан текст(language) и изменяет метод check_crit(в основном вывод).
    '''

    def __init__(self, name_exp, lang='русский'):
        super().__init__(name_exp)
        self.language = lang

    def __str__(self):
        return f'Рукописный экспонат "{self.name_exp}" на языке {self.language} имеет максимальную допустимую влажность {self.max_wet}%'

    # def check_crit(self, danger_list):
    #     global now_wet
    #     message = 'Влажность рукописного экспоната "{0}" в пределах нормы.'.format(self.name_exp)
    #     if now_wet > self.max_wet:
    #         danger_list.append(self.name_exp)
    #         message = 'Влажность рукописного экспоната "{0}" превысила норму! Нужно уведомить куратора'.format(
    #             self.name_exp)
    #     print(message)

    def input_info(self):
        try:
            self.language = input('Введите язык, на котором написан экспонат: ')
        except:
            print('Данные введены некорректно. Повторим')
            return self.input_info()
        return self.language


class PaleontologyExponate(Exponate):
    '''
    Палеонтологические экспонаты - кости, скелеты животных, динозавров.
    Дочерний класс от Exponate.
    Дополняется атрибутом возраст(age) и изменяет метод check_crit(в основном вывод).
    '''

    def __init__(self, name_exp, a='1000'):
        super().__init__(name_exp)
        self.age = a

    def __str__(self):
        return f'Палеонтологический экспонат "{self.name_exp}" с возрастом {self.age} лет имеет максимальную допустимую влажность {self.max_wet}%'

    # def check_crit(self, danger_list):
    #     global now_wet
    #     message = 'Влажность палеонтологического экспоната "{0}" в норме.'.format(self.name_exp)
    #     if now_wet > self.max_wet:
    #         danger_list.append(self.name_exp)
    #         message = 'Влажность палеонтологического экспоната "{0}" превысила норму! Нужно уведомить куратора'.format(
    #             self.name_exp)
    #     print(message)

    def input_info(self):
        try:
            self.age = input('Введите возраст экспоната: ')
        except:
            print('Данные введены некорректно. Повторим')
            return self.input_info()
        return self.age


class MuseumSystem:
    '''
    Класс для сериализации
    '''

    @staticmethod
    def serialize(objects, exponates):
        with open('objects.pkl', 'wb') as f:
            pickle.dump(objects + exponates, f)

    @staticmethod
    def deserialize():
        with open('objects.pkl', 'rb') as f:
            objects = pickle.load(f)
        return objects

class WetValueError(Exception):
    '''
    Исключение для влажности
    '''
    def __init__(self, value, message='Некорректное значение влажности'):
        self.message = f'{message}: {value}. Влажность должна быть в пределе от 0 до 100'
        super().__init__(self.message)

class ExponateNameError(Exception):
    '''
    Исключение для некорректного названия экспоната
    '''
    def __init__(self, name, message='Некорректное название экспоната'):
        self.message = f'{message}: "{name}". Название не может быть пустым или содержать только цифры'
        super().__init__(self.message)


if __name__ == '__main__':
    main()