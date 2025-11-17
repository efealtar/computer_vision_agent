.PHONY: venv start run freeze install

# Create virtual environment
venv:
	python3 -m venv venv

# Activate venv and run server
start: venv
	. venv/bin/activate && uvicorn main:app --reload

# Run without creating venv again
run:
	. venv/bin/activate && uvicorn main:app --reload

# freeze dependencies
freeze: venv
	. venv/bin/activate && pip freeze > requirements.txt

# install dependencies
install: venv
	. venv/bin/activate && pip install -r requirements.txt