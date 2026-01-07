import json
import re
import psycopg2

possible_values = ['V', 'TV', 'VG', 'archive footage', 'uncredited', 'voice']

def create_json():
    # Открываем файл для чтения
    with open('actors.list.txt', 'r', encoding='ISO 8859-1') as file:
        # Пропускаем первые две строки (заголовки)
        next(file)
        next(file)

        # Создаем список для хранения данных
        actors_data = []

        # Флаг для определения записи о роли или о новом актере
        is_role = False
        current_actor = {}

        # Обходим каждую строку в файле
        for line in file:
            # Если строка пустая (новый актер), добавляем текущего актера в список и обнуляем его
            if not line or line == '\n':
                if current_actor:
                    actors_data.append(current_actor)
                    current_actor = {}
                is_role = False
            else:
                # Если строка не пустая, разделяем данные по горизонтальной табуляции
                line = re.sub(r'[^\w\s(),.;:?!-<>{}()]', '0', line)
                clean_line = line.encode('ascii', 'ignore').decode('ascii')
                data = clean_line.split('\t')
                # Удаление пустых строк из списка data
                data = list(filter(lambda x: x != '', data))


                # Если это запись о роли
                if is_role:
                    # Проверяем, содержит ли название кавычки

                    # Получаем заголовок (title) из data[2] до года
                    title = data[0].split('(')[0].strip()

                    # Разбираем год роли
                    years = re.findall(r'\((\d{4}|\?\?\?\?)\)', line)
                    # Если есть найденные значения
                    if years:
                        # Берем первое найденное значение (может быть несколько, но в данном случае достаточно первого)
                        year = years[0]
                    else:
                        # Если не найдено, устанавливаем год как пустую строку
                        year = ''
                    # Проверяем, если год неизвестен, заменяем на пустую строку
                    year = year if year != '????' else ''

                    # Разбираем типы материала
                    parentheses_values = re.findall(r'\((.*?)\)', data[0])[1:]

                    # Инициализируем список material_types
                    material_types = []

                    # Проверяем каждое возможное значение
                    for value in possible_values:
                        if value in parentheses_values:
                            material_types.append(value)

                    # Разбираем название серии и номер сезона/серии
                    series_name = ""
                    season_episode = ""
                    # Ищем текст в фигурных скобках {}, если его нет, ищем в двойных фигурных скобках {}
                    series_info = re.search(r'\{(.*?)\}|\{{2}(.*?)\}{2}', data[0])
                    # Если найдено совпадение
                    if series_info:
                        # Получаем найденный текст
                        series_info = series_info.group(1) or series_info.group(2)
                        series_info = series_info.strip()
                        # Если найдено значение в двойных фигурных скобках, записываем его в название серии
                        if series_info.startswith('{{') and series_info.endswith('}}'):
                            series_name = series_info.strip('{}')
                        else:
                            # Разделяем текст на имя серии и номер сезона/серии
                            parts = series_info.split('(')
                            if len(parts) == 2:
                                series_name = parts[0].strip()
                                season_episode = parts[1].strip(')')
                            elif len(parts) == 1:
                                # Если есть только один элемент, проверяем, является ли он номером сезона/серии
                                if re.match(r'#\d+\.\d+', parts[0]):
                                    season_episode = parts[0].strip()
                                else:
                                    # Иначе считаем его именем серии
                                    series_name = parts[0].strip()

                    # Разбираем пояснение имени героя
                    as_character = ""
                    if '(' in data[0] and '{' not in data[0][:data[0].index('(')] and '}' not in data[0][data[0].index(')'):]:
                        as_character = data[0].split('(')[-1].split(')')[0]
                        if  as_character != year:
                            for value in possible_values:
                                if value == as_character:
                                    as_character = ''
                    # Разбираем имя героя
                    character_name = data[0].split('[')[-1].split(']')[0] if '[' in data[0] else ''
                    # Разбираем номер в титрах
                    credit = data[0].split('<')[-1].split('>')[0]  if '<' in data[0] else ''
                    # Создаем словарь для хранения данных о роли
                    role_data = {
                        'title': title,
                        'year': year,
                        'material_types': material_types,
                        'series_name': series_name,
                        'season_episode': season_episode,
                        'as_character': as_character,
                        'character_name': character_name,
                        'credit': credit
                    }
                    # Добавляем данные о роли в текущего актера
                    current_actor['roles'].append(role_data)

                else:
                    # Если это данные об актере, сохраняем фамилию и имя в одной переменной
                    name_parts = data[0].strip().split()
                    if len(name_parts) > 1:
                        # Если слов больше одного, первое слово - имя, остальные - фамилия
                        first_name = name_parts[0]
                        last_name = ' '.join(name_parts[1:])
                        current_actor['full_name'] = f"{first_name} {last_name}"
                    else:
                        # Если только одно слово, оно будет именем
                        current_actor['full_name'] = name_parts[0]

                    # Создаем список для хранения ролей актера
                    current_actor['roles'] = []

                    # Получаем заголовок (title) из data[2] до года
                    title = data[1].split('(')[0].strip()

                    # Разбираем год роли
                    years = re.findall(r'\((\d{4}|\?\?\?\?)\)', line)
                    # Если есть найденные значения
                    if years:
                        # Берем первое найденное значение (может быть несколько, но в данном случае достаточно первого)
                        year = years[0]
                    else:
                        # Если не найдено, устанавливаем год как пустую строку
                        year = ''
                    # Проверяем, если год неизвестен, заменяем на пустую строку
                    year = year if year != '????' else ''

                    # Разбираем типы материала
                    parentheses_values = re.findall(r'\((.*?)\)', data[1])[1:]

                    # Инициализируем список material_types
                    material_types = []

                    # Проверяем каждое возможное значение
                    for value in possible_values:
                        if value in parentheses_values:
                            material_types.append(value)
                    # Разбираем название серии и номер сезона/серии
                    series_name = ""
                    season_episode = ""
                    # Ищем текст в фигурных скобках {}, если его нет, ищем в двойных фигурных скобках {}
                    series_info = re.search(r'\{(.*?)\}|\{{2}(.*?)\}{2}', data[1])
                    # Если найдено совпадение
                    if series_info:
                        # Получаем найденный текст
                        series_info = series_info.group(1) or series_info.group(2)
                        series_info = series_info.strip()

                        # Если найдено значение в двойных фигурных скобках, записываем его в название серии
                        if series_info.startswith('{{') and series_info.endswith('}}'):
                            series_name = series_info.strip('{}')
                        else:
                            # Разделяем текст на имя серии и номер сезона/серии
                            parts = series_info.split('(')
                            if len(parts) == 2:
                                series_name = parts[0].strip()
                                season_episode = parts[1].strip(')')
                            elif len(parts) == 1:
                                # Если есть только один элемент, проверяем, является ли он номером сезона/серии
                                if re.match(r'#\d+\.\d+', parts[0]):
                                    season_episode = parts[0].strip()
                                else:
                                    # Иначе считаем его именем серии
                                    series_name = parts[0].strip()

                    # Разбираем пояснение имени героя
                    if '(' in data[1] and '{' not in data[1][:data[1].index('(')] and '}' not in data[1][data[1].index(')'):]:
                        as_character = data[0].split('(')[-1].split(')')[0]
                        if  as_character != year:
                            for value in possible_values:
                                if value == as_character:
                                    as_character = ''

                    # Разбираем имя героя
                    character_name = data[1].split('[')[-1].split(']')[0] if '[' in data[1] else ''

                    # Разбираем номер в титрах
                    credit = data[1].split('<')[-1].split('>')[0]  if '<' in data[1] else ''
                    # Добавляем первую роль актера
                    role_data = {
                        'title': title,
                        'year': year,
                        'material_types': material_types,
                        'series_name': series_name,
                        'season_episode': season_episode,
                        'as_character': as_character,
                        'character_name': character_name,
                        'credit': credit
                    }
                    current_actor['roles'].append(role_data)
                    is_role = True

        # Добавляем последнего актера в список
        if current_actor:
            actors_data.append(current_actor)

        # Сохраняем данные в JSON файл
    with open('actors_data.json', 'w', encoding='ISO 8859-1') as json_file:
        json.dump(actors_data, json_file, indent=4)


