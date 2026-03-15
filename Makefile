-include: .env

.PHONY: research.install dev.install lint env run

args := $(wordlist 2, 100, $(MAKECMDGOALS))
ifndef args
MESSAGE = "No such command (or you pass two or many targets to ). List of possible commands: make help"
else
MESSAGE = "Done"
endif


env:
	cp .env.default .env


dev.install:
	poetry install --with dev

lint:
	@isort ./shortener/ ./tests/  --settings-file ./setup.cfg
	@black ./shortener/ ./tests/ --config pyproject.toml
	@flake8 --config ./setup.cfg ./shortener/
	@flake8 --config ./flake8.tests.ini ./tests/
	@mypy ./shortener/ --ignore-missing-imports --config-file setup.cfg


.PHONY: test
test:
	@ENV=test pytest tests\
		--cov-report markdown\
		--cov-report xml:coverage.xml\
		--cov-report=term-missing:skip-covered\
		--cov=shortener



dc.local:
	docker compose up -d redis postgres

dc.up:
	docker compose up -d


dc.down:
	docker compose down


dc.build:
	docker build .


# Migrations

db.revision:
	cd shortener/db && alembic revision --autogenerate -m $(args)

db.migrate:
	cd shortener/db && alembic upgrade head

db.rollback:
	cd shortener/db && alembic downgrade -1


load.test:
	@source .env.load && k6 run tests/load/k6_load_test.js

db.seed:
	python -m shortener.seed

run:
	python -m shortener
