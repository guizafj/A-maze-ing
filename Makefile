.PHONY: install run debug clean lint lint-strict tests

# Creates or updates the project environment—typically .venv—and installs
# dependencies, including tools from the development group.
install:
	uv sync --group dev

# run the script using the Python version from the environment managed by uv
run:
	uv run python "a_maze_ing.py" "config.txt"

# Start the same script using Python’s built-in debugger, `pdb`. Within the
# debugger, you can type `h` to see help or `q` to exit.
debug:
	uv run python -m pdb "a_maze_ing.py" "config.txt"

# Deletes project caches, but keeps .venv and .git.
clean:
	find . -path './.venv' -prune -o -path './.git' -prune -o \
		-type d \( -name '__pycache__' -o -name '.mypy_cache' \
		-o -name '.pytest_cache' -o -name '.ruff_cache' -o -name '.venv' \) \
		-prune -exec rm -rf {} +

# Run flake8 and mypy with the requested options.
lint:
	uv run flake8 .
	uv run mypy . --warn-return-any --warn-unused-ignores \
	--ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

# Run the same checks with mypy's strict mode.
lint-strict:
	uv run flake8 .
	uv run mypy . --strict

tests:
	uv run python -m pytest tests/ -v

