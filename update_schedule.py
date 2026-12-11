#!/usr/bin/env python3
"""Parse a copied 9Ж bot reply and update schedule.json in GitHub.

Telegram/Telethon is intentionally not included yet. Save the bot's reply to
bot_reply.txt, then run:
  python update_schedule.py Понедельник bot_reply.txt
Set GITHUB_TOKEN in the environment to enable publishing.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import requests

REPO = "dambeee/dambee-updater"
DATA_PATH = "schedule.json"
DAYS = ("Понедельник", "Вторник", "Среда", "Четверг", "Пятница")


def extract_time_interval(raw: str, label: str) -> str | None:
    """Return the full HH:MM-HH:MM interval, or a single HH:MM if that's all present."""
    match = re.search(
        rf"{label}\s*[―—-]+\s*(\d{{1,2}}:\d{{2}}(?:\s*[-–—]\s*\d{{1,2}}:\d{{2}})?)",
        raw,
        re.I,
    )
    if not match:
        return None
    return re.sub(r"\s*", "", match.group(1)).replace("–", "-").replace("—", "-")


def parse_reply(day: str, raw: str) -> dict:
    """Extract numbered lesson rows and preserve full first/last lesson intervals."""
    lessons = []
    for line in raw.splitlines():
        match = re.match(r"^\s*(\d{1,2})\s*[.)]\s*(.*?)\s*\|\s*(.*?)\s*$", line)
        if not match:
            continue
        number, room, subject = match.groups()
        number = int(number)
        room = room.strip()
        subject = subject.strip()
        if not subject or subject in {"---", "—", "-"}:
            continue
        lessons.append({"number": number, "room": room or "—", "subject": subject})

    if not lessons:
        raise ValueError(
            "Не нашёл ни одной пронумерованной строки урока. "
            "Проверь исходный текст; расписание не будет перезаписано."
        )

    numbers = [item["number"] for item in lessons]
    if len(numbers) != len(set(numbers)):
        raise ValueError("В ответе повторяются номера уроков; обновление отменено.")

    result = {"lessons": sorted(lessons, key=lambda x: x["number"])}
    first_lesson = extract_time_interval(raw, "Первый урок")
    last_lesson = extract_time_interval(raw, "Последний урок")
    if first_lesson:
        result["first_lesson"] = first_lesson
    if last_lesson:
        result["last_lesson"] = last_lesson
    return result


def github_get_file(token: str) -> tuple[dict, str]:
    url = f"https://api.github.com/repos/{REPO}/contents/{DATA_PATH}"
    response = requests.get(
        url,
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
        timeout=30,
    )
    response.raise_for_status()
    item = response.json()
    content = base64.b64decode(item["content"]).decode("utf-8")
    return json.loads(content), item["sha"]


def github_put_file(token: str, data: dict, sha: str, day: str) -> None:
    url = f"https://api.github.com/repos/{REPO}/contents/{DATA_PATH}"
    payload = {
        "message": f"Update 9Ж schedule: {day}",
        "content": base64.b64encode(
            (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        ).decode("ascii"),
        "sha": sha,
    }
    response = requests.put(
        url,
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
        json=payload,
        timeout=30,
    )
    response.raise_for_status()


def main() -> int:
    parser = argparse.ArgumentParser(description="Обновление расписания 9Ж в GitHub")
    parser.add_argument("day", choices=DAYS, help="День недели")
    parser.add_argument("input", nargs="?", default="bot_reply.txt",
                        help="Файл с текстом ответа школьного бота")
    parser.add_argument("--dry-run", action="store_true",
                        help="Только разобрать текст, не отправлять в GitHub")
    args = parser.parse_args()

    raw = Path(args.input).read_text(encoding="utf-8")
    parsed = parse_reply(args.day, raw)
    print(json.dumps({args.day: parsed}, ensure_ascii=False, indent=2))

    if args.dry_run:
        print("\nПроверка завершена; GitHub не изменён.")
        return 0

    token = os.getenv("GITHUB_TOKEN")
    if not token:
        print("Не задан GITHUB_TOKEN. Добавь токен в переменные окружения.", file=sys.stderr)
        return 2

    data, sha = github_get_file(token)
    data.setdefault("days", {})[args.day] = parsed
    data["updated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    github_put_file(token, data, sha, args.day)
    print(f"Готово: расписание на {args.day} опубликовано в {REPO}/{DATA_PATH}.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, requests.RequestException, json.JSONDecodeError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        raise SystemExit(1)
