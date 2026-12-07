VENV = .venv
PYTHON		= $(VENV)/bin/python3
MAIN		= a_maze_ing.py
CONFIG		= config.txt
DEPS		= flake8 mypy build
MLX			= display/mlx-2.2/ubuntu/mlx-2.2-py3-none-any.whl

MYPY_FLAGS	= --warn-return-any --warn-unused-ignores \
			  --ignore-missing-imports --disallow-untyped-defs \
			  --check-untyped-defs

all: run

$(PYTHON):
	python3 -m venv $(VENV)

install: $(PYTHON)
	$(PYTHON) -m pip install $(DEPS) $(MLX)

run:
	$(PYTHON) $(MAIN) $(CONFIG)

debug:
	$(PYTHON) -m pdb $(MAIN) $(CONFIG)

clean:
	find . -type d -name "__pycache__" -prune -exec rm -rf {} +
	rm -rf .mypy_cache .pytest_cache build dist *.egg-info

package:
	$(PYTHON) -m build
	cp dist/mazegen-*.whl .

lint:
	$(PYTHON) -m flake8 . --exclude .venv
	$(PYTHON) -m mypy . $(MYPY_FLAGS)
	$(MAKE) clean

lint-strict:
	$(PYTHON) -m flake8 . --exclude .venv
	$(PYTHON) -m mypy . --strict

.PHONY: all install run debug clean package lint lint-strict
