FROM python:3.12-slim AS base

RUN apt-get update && apt-get install libglib2.0-0 libgl1 ffmpeg libsm6 libxext6  -y


ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=on \
    PIP_DISABLE_PIP_VERSION_CHECK=on \
    POETRY_VERSION=2.2.1 \
    PYSETUP_PATH="/opt/pysetup" \
    VENV_PATH="/opt/pysetup/.venv" \
    LC_ALL=C.UTF-8 \
    LANG=C.UTF-8

ENV TMPDIR=/tmp

WORKDIR /app

RUN pip install --upgrade pip

RUN pip install poetry==$POETRY_VERSION

COPY poetry.lock pyproject.toml $PYSETUP_PATH/

COPY Makefile pyproject.toml poetry.lock /app/

RUN poetry install --without dev

COPY shortener /app/shortener


FROM base AS prod

ENTRYPOINT ["poetry", "run", "python", "-m", "shortener"]
