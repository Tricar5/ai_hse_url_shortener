include: .env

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



dc.up:
	docker compose up -d

dc.down:
	docker compose down


# Migrations

db.revision:
	cd shortener/db && alembic revision --autogenerate -m $(args)

db.migrate:
	cd shortener/db && alembic upgrade head

db.rollback:
	cd shortener/db && alembic downgrade -1


run:
	python -m shortener
