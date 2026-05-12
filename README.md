# NR Plotly CSV Chart Tool — Render/GitHub project

Готовый минимальный проект для GitHub + Render.

## Что внутри

- `app.py` — Flask backend для Render.
- `templates/index.html` — исходная Plotly-страница с сохранённой графикой и логикой.
- `data/` — два CSV-файла, которые лежат в GitHub-репозитории.
- `requirements.txt`, `Procfile`, `render.yaml`, `runtime.txt` — файлы для деплоя на Render.

## Пароль для dropdown

Dropdown с дефолтными CSV активируется через пароль, который хранится не в коде, а в Render Environment Variables.

На Render добавьте переменные:

```text
DEFAULT_DATA_PASSWORD=your_password_here
SECRET_KEY=long_random_string_here
```

`SECRET_KEY` нужен для Flask session-cookie. Если используете Blueprint через `render.yaml`, Render может сгенерировать `SECRET_KEY` автоматически.

## Локальный запуск

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
set DEFAULT_DATA_PASSWORD=12345     # Windows CMD
# или PowerShell:
# $env:DEFAULT_DATA_PASSWORD="12345"
# macOS/Linux:
# export DEFAULT_DATA_PASSWORD=12345

python app.py
```

Откройте:

```text
http://127.0.0.1:5000
```

## Деплой на Render

1. Создайте новый GitHub repo.
2. Загрузите все файлы проекта в repo.
3. В Render нажмите **New → Web Service**.
4. Подключите repo.
5. Build command:

```bash
pip install -r requirements.txt
```

6. Start command:

```bash
gunicorn app:app
```

7. В Environment Variables добавьте:

```text
DEFAULT_DATA_PASSWORD=ваш_пароль
SECRET_KEY=длинная_случайная_строка
```

8. Deploy.

## Как пользоваться на странице

1. В блоке **1) Загрузка данных** введите пароль.
2. Нажмите **Открыть меню**.
3. Выберите один из двух CSV.
4. Нажмите **Загрузить выбранный CSV**.
5. Остальная логика страницы остаётся прежней: ручной CSV upload, оси, маркеры, тренды и ручные точки работают как раньше.

## Важно

Файлы лежат в GitHub-репозитории в папке `data`, но не раздаются как обычные static-файлы. Они выдаются через `/api/data/<key>` только после проверки пароля в текущей сессии.
