# IMDb Actors Parser and PostgreSQL Loader 🎬

![Python](https://img.shields.io/badge/Python-3.9-blue)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-12-green)
![JSON](https://img.shields.io/badge/JSON-Data-yellow)
![Parsing](https://img.shields.io/badge/Parsing-Actors-lightblue)

---

## 📌 О проекте

**IMDb Actors Parser and PostgreSQL Loader** — скрипт на Python для парсинга текстового файла со списком актеров и их ролей (например, из IMDb), преобразования этих данных в структурированный JSON и загрузки их в базу данных PostgreSQL.

- Парсинг ролей с разбивкой по фильмам, сериалам, годам, типам материала и персонажам  
- Хранение всех данных в JSON для удобного анализа  
- Загрузка данных в PostgreSQL для дальнейшей работы с актёрами и их ролями  

---

## ⚡ Основные возможности

- ✅ Парсинг файла `actors.list.txt`  
- ✅ Создание структурированного JSON с полями: `title`, `year`, `material_types`, `series_name`, `season_episode`, `as_character`, `character_name`, `credit`  
- ✅ Загрузка JSON в базу данных PostgreSQL  
- ✅ Фильтрация только непустых значений  
- ✅ Совместимость с текстовыми файлами в формате IMDb  

---

## 🛠 Технологии

| Backend      | База данных           | Работа с данными | Парсинг |
|-------------|--------------------|----------------|---------|
| Python 3.9  | PostgreSQL 12       | JSON           | Regex   |
| psycopg2    | JSONB               |                |         |
| re          |                    |                |         |

---

Клонируй репозиторий:

```bash
git clone https://github.com/suxds-repo/imdb_parser.git
cd imdb_parser
```