def load_to_db():
    # Чтение данных из JSON файла
    with open('actors_data.json', 'r', encoding='ISO 8859-1') as json_file:
        actors_data = json.load(json_file)

    # Подключение к базе данных
    conn = psycopg2.connect(
        dbname="dbname",
        user="user",
        password="password",
        host="localhost",
        port="5432",
        client_encoding='ISO 8859-1'
    )

    # Создание курсора для выполнения SQL запросов
    cur = conn.cursor()

    # Вставка данных из JSON в таблицу
    for actor in actors_data:
        actor_name = actor['full_name']
        roles = actor['roles']
        for role in roles:
            # Проверяем, есть ли хотя бы одно непустое значение в роли
            if any(value != '' for value in role.values()):
                # Создаем словарь только с непустыми значениями
                filtered_role = {key: value for key, value in role.items() if value != '' or (key == 'material_types' and value)}
                roles_json = json.dumps({'roles': [filtered_role]})
                cur.execute("""
                    INSERT INTO actors (ActorName, RolesName)
                    VALUES (%s, %s)
                """, (actor_name, roles_json))

    # Подтверждение транзакции
    conn.commit()

    # Закрытие курсора и соединения с базой данных
    cur.close()
    conn.close()


def main():
    #create_json()

    load_to_db()


if __name__=='__main__':
    main()
