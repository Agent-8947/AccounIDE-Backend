# AccounIDE Backend

AccounIDE — це автономна ШІ-система для бухгалтерів, яка об'єднує автоматизацію первинки, управління подвійним записом (через Beancount) та інструменти ШІ-агентів (через MCP).

## 🏗 Архітектура Системи

Бекенд складається з мікросервісів, які взаємодіють між собою:

1. **Orchestrator (`/orchestrator`)**
   - Головний API-шлюз (FastAPI), працює на порту `8000`.
   - Приймає задачі та маршрутизує їх (dispatch_task) для подальшої обробки графовими агентами.

2. **Proposal Engine (`/proposal_engine`)**
   - Сервіс для генерації бухгалтерських проводок (FastAPI), працює на порту `8001`.
   - Оцінює впевненість ШІ, формує "пропозиції" проводок (proposals) та зберігає їх у базу чи тимчасовий ledger для підтвердження людиною.

3. **MCP Server (`/mcp`)**
   - Сервер Model Context Protocol на базі `FastMCP`.
   - Надає агентам інструменти для створення первинних документів (`generate_document`), подання проводок (`submit_proposal`), отримання черги (`get_pending_proposals`) та їх затвердження (`approve_proposal`).

4. **Ledger (`/ledger`)**
   - Текстова база даних бухгалтерського обліку у форматі `Beancount`.
   - `main.beancount` — затверджені транзакції.
   - `pending.beancount` — тимчасові транзакції (пропозиції ШІ).

5. **Documents (`/documents`)**
   - Система генерації HTML-документів.
   - `/templates` — шаблони актів та накладних.
   - `/generated` — згенеровані готові документи (ігноруються git).

6. **Integrations (`/integrations`)**
   - Набір скриптів для зовнішньої інтеграції (імпорт банківських виписок, сповіщення в Telegram, оновлення податкових довідників).

7. **Database (`/db`)**
   - Cypher та SQL скрипти (`schema.sql`, `kg_init.cypher`) для графової БД знань та реляційного збереження метаданих.

## 🚀 Технологічний Стек

- **Мова:** Python 3.13
- **Web фреймворк:** FastAPI (uvicorn)
- **Облік (Ledger):** Beancount (Plain Text Accounting)
- **Інтерфейс обліку:** Fava (через Docker Compose)
- **Агентська інтеграція:** FastMCP

## 🛠 Запуск Системи

Для запуску системи необхідно стартувати веб-сервіси та бухгалтерський інтерфейс.

### 1. Запуск Fava (Web UI для Beancount)
```bash
docker-compose up -d
```
Fava буде доступна за адресою: `http://localhost:5000`

### 2. Запуск Orchestrator
```bash
cd orchestrator
pip install -r requirements.txt
python main.py
```
Доступно на `http://localhost:8000`

### 3. Запуск Proposal Engine
```bash
cd proposal_engine
pip install -r requirements.txt
python main.py
```
Доступно на `http://localhost:8001`

### 4. Запуск MCP Сервера
Використовується для підключення Claude / Cursor або Antigravity IDE.
```bash
cd mcp
python server.py
```

## 🔐 Налаштування (Environment)
Створіть файл `.env` в корені проекту для налаштування секретів (API ключі для Telegram, банківських інтеграцій). Файл `.env` виключений з репозиторію через `.gitignore`.
