# Автоматизированное тестирование веб-приложения (Дипломный проект)

Репозиторий содержит фреймворк и набор автоматизированных UI- и API-тестов, разработанных в рамках выполнения выпускной квалификационной (дипломной) работы.

## Стек технологий

* **Язык программирования:** Python 3.10+
* **Тестовый фреймворк:** Pytest
* **UI-тестирование:** Playwright (плагин pytest-playwright)
* **API-тестирование:** Requests
* **Настройки окружения:** python-dotenv (файл `.env`)
* **Отчетность:** Allure Report 3
* **Запуск:** Make, Jenkins

## Структура проекта

```text
├── config/
│   └── settings.py              # Настройки: URL, учётные данные, БД, браузер, таймауты
├── data/
│   └── test_data.py             # Тестовые данные
├── models/
│   └── models.py                # Модели данных (например, для проверки ответов API)
├── pages/                       # Реализация паттерна Page Object Model (описание страниц и элементов)
├── steps/                       # Переиспользуемые шаги сценариев
├── tests/
│   ├── api/                     # API-тесты (проверка эндпоинтов, статус-кодов и схем ответов)
│   ├── ui/                      # UI-тесты (сквозные пользовательские сценарии)
│   │   └── test_open_browser.py # Пример теста: открытие главной страницы
│   └── conftest.py              # Фикстуры Pytest: настройка браузера, API-сессия, скриншоты в Allure
├── .env                         # Локальные настройки и учётные данные (не коммитится)
├── .env.example                 # Шаблон файла .env
├── Jenkinsfile                  # Пайплайн для запуска в Jenkins
├── Makefile                     # Команды для установки и запуска тестов
├── pytest.ini                   # Конфигурация запуска тестов и маркеры
├── requirements.txt             # Список зависимостей проекта
└── README.md                    # Документация проекта
```

## Установка и настройка

1. **Клонируйте репозиторий:**
   ```bash
   git clone git@github.com:ProdamGarazh1996/PLpolygonAutotestsProject.git
   cd PLpolygonAutotestsProject
   ```

2. **Установите make** (один раз на компьютер):
   ```powershell
   # Windows
   winget install --id ezwinports.make --exact
   ```
   ```bash
   # Linux (Debian/Ubuntu)
   sudo apt install make

   # macOS
   xcode-select --install
   ```
   После установки на Windows перезапустите PyCharm целиком (или терминал, если работаете не в PyCharm), иначе команда `make` не будет найдена. Проверка:
   ```bash
   make --version
   ```

3. **Откройте проект в PyCharm:** File → Open → папка проекта. Терминал открывается сочетанием Alt+F12.

4. **Создайте и активируйте виртуальное окружение:**
   ```bash
   python -m venv venv

   # Для Windows:
   venv\Scripts\activate

   # Для Linux/macOS:
   source venv/bin/activate
   ```
   В начале строки терминала должно появиться `(venv)`. Если PowerShell не даёт запустить скрипт активации, выполните один раз команду ниже и повторите активацию:
   ```powershell
   Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
   ```

5. **Установите зависимости и браузер Playwright:**
   ```bash
   make install BROWSER=chromium
   ```
   Без параметра `BROWSER` будут установлены все браузеры (chromium, firefox, webkit).

6. **Создайте файл `.env`** из шаблона и заполните логины и пароли:
   ```powershell
   # Windows
   Copy-Item .env.example .env
   ```
   ```bash
   # Linux/macOS
   cp .env.example .env
   ```

7. **Укажите интерпретатор в PyCharm**, чтобы тесты запускались зелёной кнопкой: Settings → Project → Python Interpreter → Add Interpreter → Add Local Interpreter → Select existing → `venv\Scripts\python.exe` (на Linux/macOS `venv/bin/python`).

8. **Проверочный запуск:**
   ```bash
   make smoke
   ```
   Ожидаемый результат — `1 passed`.

## Настройки

Все настройки собраны в `config/settings.py` и читаются из переменных окружения или из файла `.env`.

