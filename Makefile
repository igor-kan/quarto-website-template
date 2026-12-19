.PHONY: preview render serve precompile clean check audit test new-post help

PORT ?= 4200

help:
	@echo "Available targets:"
	@echo "  make preview                         Run live Quarto preview"
	@echo "  make render                          Render full site into _site/"
	@echo "  make serve                           Serve precompiled _site/ on localhost:$(PORT)"
	@echo "  make precompile                      Precompile with freeze caching"
	@echo "  make new-post TITLE='...' [DRAFT=1]  Scaffold a new post under posts/"
	@echo "  make audit                           Audit _site/ links, HTML metadata, RSS & sitemap"
	@echo "  make test                            Run unit & integration tests for template scripts"
	@echo "  make check                           Run tests, full Quarto render, and site audit"
	@echo "  make clean                           Remove generated _site/ and .quarto/"

preview:
	quarto preview

render:
	quarto render

precompile:
	./scripts/precompile.sh

serve:
	PORT=$(PORT) ./scripts/serve_site.sh

new-post:
	@test -n "$(TITLE)" || (echo "Usage: make new-post TITLE='My Post' [CATEGORIES='Notes'] [DRAFT=1]" && exit 1)
	python3 scripts/new_post.py "$(TITLE)" $(if $(CATEGORIES),--categories "$(CATEGORIES)") $(if $(DRAFT),--draft)

audit:
	python3 scripts/audit_site.py

test:
	python3 -m unittest discover -s tests -v

check: test render audit

clean:
	rm -rf _site .quarto
