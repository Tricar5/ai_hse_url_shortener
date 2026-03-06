FROM python:3.12-slim AS base

ENV POETRY_VERSION=2.2.1 \
    PYSETUP_PATH="/opt/pysetup" \
    VENV_PATH="/opt/pysetup/.venv"

WORKDIR /app

COPY poetry.lock pyproject.toml $PYSETUP_PATH/

RUN pip3 install --no-cache-dir poetry==$POETRY_VERSION

RUN cd $PYSETUP_PATH  \
    && poetry run pip install -U pip wheel \
    && poetry install --without dev,research

COPY service /app/service
COPY vs /app/vs
COPY Makefile /app/
COPY model /app/model

FROM base AS prod

ENTRYPOINT ["python", "-m", "run-api"]
