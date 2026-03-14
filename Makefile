.PHONY: setup run test compile docker-build

setup:
	python -m pip install --upgrade pip
	pip install -r requirements.txt

run:
	uvicorn project.api.server:app --app-dir src --reload

test:
	python -m unittest discover -s tests -v

compile:
	python -m compileall src app backbone restaurant scripts tests

docker-build:
	docker build -t kombee-generative-ai-project .
