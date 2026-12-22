PYTHON ?= python
PYTEST = $(PYTHON) -m pytest --alluredir=allure-results --clean-alluredir
ARGS ?=

.PHONY: help install test ui api smoke regression headed report clean

help:
	@echo make install - install dependencies and Playwright browsers
	@echo make test - run all tests
	@echo make ui - run UI tests
	@echo make api - run API tests
	@echo make smoke - run tests marked smoke
	@echo make regression - run tests marked regression
	@echo make headed - run UI tests with visible browser
	@echo make report - open Allure report
	@echo make clean - remove test artifacts
	@echo Options: BROWSER=chromium/firefox/webkit HEADLESS=true/false ARGS=extra pytest args
	@echo Example: make ui BROWSER=firefox HEADLESS=false

install:
	$(PYTHON) -m pip install -r requirements.txt
	$(PYTHON) -m playwright install $(BROWSER)

test:
	$(PYTEST) $(ARGS)

ui:
	$(PYTEST) tests/ui $(ARGS)

api:
	$(PYTEST) tests/api $(ARGS)

smoke:
	$(PYTEST) -m smoke $(ARGS)

regression:
	$(PYTEST) -m regression $(ARGS)

headed:
	$(PYTEST) tests/ui --headed $(ARGS)

report:
	allure serve allure-results

clean:
	$(PYTHON) -c "import shutil; [shutil.rmtree(p, ignore_errors=True) for p in ('allure-results', 'test-results', '.pytest_cache', 'logs')]"
