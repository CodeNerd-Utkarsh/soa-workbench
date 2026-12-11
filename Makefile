.PHONY: seed-fetch seed-verify

seed-fetch: ## Download protocol PDFs (not committed) and verify all seed hashes
	python3 tools/seed.py fetch

seed-verify: ## Check every seed file against data/seed/manifest.json
	python3 tools/seed.py verify
