# Internet Marketing Skills

12 русскоязычных скиллов для практического интернет-маркетинга: от бизнес-задачи до измерения результата рекламы. Авторская переработка методов, изученных в программе «Интернет-маркетолог расширенный» на mg.ispring.ru, с исправлениями и датированными проверками. Пакет независимый, не официальный продукт iSpring или автора курса.

## Установка

Каждый каталог в `skills/` — самостоятельный скилл. Скопируйте выбранные каталоги в каталог skills вашего агента (для Codex обычно `~/.codex/skills/`), сохранив `SKILL.md`, `references/`, `agents/` и при наличии `scripts/`. Перед копированием проверьте совпадения имён и сохраните существующие версии. Не заменяйте весь каталог skills. Обнаружение зависит от клиента: проверьте список навыков в новой сессии. Публикация репозитория не устанавливает пакет автоматически.

Для клиентов с Skills CLI можно использовать:

```sh
npx skills add rdsolod-ui/internet-marketing-skills
```

Этот способ приведён как совместимый путь установки, но в проверке выпуска не выполнялся. Он может загрузить npm-пакет; ручная установка этого не требует. Обязательных платных API и MCP нет. Только расчётный скрипт требует Python 3.10+ без сторонних библиотек.

## Состав

| Скилл | Назначение |
|---|---|
| [marketing-course-router](skills/marketing-course-router/SKILL.md) | Маркетинг: выбор рабочего процесса |
| [marketing-brief-kpi](skills/marketing-brief-kpi/SKILL.md) | Бриф, аудит и KPI |
| [marketing-research](skills/marketing-research/SKILL.md) | Исследование аудитории |
| [marketing-brand-positioning](skills/marketing-brand-positioning/SKILL.md) | Позиционирование бренда |
| [marketing-analytics](skills/marketing-analytics/SKILL.md) | Воронки и когортная аналитика |
| [marketing-unit-economics](skills/marketing-unit-economics/SKILL.md) | Юнит-экономика и сценарии |
| [marketing-media-plan](skills/marketing-media-plan/SKILL.md) | Медиаплан и предельная стоимость |
| [marketing-search-queries](skills/marketing-search-queries/SKILL.md) | Семантика для контекстной рекламы |
| [marketing-ad-creatives](skills/marketing-ad-creatives/SKILL.md) | Объявления и разметка |
| [marketing-yandex-direct](skills/marketing-yandex-direct/SKILL.md) | Яндекс Директ: рабочий запуск |
| [marketing-vk-ads](skills/marketing-vk-ads/SKILL.md) | VK Реклама: рабочий запуск |
| [marketing-retargeting](skills/marketing-retargeting/SKILL.md) | Пиксель, сегменты и ретаргетинг |

## Примеры запросов

- «Используй $marketing-brief-kpi: по брифу определи измеримую задачу и ограничения».
- «Используй $marketing-analytics: проверь, почему выручка выросла после объединения CSV».
- «Используй $marketing-unit-economics: сравни рост бюджета и конверсии с ограничением мощности».
- «Используй $marketing-retargeting: спроектируй сегменты и события, запуск не требуется».

## Содержание и ограничения

- [Карта покрытия курса](docs/coverage.md).
- [Реестр исправлений](docs/corrections.md).
- [Источники, актуальность и права](docs/sources-and-scope.md).
- [Сценарии проверки поведения](evals/scenarios.md).
- [Проверка выпуска](docs/validation.md).

Набор не содержит копий уроков, слайдов, видео, транскрипций, исходных заданий и клиентских выгрузок. Неразрешённые тестовые вопросы не представлены как проверенные знания. Примеры расчётов синтетические. Наличие текста скилла не подтверждает практический запуск рекламы, прохождение LMS или подключение рекламного аккаунта.

## Проверки

```sh
python scripts/validate_package.py
python -m unittest discover -s tests -v
```

Лицензия MIT распространяется только на оригинальные файлы этого репозитория. Внешние источники остаются собственностью правообладателей. Пожелания и исправления можно оформлять через Issues; не прикладывайте секреты и персональные данные.
