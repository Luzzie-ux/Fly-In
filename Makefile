# **************************************************************************** #
#                                                                              #
#                                                         :::      ::::::::    #
#    Makefile                                           :+:      :+:    :+:    #
#                                                     +:+ +:+         +:+      #
#    By: rodrpere <rodrpere@student.42porto.com>    +#+  +:+       +#+         #
#                                                 +#+#+#+#+#+   +#+            #
#    Created: 2026/11/26 22:11:30 by rodrpere          #+#    #+#              #
#    Updated: 2026/12/29 18:30:23 by rodrpere         ###   ########.fr        #
#                                                                              #
# **************************************************************************** #

UV = uv
INTERPRETER = python3
DEBUGGER = pdb
RM_DIRS = __pycache__ .mypy_cache .ruff_cache .venv

SRCS = src/fly_in
MAIN = $(SRCS)/__main__.py

LINTER = flake8 .
TYCHECK = mypy .
TYFLAGS = --warn-return-any \
		  --warn-unused-ignores \
		  --ignore-missing-imports \
		  --disallow-untyped-defs \
		  --check-untyped-defs
install:
	$(UV) sync

run:
	$(UV) run $(INTERPRETER) -m fly_in $(MAP) $(UI)

debug:
	$(UV) run $(INTERPRETER) -m $(DEBUGGER) $(MAIN)

clean:
	find . -type d \( $(patsubst %,-name "%" -o,$(RM_DIRS)) -false \) -prune -exec rm -rf {} +

lint:
	$(UV) run $(LINTER)
	$(UV) run $(TYCHECK) $(TYFLAGS)

lint-strict: TYFLAGS = --strict
lint-strict: lint
