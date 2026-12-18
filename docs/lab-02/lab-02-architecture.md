# Архитектура «Сальдо»

Система хранит личные записи, агрегирует расходы и сравнивает их с планом. Банки и расчёты между людьми за границей продукта. [Указатель схем и результаты сверки](architecture/README.md).

| Решение | Определяющие требования |
| --- | --- |
| [Хранить решения рядом с кодом](adr/lab-02-0001-record-architecture-decisions.md) | C-01, NFR-05 |
| [Использовать Python 3.12 и FastAPI](adr/lab-02-0002-backend-language.md) | C-01, C-03, NFR-05 |
| [Разделить модульный монолит на слои](adr/lab-02-0003-architecture-style.md) | FR-02, FR-04, NFR-05 |
| [Выдавать пару JWT и хешировать пароли Argon2id](adr/lab-02-0004-authentication.md) | FR-01, NFR-02 |
| [Ограничить кеш отчёта версией владельца](adr/lab-02-0005-cache.md) | FR-04, NFR-01, NFR-03 |
| [Использовать параметризованный SQL и уникальный ключ](https://github.com/parad1ssseee/finjournal/blob/main/docs/lab-04/adr/lab-04-0006-data-access.md) | FR-02, FR-05, C-02 |
| [Сохранять событие вместе с операцией](https://github.com/parad1ssseee/finjournal/blob/main/docs/lab-07/adr/lab-07-0007-transactional-outbox.md) | FR-07, NFR-03 |
| [Собрать Vue 3 и проверять ответы через Ajv](https://github.com/parad1ssseee/finjournal/blob/main/docs/lab-08/adr/lab-08-0008-frontend-stack.md) | FR-03, FR-04, NFR-04 |
| [Отделить сортировку категорий от вычисления результата](https://github.com/parad1ssseee/finjournal/blob/main/docs/lab-09/adr/lab-09-0009-architectural-refactoring.md) | FR-04, FR-06 |
| [Рассмотреть отзыв по jti с ограниченным сроком](https://github.com/parad1ssseee/finjournal/blob/main/docs/lab-09/adr/lab-09-0010-token-revocation.md) | FR-01, NFR-02, NFR-03 |

## Тактики качества

| Цель | Тактика | Место | Состояние |
| --- | --- | --- | --- |
| NFR-01 | Индекс и агрегация | adapters/store.py | Локальный замер |
| NFR-02 | Подписанный маркер со сроком | api/security.py | Реализовано |
| NFR-03 | Чтение из SQL при промахе | adapters/cache.py | Локальный режим без кеша, нужен тест остановки |
| NFR-04 | Сортировка от крупных трат | domain/model.py | Нужен очный опыт |
| NFR-05 | Подмена хранилища | tests/unit | Проверено |
| NFR-06 | X-Request-Id | observability/metrics.py | Проверен отдельный запрос, серия 100 впереди |

Все NFR имеют тактику. Разделение на независимые сервисы и настоящий банк отложены из-за цены сопровождения. [Пять принципов и STRIDE](https://github.com/parad1ssseee/finjournal/blob/main/docs/lab-07/lab-07-security-audit.md).
