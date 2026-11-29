.PHONY: install train run test lint format docker-build docker-run

install:
	pip install -r requirements-dev.txt

train:
	python -m ml.train

run:
	uvicorn app.main:app --reload

test:
	pytest

lint:
	ruff check .

format:
	ruff format .

docker-build:
	docker build -t house-price-api .

docker-run:
	docker run --rm -p 8000:8000 house-price-api
