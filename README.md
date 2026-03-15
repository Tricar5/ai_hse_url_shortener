# Url Shortener

Данный проект представляет собой веб-сервис по сокращению ссылок.

## Design

Веб-сервис: FastAPI

Хранение ссылок (холодное) - PostgreSQL

Хранение ссылок (горячее) - Redis

## Описание API

### Управление ссылками

| Метод  | Эндпоинт                         | Описание                                          | Аутентификация |
|--------|----------------------------------|---------------------------------------------------|----------------|
| GET    | /{short_code}                    | Перенаправление на оригинальный URL               | Опционально    |
| POST   | /api/v1/links/shorten            | Создание короткой ссылки                          | Опционально    |
| PUT    | /api/v1/links/{short_code}       | Обновление ссылки (вариативное)                   | Да             |
| DELETE | /api/v1/links/{short_code}       | Удаление ссылки (холодное удаление по expires_at) | Да             |
| GET    | /api/v1/links/{short_code}/stats | Получение статистики по ссылке                    | Опционально    |
| GET    | /api/v1/links/search             | Поиск ссылок по оригинальному URL                 | Опционально    |

### Команды 

#### Создание .env

```shell
make env
```

#### Локальная инфра (для тестов)

**Требуется указать localhost в секретах подключения к БД**

```shell
make dc.local
```

#### Всё с помощью Docker Compose

**Требуется указать postgres/redis в .env для подключения**

```bash
docker-compose up -d
```

Сервис будет доступен по адресу: http://localhost:8000

Если сервис хочется поднять локально:

```shell
make dc.local
make run
```


### Проверка работоспособности

```bash
curl http://localhost:8000/docs
```


## Тесты

Текущее тестовое покрытие есть - 92% - [пруфы](coverage.md)

Нагрузка проводилась с помощью k6 - держим 130 RPS в нашей ручке

При отсутствии записей в БД - latency различался незначительно (19ms vs 14ms)

Поэтому мы добавили seed скрипт для наполнения базы данных 100к ссылок (работает только с вариантом через localhost)

```shell
make db.seed
```

При таком сценарии кэш уже начал выигрывать у классической базы - 60ms vs 17ms

Результаты внутри файлов load.txt & load_seed.txt


## Описание БД

### PostgreSQL

Основное хранилище данных с таблицами:

- **users** - информация о пользователях
    - id, логин, пароль и другие данные пользователя


- **links** - короткие ссылки
    - id, короткий код, оригинальный URL, дата создания
    - связь с пользователем-создателем
    - статистика использования (счетчик кликов, дата последнего использования (инкапсулирована в updated_at))
    - срок жизни ссылки (expires_at)

### Redis

Используется для кэширования:

- Прав доступа к ссылкам (ключ составной - ссылка+пользователь, TTL: 5 минут)
- Всех использованных ссылок (TTL: 1 час)

Раздельно кешируется "статическая" информация о ссылке и "динамическая" (это только число кликов и время последнего
клика)

Кэш автоматически инвалидируется при:

- Обновлении/удалении ссылок


## Тестовые сценарии

### Регистрация

```shell
curl --location 'http://localhost:8000/auth/register' \
--header 'Content-Type: application/json' \
--header 'Accept: application/json' \
--data '{
  "username": "test_user",
  "password": "awesome_password"
}'
```

### Получение токена доступа

```shell
curl --location 'http://localhost:8000/auth/login' \
--header 'Content-Type: application/json' \
--header 'Accept: application/json' \
--data '{
  "username": "test_user",
  "password": "awesome_password"
}'
```

### Неавторизованная зона

#### Создание ссылок без логина (выдаем свой идентификатор)

```shell
curl --location 'http://localhost:8000/links/shorten' \
--header 'Content-Type: application/json' \
--header 'Accept: application/json' \
--data '{
    "url": "https://yandex.ru",
    "alias": "my_link"
}'
```

### Редирект

```shell
curl --location 'http://localhost:8000/links/RuAI4xnB' \
--header 'Accept: application/json'
```

#### Поиск списка ссылок по широким фильтрам

```shell
curl --location 'http://localhost:8000/links/search?alias=pretty_link&only_expired=false&limit=10&offset=0' \
--header 'Accept: application/json' \
--header 'Authorization: Bearer '
```

#### Получение статистик (частный случай предыдущей ручки)

```shell
curl --location 'http://localhost:8000/links/pretty_link/stats' \
--header 'Accept: application/json'
```

### Прокаченное создание ссылок

#### Создание ссылки со своим алиасом

```shell
curl --location 'http://localhost:8000/links/shorten' \
--header 'Content-Type: application/json' \
--header 'Accept: application/json' \
--header 'Authorization: Bearer <JWT_TOKEN>' \
--data '{
    "url": "https://yandex.com",
    "alias": "my_link",
    "expires_at": "2026-04-01T00:00:01Z"
}'
```

```json
{
  "alias": "my_link",
  "url": "https://yandex.com",
  "expires_at": "2026-03-16T11:41:18.382638Z"
  // Потому что есть лимит - 7 дней на хранение ссылки
}
```

#### Редактирование существующей ссылки

```shell
curl --location --request PUT 'http://localhost:8000/links/my_link' \
--header 'Content-Type: application/json' \
--header 'Accept: application/json' \
--header 'Authorization: Bearer <JWT_TOKEN>' \
--data '{
  "new_url": "https://yahoo.com"
}'
```

#### Удаление ссылки

```shell
curl --location --request DELETE 'http://localhost:8000/links/my_link' \
--header 'Accept: application/json' \
--header 'Authorization: Bearer <JWT_TOKEN>'
```
