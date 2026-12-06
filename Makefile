.DEFAULT_GOAL := build

PYTHON ?= python3
PORT ?= 8433
BIND ?= 127.0.0.1
PUBLIC ?= 0
GRAPH ?= etc/graph.json

.PHONY: build website build-public check serve clean enterprise-organizations

build: website

website:
	$(PYTHON) scripts/reader.py --graph "$(GRAPH)" $(if $(filter 1,$(PUBLIC)),--public-repositories)

build-public: PUBLIC = 1
build-public: website

check: website
	$(PYTHON) -m unittest discover -s scripts

serve: website
	$(PYTHON) -m http.server "$(PORT)" --bind "$(BIND)" --directory build

clean:
	rm -rf build

enterprise-organizations:
	gh api --hostname github.com graphql --paginate -f query='query($$endCursor: String) { enterprise(slug: "root") { organizations(first: 100, after: $$endCursor) { nodes { login } pageInfo { hasNextPage endCursor } } } }' --jq '.data.enterprise.organizations.nodes[].login'
