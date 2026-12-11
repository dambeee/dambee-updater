#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Автоматическое обновление расписания 9Ж из @ScheduleSchool19IrkutskBot.
Первый запуск создаёт локальную Telegram-сессию и попросит код входа в терминале.
"""
import asyncio
import base64
import json
import os
import re
from datetime import datetime, timezone

import requests
from telethon import TelegramClient, events

BOT = "@ScheduleSchool19IrkutskBot"
REPO = "dambeee/dambee-updater"
WIDGET_PATH = "schedule_9zh_widget.html"
DAYS = {
    "Понедельник": 1,
    "Вторник": 2,
    "Среда": 3,
    "Четверг": 4,
    "Пятница": 5,
}
DAY_LABELS = list(DAYS)

# Кабинеты из исходного расписания пользователя. Если бот укажет несколько,
# выбираем совпадающий с этим списком (например, 207Ж вместо 301В).
PREFERRED_ROOMS = {
    1: ["105В", "306Г", "304Г", "207Ж", "203Г", "306А"],
    2: ["с/зал", "с/зал", "204Г", "203Г", "306А", "201В", "304Г"],
    3: ["204Г", "203Г", "207Ж", "203Г", "106Г", "304Г"],
    4: ["105В", "304Г", "203Г", "106Г", "207Ж", "304Г"],
    5: ["204Г", "108Г", "203Г", "306А", "304Г", "201В", "114В"],
}
CLASS_HOUR_DAYS = {1, 4}
DEFAULT_START = {1: "08:40", 2: "08:00", 3: "08:00", 4: "08:40", 5: "08:00"}

API_ID = int(os.environ["TELEGRAM_API_ID"])
API_HASH = os.environ["TELEGRAM_API_HASH"]
PHONE = os.environ.get("TELEGRAM_PHONE")
GITHUB_TOKEN = os.environ["GITHUB_TOKEN"]
SESSION = os.environ.get("TELEGRAM_SESSION", "schedule_9zh_session")


def parse_clock(text):
    if not text:
        return None
    m = re.search(r"(\d{1,2}:\d{2})\s*[-–—]\s*(\d{1,2}:\d{2})", text)
    return (m.group(1), m.group(2)) if m else None


def choose_room(raw_room, preferred):
    raw_room = raw_room.strip()
    if not raw_room or raw_room in {"---", "—", "-"}:
        return ""
    # Бот может перечислить кабинеты через запятую, слэш или слово "или".
    candidates = [x.strip() for x in re.split(r"\s*(?:[,;/]|\bили\b)\s*", raw_room, flags=re.I) if x.strip()]
    candidates = [x for x in candidates if x not in {"---", "—", "-"}]
    if not candidates:
        return ""
    for room in preferred:
        if room.casefold() in {x.casefold() for x in candidates}:
            return room
    return candidates[0]


def parse_schedule(message, day_number):
    if not message:
        raise ValueError("Бот прислал пустой ответ")
    lines = message.replace("\r", "").splitlines()
    start = DEFAULT_START[day_number]
    last = ""
    for line in lines:
        low = line.lower()
        if "первый урок" in low:
            clock = parse_clock(line)
            if clock:
                start = clock[0]
        elif "последний урок" in low:
            clock = parse_clock(line)
            if clock:
                last = clock[0]

    lessons = []
    for line in lines:
        # Нужна строка с номером урока; безномерные кабинеты не превращаем в урок.
        m = re.match(r"^\s*(\d+)\s*[.)]\s*(.*?)\s*\|\s*(.*?)\s*$", line)
        if not m:
            continue
        number = int(m.group(1))
        room_text, subject = m.group(2).strip(), m.group(3).strip()
        if not subject or subject in {"---", "—", "-"} or room_text in {"---", "—", "-"}:
            continue
        preferred = PREFERRED_ROOMS[day_number]
        preferred_room = preferred[number - 1] if 1 <= number <= len(preferred) else ""
        room = choose_room(room_text, [preferred_room] if preferred_room else preferred)
        lessons.append([subject, room])

    if not lessons:
        raise ValueError(f"Не удалось распознать уроки за день №{day_number}. Ответ бота:\n{message}")

    result = {
        "start": start,
        "lessons": lessons,
    }
    if day_number in CLASS_HOUR_DAYS:
        result["classHour"] = True
    if last:
        result["last"] = last
    return result


async def get_day(client, day_name):
    # Бот принимает текстовые команды, поэтому повторяем описанную пользователем цепочку.
    async with client.conversation(BOT, timeout=35, exclusive=True) as conv:
        for command in (
            "/start",
            "Выберите класс👇",
            "9 классы",
            "9Ж",
            "1️⃣ Предустановка расписания 1 (1 смена)",
        ):
            await conv.send_message(command)
            await conv.get_response()
            await asyncio.sleep(0.7)
        await conv.send_message(day_name)
        response = await conv.get_response()
        text = response.raw_text or ""
        if not text.strip():
            raise ValueError(f"Бот не прислал текст расписания за {day_name}")
        return text


def github_headers():
    return {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }


def update_widget(data):
    url = f"https://api.github.com/repos/{REPO}/contents/{WIDGET_PATH}"
    response = requests.get(url, headers=github_headers(), timeout=30)
    response.raise_for_status()
    current = response.json()
    content = base64.b64decode(current["content"]).decode("utf-8")

    # Меняем только объект DATA, остальную разметку и логику виджета не трогаем.
    pattern = re.compile(r"const DATA=\{.*?\n\};", re.S)
    match = pattern.search(content)
    if not match:
        raise RuntimeError("В HTML не найден блок const DATA — файл не изменён")

    js_data = "const DATA=" + json.dumps(data, ensure_ascii=False, indent=2) + ";"
    updated = content[:match.start()] + js_data + content[match.end():]
    if updated == content:
        print("Расписание не изменилось — коммит не нужен.")
        return False

    payload = {
        "message": "Автообновление расписания 9Ж из Telegram",
        "content": base64.b64encode(updated.encode("utf-8")).decode("ascii"),
        "sha": current["sha"],
    }
    put = requests.put(url, headers=github_headers(), json=payload, timeout=30)
    put.raise_for_status()
    print("Виджет обновлён в GitHub:", put.json()["commit"]["html_url"])
    return True


async def refresh(client, lock):
    if lock.locked():
        print("Обновление уже выполняется — пропускаю повторный сигнал.")
        return
    async with lock:
        print("Получаю расписание 9Ж из Telegram…")
        data = {}
        # Сначала собираем все пять дней. При ошибке не публикуем неполное расписание.
        for day_name, day_number in DAYS.items():
            raw = await get_day(client, day_name)
            data[str(day_number)] = parse_schedule(raw, day_number)
            print(f"  ✓ {day_name}: {len(data[str(day_number)]['lessons'])} уроков")
            await asyncio.sleep(1.2)
        update_widget(data)


async def main():
    client = TelegramClient(SESSION, API_ID, API_HASH)
    await client.start(phone=PHONE)
    print("Telegram подключён. Скрипт следит за сообщениями бота.")
    lock = asyncio.Lock()

    async def on_bot_message(event):
        text = (event.raw_text or "").lower()
        # Любое новое сообщение/уведомление от бота запускает повторную сверку.
        if any(word in text for word in ("измен", "распис", "замен", "отмен", "перенос")):
            print("Получено уведомление бота — обновляю расписание.")
            asyncio.create_task(refresh(client, lock))

    client.add_event_handler(on_bot_message, events.NewMessage(chats=BOT))

    # Первичная загрузка.
    try:
        await refresh(client, lock)
    except Exception as exc:
        print("Первичное обновление не удалось:", exc)

    # Резервная проверка раз в 6 часов на случай пропущенного уведомления.
    while True:
        await asyncio.sleep(6 * 60 * 60)
        try:
            await refresh(client, lock)
        except Exception as exc:
            print("Ошибка плановой проверки:", exc)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nСкрипт остановлен.")
