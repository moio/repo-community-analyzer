# Repo Community Analyzer

This project provides two scripts to analyze the community of a GitHub repository:

- `issue_analyzer.py`: Analyzes the issue trends of a repository.
- `contributor_analyzer.py`: Analyzes the contributor trends of a repository.

This project was originally created to analyze the community of the main Cluster API provider repositories.

## Usage

**Note:** These scripts use `uv` to manage dependencies and run. You will need to have `uv` installed to run them. You can find installation instructions here: https://github.com/astral-sh/uv

To use the scripts, you will need a GitHub personal access token. You can create one by following the instructions here: https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/creating-a-personal-access-token

Once you have a token, you need to set it as an environment variable:

```sh
export GITHUB_TOKEN=<your_token>
```

### Issue Analyzer

To analyze the issue trends of a repository, run the `issue_analyzer.py` script with the URL of the repository:

```sh
./issue_analyzer.py https://github.com/owner/repo
```

This will generate a PNG chart and a CSV file with the issue data.

To display the chart in an interactive window, use the `--show-chart` flag:

```sh
./issue_analyzer.py https://github.com/owner/repo --show-chart
```

### Contributor Analyzer

To analyze the contributor trends of a repository, run the `contributor_analyzer.py` script with the URL of the repository:

```sh
./contributor_analyzer.py https://github.com/owner/repo
```

This will generate a PNG chart and a CSV file with the contributor data.

To display the chart in an interactive window, use the `--show-chart` flag:

```sh
./contributor_analyzer.py https://github.com/owner/repo --show-chart
```

### Analyzing Cluster API provider repos

This project was originally created to analyze the main Cluster API provider repositories. You can use the following `make` targets to analyze them:

- `make analyze-aws`: Analyzes the `kubernetes-sigs/cluster-api-provider-aws` repository.
- `make analyze-vsphere`: Analyzes the `kubernetes-sigs/cluster-api-provider-vsphere` repository.
- `make analyze-azure`: Analyzes the `kubernetes-sigs/cluster-api-provider-azure` repository.
- `make analyze-gcp`: Analyzes the `kubernetes-sigs/cluster-api-provider-gcp` repository.
- `make analyze-all`: Analyzes all of the above repositories. This is the default target.

## Development

For development instructions, please see [HACKING.md](HACKING.md).