| Переменная | Назначение | По умолчанию |
|---|---|---|
| `BASE_URL` | Адрес веб-интерфейса | `https://google.com` |
| `API_URL` | Адрес API | `BASE_URL/api` |
| `USER_LOGIN`, `USER_PASSWORD` | Тестовый пользователь веб-интерфейса | — |
| `DB_HOST`, `DB_PORT`, `DB_NAME` | База данных PostgreSQL | — |
| `DB_USER`, `DB_PASSWORD` | Пользователь БД (только SELECT) | — |
| `BROWSER` | Браузер: `chromium`, `firefox` или `webkit` | `chromium` |
| `HEADLESS` | `true` — без окна браузера, `false` — с окном | `true` |
| `DEFAULT_TIMEOUT_MS` | Таймаут действий на странице (клик, ввод), мс | `10000` |
| `EXPECT_TIMEOUT_MS` | Таймаут проверок `expect(...)`, мс | `5000` |
| `API_TIMEOUT_S` | Таймаут запросов к API, с | `10` |

Если одна и та же настройка задана в нескольких местах, используется значение с наибольшим приоритетом:

1. флаг pytest (`--browser firefox`, `--headed`, `--base-url ...`);
2. переменная окружения или параметр команды `make` (`make ui BROWSER=firefox`);
3. значение из файла `.env`;
4. значение по умолчанию из `config/settings.py`.

## Запуск тестов

| Команда | Что запускает |
|---|---|
| `make test` | Все тесты |
| `make ui` | UI-тесты |
| `make api` | API-тесты |
| `make smoke` | Тесты с маркером `smoke` |
| `make regression` | Тесты с маркером `regression` |
| `make headed` | UI-тесты с окном браузера |
| `make report` | Открыть Allure-отчёт |
| `make clean` | Удалить результаты прошлых запусков |
| `make help` | Список команд |

Браузер, режим и дополнительные параметры pytest можно передать прямо в команде:

```bash
make ui HEADLESS=false
make ui BROWSER=firefox
make test ARGS="-k open"
```

Другой браузер сначала нужно установить, например `make install BROWSER=firefox`.

Перед запуском в новом окне терминала проверьте, что в начале строки стоит `(venv)`. Если нет, активируйте окружение (`venv\Scripts\activate` на Windows, `source venv/bin/activate` на Linux/macOS).

Тесты можно запускать и без `make`, обычной командой `pytest` (например, `pytest tests/ui`), но тогда результаты для Allure не сохраняются, если не добавить `--alluredir=allure-results`.

## Результаты при падении теста

* Скриншот страницы прикладывается к упавшему тесту в Allure-отчёте: блок *Test body*, перед текстом ошибки. У прошедших тестов скриншота нет.
* Скриншот и trace сохраняются в папку `test-results/`. Trace — это пошаговая запись теста, её можно открыть командой:
  ```bash
  playwright show-trace test-results/<папка теста>/trace.zip
  ```

## Формирование отчета (Allure)

Для просмотра отчёта используется Allure Report 3. Он ставится через Node.js (Java не нужна), один раз на компьютер:

```bash
npm install -g allure
allure --version
```

Результаты сохраняются в `allure-results` при каждом запуске через `make`. Открыть отчёт:

```bash
make report
```

Команда соберёт отчёт во временной папке и запустит локальный сервер. Браузер сам не открывается: откройте ссылку вида `http://localhost:XXXXX`, которую команда выведет в терминал. Чтобы остановить сервер отчёта, нажмите Ctrl+C в терминале.

## Запуск в Jenkins

`Jenkinsfile` описывает пайплайн из двух этапов: установка зависимостей и запуск тестов через `make`.

Параметры сборки:

| Параметр | Назначение |
|---|---|
| `SUITE` | Набор тестов: `test`, `ui`, `api`, `smoke`, `regression` |
| `BROWSER` | Браузер: `chromium`, `firefox`, `webkit` |
| `HEADLESS` | Запуск без окна браузера |
| `BASE_URL` | Адрес веб-интерфейса |

Файл `.env` в репозиторий не попадает, поэтому логины и пароли передаются как секреты Jenkins. Нужно создать две учётные записи типа *Username with password*:

* `pflb-web-user` — пользователь веб-интерфейса (`USER_LOGIN`, `USER_PASSWORD`);
* `pflb-db-read` — пользователь базы данных (`DB_USER`, `DB_PASSWORD`).

Требования к Jenkins:

* агент на Linux с установленными `python3` и `make`;
* плагин Allure Jenkins Plugin для публикации отчёта.

После каждой сборки публикуется Allure-отчёт, а содержимое `test-results/` сохраняется в артефактах сборки.
