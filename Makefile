PYTHON		= python3
MAIN		= a_maze_ing.py
CONFIG		= config.txt
DEPS		= flake8 mypy build
MLX			= display/mlx-2.2/ubuntu/mlx-2.2-py3-none-any.whl

MYPY_FLAGS	= --warn-return-any --warn-unused-ignores \
			  --ignore-missing-imports --disallow-untyped-defs \
			  --check-untyped-defs

all: run

install:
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
	flake8 .
	mypy . $(MYPY_FLAGS)
	$(MAKE) clean

lint-strict:
	flake8 .
	mypy . --strict

.PHONY: all install run debug clean package lint lint-strict
