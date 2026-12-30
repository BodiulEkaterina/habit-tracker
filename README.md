# Habit Tracker

Веб-приложение для отслеживания ежедневных привычек с авторизацией, отметками выполнения и статистикой за неделю.

## 📋 О проекте

Позволяет пользователю зарегистрироваться, создавать привычки, отмечать их выполнение по дням и видеть прогресс за последние 7 дней. Данные хранятся в SQLite, доступ к привычкам — только после входа, каждый пользователь видит только свои записи.

## 🛠 Стек

- Python 3.11
- Flask 3.0
- SQLite
- Werkzeug (хеширование паролей)
- HTML / CSS / JavaScript

## 🎥 Демо

![Демо приложения](screenshots/demo.gif)

## 🗄 Схема БД

```mermaid
erDiagram
    USERS ||--o{ HABITS : has
    HABITS ||--o{ HABIT_LOGS : has

    USERS {
        int id PK
        string username
        string password_hash
        string created_at
    }
    HABITS {
        int id PK
        int user_id FK
        string name
        string created_at
    }
    HABIT_LOGS {
        int id PK
        int habit_id FK
        string date
    }
```
## 🚀 Запуск локально

```bash
git clone https://github.com/BodiulEkaterina/habit-tracker.git
cd habit-tracker
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
