"""Human-facing copy. JSON keys, adapter IDs and exit codes stay stable."""

import argparse
import sys

TEXT = {
    "Check task cards and render instructions offline.": "Проверка карточек и подготовка правил без сети.",
    "Invalid command. Use --help.": "Неверная команда. Используйте --help.",
    "discover local tools without starting them": "найти локальные инструменты без запуска",
    "inspect existing rule files": "проверить существующие файлы правил",
    "guided project setup": "мастер настройки проекта",
    "print the base rules": "показать базовые правила",
    "secret permission": "проверить разрешение",
    "native secret availability": "проверить доступность записи",
    "task JSON file or - for stdin": "файл JSON или - для чтения из stdin",
    "relative path for a proposed write": "относительный путь для записи",
    "show this help message and exit": "показать справку и выйти",
    "show program's version number and exit": "показать версию и выйти",
    "options": "параметры",
    "positional arguments": "позиционные аргументы",
    "usage: ": "использование: ",
    "Available: ": "Доступны: ",
    "Adapter": "Адаптер",
    "Type APPLY to continue: ": "Введите APPLY для подтверждения: ",
    "Project directory: ": "Каталог проекта: ",
    "Preview only unless confirmed.": "Без подтверждения изменения не вносятся.",
    "Only absent targets can be installed.": "Установка возможна только при отсутствии целевого файла.",
    "apply the change": "применить изменения",
    "ask before applying": "запросить подтверждение",
    "install project rules": "установить правила проекта",
    "update managed rules": "обновить управляемые правила",
    "reverse the last change": "отменить последнее изменение",
    "combine profile layers": "объединить профили",
    "validate a task card": "проверить карточку",
    "render instructions": "сформировать инструкции",
    "check a proposed write": "проверить разрешение на запись",
    "print a decision record": "показать запись аудита",
}


def translator(argv):
    language = (
        "ru" if argv[:2] == ["--lang", "ru"] or argv[:1] == ["--lang=ru"] else "en"
    )
    return lambda text: TEXT.get(text, text) if language == "ru" else text


def localize(parser, tr):
    for group in parser._action_groups:
        group.title = tr(group.title)
    for action in parser._actions:
        if action.help:
            action.help = tr(action.help)
        if isinstance(action, argparse._SubParsersAction):
            for child in action.choices.values():
                localize(child, tr)
            for entry in action._choices_actions:
                entry.help = tr(entry.help)


def ask(text):
    print(text, end="", file=sys.stderr, flush=True)
    return input().strip()
