# 9Ж Schedule Updater

В репозитории теперь находятся HTML-виджет и скрипт автообновления из прежнего проекта.

## Файлы

- `schedule_9zh_widget.html` — основной HTML-виджет расписания 9Ж.
- `update_schedule_9zh.py` — получение расписания из `@ScheduleSchool19IrkutskBot` через Telegram-аккаунт (Telethon) и обновление блока `DATA` в HTML-виджете.
- `requirements-schedule.txt` — зависимости Telethon и requests.
- `SCHEDULE_UPDATER_README.md` — подробная инструкция по настройке Telegram и GitHub.

Также сохранён отдельный парсер `update_schedule.py`, который вручную обновляет `schedule.json`. Он не связан с HTML-виджетом: Telegram-скрипт обновляет именно `schedule_9zh_widget.html`.

## Запуск виджета

Открой `schedule_9zh_widget.html` в браузере или размести его в месте, где используется HTML-виджет.

## Настройка автообновления

Смотри [SCHEDULE_UPDATER_README.md](SCHEDULE_UPDATER_README.md). Не добавляй Telegram session, API Hash или GitHub token в репозиторий.

## Выходные

В субботу и воскресенье виджет показывает ближайший учебный день. После пятничных уроков он подписывает понедельник как следующий учебный день, а не как «завтра».
