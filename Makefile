.PHONY: preview render serve precompile clean check new-post help

PORT ?= 4200

help:
	@echo "Available targets:"
	@echo "  make preview                         Run live Quarto preview"
	@echo "  make render                          Render full site into _site/"
	@echo "  make serve                           Serve precompiled _site/ on localhost:$(PORT)"
	@echo "  make precompile                      Precompile with freeze caching"
	@echo "  make new-post TITLE='...' [DRAFT=1]  Scaffold a new post under posts/"
	@echo "  make check                           Verify clean render and required outputs"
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

check: render
	@test -f _site/index.html
	@test -f _site/posts/index.html
	@test -f _site/posts/index.xml
	@test -f _site/guides/index.html
	@test -f _site/about.html
	@test -f _site/404.html
	@echo "All required rendered site outputs verified."

clean:
	rm -rf _site .quarto
