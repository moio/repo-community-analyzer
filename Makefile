.PHONY: all install lint format analyze-aws analyze-vsphere analyze-azure analyze-gcp analyze-all

# Variables
VENV_DIR = .venv
# Assuming dependencies are installed in the environment via 'make install'
PYTEST_CMD = uv run pytest -v -s
LINT_CMD = uv run flake8
FORMAT_CMD = uv run black .

all: analyze-all

install: $(VENV_DIR)
	uv pip install -e .[dev]

$(VENV_DIR):
	uv venv

lint: format
	$(LINT_CMD)

format:
	$(FORMAT_CMD)

analyze-aws:
	./contributor_analyzer.py https://github.com/kubernetes-sigs/cluster-api-provider-aws
	./issue_analyzer.py https://github.com/kubernetes-sigs/cluster-api-provider-aws

analyze-vsphere:
	./contributor_analyzer.py https://github.com/kubernetes-sigs/cluster-api-provider-vsphere
	./issue_analyzer.py https://github.com/kubernetes-sigs/cluster-api-provider-vsphere

analyze-azure:
	./contributor_analyzer.py https://github.com/kubernetes-sigs/cluster-api-provider-azure
	./issue_analyzer.py https://github.com/kubernetes-sigs/cluster-api-provider-azure

analyze-gcp:
	./contributor_analyzer.py https://github.com/kubernetes-sigs/cluster-api-provider-gcp
	./issue_analyzer.py https://github.com/kubernetes-sigs/cluster-api-provider-gcp

analyze-all: analyze-aws analyze-vsphere analyze-azure analyze-gcp
