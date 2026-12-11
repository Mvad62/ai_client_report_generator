# AI Client Report Generator

CLI-инструмент и Flask API для формирования PDF-отчётов по диалогам с клиентами.

## Установка

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
copy .env.example .env
```

Укажите ключ AnyModel в `ANYMODEL_KEY` в файле `.env`. При необходимости
измените `ANYMODEL_BASE_URL` и `ANYMODEL_MODEL`.

На Windows WeasyPrint требует Pango и связанные GTK-библиотеки. Установите
MSYS2, затем в UCRT64 shell выполните:

```shell
pacman -S mingw-w64-ucrt-x86_64-pango
```

Укажите каталог DLL в пользовательской переменной среды Windows и перезапустите
терминал:

```powershell
[Environment]::SetEnvironmentVariable(
  "WEASYPRINT_DLL_DIRECTORIES",
  "C:\msys64\ucrt64\bin",
  "User"
)
```

## CLI

Из файла:

```powershell
python main.py f
```

Интерактивный ввод:

```powershell
python main.py
```

PDF сохраняется в каталоге `reports/`.

## Flask API

```powershell
python main.py --api
```

Создание отчёта:

```powershell
curl -X POST http://127.0.0.1:5000/api/reports ^
  -H "Content-Type: application/json" ^
  -d "{\"transcript\":\"Клиент Иван интересуется настройкой CRM.\"}"
```
