# Інформаційна система моніторингу екологічного стану річок Західного регіону

## Опис
Веб-застосунок для моніторингу якості поверхневих вод річок Дністер та Західний Буг.  
Реалізований на Flask з підключенням до MySQL та інтерактивними картами і графіками.

## Функціонал
- 🗺 Інтерактивна GIS-карта з фільтрами по річках і роках
- 📊 Графіки динаміки показників (лінійний, стовпчиковий, кругова діаграма)
- 📋 Таблиця вимірювань з підсвічуванням перевищень норм ГДК
- 📩 Форма зворотного зв'язку з записом в БД
- 🌊 Фільтрація аналітики окремо по Дністру / Західному Бугу

## Структура проекту
```
project/
├── app.py              — запуск додатку
├── config.py           — налаштування БД
├── db.py               — підключення до MySQL
├── analysis.py         — нормативи ГДК та функції аналізу
├── requirements.txt    — залежності
├── backup.sql          — дамп бази даних
└── routes/
    ├── home.py         — головна сторінка /
    ├── map_view.py     — карта /map
    ├── graph.py        — аналітика /graph
    └── feedback.py     — зворотній зв'язок /feedback
```

## Встановлення та запуск

### 1. Клонувати / розпакувати проект
```bash
cd project
```

### 2. Створити віртуальне середовище
```bash
python3 -m venv venv
source venv/bin/activate        # Mac / Linux
venv\Scripts\activate           # Windows
```

### 3. Встановити залежності
```bash
pip install -r requirements.txt
```

### 4. Налаштувати базу даних

#### 4.1. Створити базу даних у MySQL
```bash
mysql -u root -p
```
```sql
CREATE DATABASE eco_monitoring CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
EXIT;
```

#### 4.2. Імпортувати дані з дампу
```bash
# Mac / Linux
mysql -u root -p eco_monitoring < backup.sql

# Windows
mysql -u root -p eco_monitoring < backup.sql
```

#### 4.3. Налаштувати підключення в config.py
```python
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "ВАШ_ПАРОЛЬ",    # пароль від MySQL
    "database": "eco_monitoring", # назва бази даних
    "charset": "utf8mb4",
}
```

### 5. Запустити
```bash
python3 app.py
```
Відкрити у браузері: [http://localhost:5001](http://localhost:5001)

## Структура бази даних

### Таблиця `water_data`
Зберігає гідрохімічні вимірювання по моніторингових точках:

| Поле | Тип | Опис |
|---|---|---|
| id | INT | Унікальний ідентифікатор |
| name | VARCHAR(500) | Назва моніторингової точки |
| year | INT | Рік вимірювань |
| lat | DECIMAL(10,6) | Широта |
| lon | DECIMAL(10,6) | Довгота |
| azot | DECIMAL(10,4) | Азот загальний (мг/л) |
| kisen | DECIMAL(10,4) | Розчинений кисень / БСК₅ (мг/л) |
| sulfat | DECIMAL(10,4) | Сульфати (мг/л) |
| hlorid | DECIMAL(10,4) | Хлориди (мг/л) |
| amoniy | DECIMAL(10,4) | Амоній (мг/л) |
| nitrat | DECIMAL(10,4) | Нітрати (мг/л) |
| nitrit | DECIMAL(10,4) | Нітрити (мг/л) |
| fosfat | DECIMAL(10,4) | Фосфати (мг/л) |

### Таблиця `feedback`
Зберігає повідомлення від користувачів:

| Поле | Тип | Опис |
|---|---|---|
| id | INT | Унікальний ідентифікатор |
| name | VARCHAR(255) | Ім'я відправника |
| phone | VARCHAR(50) | Номер телефону |
| message | TEXT | Текст повідомлення |
| created_at | TIMESTAMP | Дата та час надсилання |

## Нормативи ГДК
| Показник | Формула | Норма |
|---|---|---|
| Азот загальний | N | ≤ 2.0 мг/л |
| БСК₅ | БСК₅ | ≤ 6.0 мг/л |
| Сульфати | SO₄²⁻ | ≤ 500 мг/л |
| Хлориди | Cl⁻ | ≤ 350 мг/л |
| Амоній | NH₄⁺ | ≤ 2.0 мг/л |
| Нітрати | NO₃⁻ | ≤ 45 мг/л |
| Нітрити | NO₂⁻ | ≤ 3.3 мг/л |
| Фосфати | PO₄³⁻ | ≤ 3.5 мг/л |

## Типові проблеми

| Проблема | Рішення |
|---|---|
| `ModuleNotFoundError` | Активуйте venv та запустіть `pip install -r requirements.txt` |
| `Access denied for user` | Перевірте пароль та назву БД у `config.py` |
| `Unknown database` | Створіть БД та імпортуйте `backup.sql` |
| `Port 5001 is in use` | Виконайте `kill $(lsof -ti:5001)` або змініть порт в `app.py` |

## Посилання
- **GitHub:** https://github.com/markiyaan/water-monitor
- **Публічний URL:** https://water-monitor-production.up.railway.app
