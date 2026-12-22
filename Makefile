# Define variables
JEKYLL_BUILD_COMMAND = bundle exec jekyll build
JEKYLL_SERVE_COMMAND = bundle exec jekyll serve --drafts --watch
CHECK_NBSP_COMMAND = python3 _scripts/check_nbsp.py
PRE_COMMIT_COMMAND = pre-commit run --all-files

.PHONY: build serve clean install check-nbsp fix-nbsp hooks check spell help

.DEFAULT_GOAL = help

build: ## Build the Jekyll site
	$(JEKYLL_BUILD_COMMAND)

serve: ## Serve the Jekyll site locally with drafts and watch for changes
	$(JEKYLL_SERVE_COMMAND)

clean: ## Clean the _site directory
	rm -rf _site

install: ## Install Jekyll dependencies (if using Bundler)
	bundle install

check-nbsp: ## List stray non-breaking and other invisible spaces
	$(CHECK_NBSP_COMMAND)

fix-nbsp: ## Remove stray non-breaking and other invisible spaces
	$(CHECK_NBSP_COMMAND) --fix

hooks: ## Set up the pre-commit checks (once per clone)
	pre-commit install

check: ## Run all pre-commit checks on every file
	$(PRE_COMMIT_COMMAND)

spell: ## Spell check every post and page
	$(PRE_COMMIT_COMMAND) --hook-stage manual cspell

help: ## Show this help
	@egrep -h '\s##\s' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'