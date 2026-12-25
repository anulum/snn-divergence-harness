<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SNN-DIVERGENCE-HARNESS — repository foundation
-->

# Changelog

## [Unreleased]

- Host the `snn_divergence_harness.oracle.v1` and `snn_divergence_harness.report.v1` wire schemas under `schemas/`, as their reviewed designs with the identifier in the `urn:gotm:schema:` namespace. `tools/divergence_schema.py` validates a record's exact bytes against the selected schema offline: strict JSON first (UTF-8, no repeated member, no NaN or Infinity, no lone surrogate, integers within the IEEE 754 safe range, finite numbers, at most 4 MiB and 64 levels), then Draft 2020-12 with the schema checked against its SHA-256 pin. Every issue is located and worded by the tool, never by the parser or the record, and no input makes it raise. As a program it prints one canonical JSON object and exits 0, 1, 2 or 3. The design has no vector specification for these schemas, so the fixtures are authored from them, each case with its exact expected issues. This is structural validation only; no comparison is run.
- Align the development lock and six workflow bootstraps with uv 0.13.4, certifi 2026.10.19 and virtualenv 21.14.9. Keep the existing local Python build distinct from the newer build selected during a fresh bootstrap.
- Use the shared uv package cache in local development instructions.

### Security

- The CodeQL analysis uses the command-line tool 2.27.7 instead of 2.27.2, which fixes GHSA-xxjw-29hm-5vc9. The workflow passes no credential to the tool. It downloads the Python bundle, 111 MB instead of 693 MB.
- The development lock moves virtualenv to 21.14.13, which fixes PYSEC-2026-4402 (GHSA-cx6f-vjhg-g3cc, CVE-2026-115586): its bash activation script could copy an unescaped `--prompt` value into PS1. virtualenv is a transitive development tool only. The dependency receipt records the new wheel, its metadata and the dependency edge that selects it, and every pinned digest follows the changed files. No other package moves.

- Began the local repository foundation and documented the planned comparison, driver, evidence and replay boundaries.
- Added project governance, attribution and contribution material.
- Added source-selected metadata validation through the public API, command and Make target, with dedicated behavioural tests and native API documentation.
- Added actual source-attribution checks and dedicated tests, including exact JSON sidecars and original licence/branding bytes.
- Refused a different executing Python runtime even when the supplied metadata declares the selected version.
- Added source-selected native tool installation and read-only verification through Make, public API/CLI, local hooks and dedicated real-archive tests.
- Added exact selected tooling-input and installed dependency metadata alignment, with direct/transitive source and licence records, API/CLI/Make/hooks and dedicated installation tests.
- Added selected documentation configuration checks before the native build and read-only source/rendered content, links, anchors and API inspection afterward.
- Added deterministic exclusive capability-inventory generation and independent actual source-tree/Git-index verification.
- Added finite named preflight orchestration, explicit not_run outcomes and actual CI/audit/hook/environment-inventory commands.
- Added dedicated real inventory and orchestration tests, source-selected working-tree secret projection, native API documentation and development-ecosystem update configuration.
- Documented the implemented validation components and their actual trust boundaries separately from the planned model runtime.
- Constrained isolated source-build dependencies with the selected hash-locked development graph in local and prepared CI bootstrap commands.
- The development lock moves filelock from 4.2.1 to 4.3.0, which fixes the 30 security advisories pip-audit reports for 4.2.1 (filelock is a development tool dependency). The dependency receipt records what moved, and every pinned digest follows the changed files.
- The dependency chain is up to date: the development lock moves babel to 2.19.0, backrefs to 8.3.3, cachecontrol to 0.15.0, certifi to 2026.11.20, chardet to 7.8.0, charset-normalizer to 3.5.3, click to 8.5.1, cyclonedx-bom to 9.0.2, cyclonedx-python-lib to 11.14.0, distlib to 0.4.5, filelock to 4.7.0, griffelib to 2.5.0, idna to 3.22, iniconfig to 2.3.1, jsonpointer to 3.13, librt to 0.17.0, lxml to 6.2.1, markdown-it-py to 4.4.0, markupsafe to 3.0.4, mkdocs-autorefs to 1.4.5, mkdocs-material to 9.8.3, mkdocstrings-python to 2.0.12, msgpack to 1.2.4, mypy to 2.5.0, mypy-extensions to 1.2.0, nodeenv to 1.12.0, packaging to 26.4, pip to 26.3.1, platformdirs to 4.16.0, pluggy to 1.7.0, pre-commit to 4.7.0, py-serializable to 2.2.0, pygments to 2.21.1, pymdown-extensions to 14.0.1, pyparsing to 3.3.4, pytest to 9.2.0, pytest-xdist to 3.9.0, python-dateutil to 4.0.0, python-discovery to 1.9.16, pyyaml to 6.0.5, reuse to 6.3.0, rpds-py to 2026.12.2, ruff to 0.17.8, stevedore to 5.10.0, tomli to 2.5.0, tomlkit to 0.15.3, types-jsonschema to 4.26.0.20261224, types-markdown to 3.11.4.20261223, types-pyyaml to 6.0.12.20261223, tzdata to 2026.6, urllib3 to 2.8.1, uv to 0.14.0, virtualenv to 21.19.0, watchdog to 7.1.1 and zizmor to 1.33.1 and adds ast-serialize 0.13.1; the workflows pin actions/upload-pages-artifact at v5.0.1 and github/codeql-action at v4.39.7; CI installs uv 0.14.0, the locked version. urllib3 2.8.1 fixes four published advisories: GHSA-rhw4-jf8v-p749, GHSA-8qhf-47q9-4g2j and GHSA-3964-798m-7ccq (high) and GHSA-c576-wqhc-7pm8 (medium). The same lock fixes the published advisories of filelock, lxml, mkdocs-material, msgpack, platformdirs, pymdown-extensions, python-discovery, uv and virtualenv, 33 with those of urllib3, 9 of them high. Those of mkdocs-material concern its privacy plugin, which this repository does not use. All of them are development tools. The dependency and workflow receipts record what moved, and every pinned digest follows the changed files.

### Changed

- The development interpreter moves from CPython 3.13.16 to 3.13.18, and the supported range starts there. The interpreter that the tests must see refused moves from 3.12.14 to 3.12.16.
- The Scorecard analysis uses the action's image 2.6.0 instead of 2.5.0, with Scorecard 5.7.0.
- The archive metadata titles the record "SC NEUROMORPHIC COMPUTING SYSTEMS SNN Divergence Harness", so it names the group the repository belongs to; only the title changes.
- The open Dependabot updates are adopted: the development lock moves coverage to 7.17.3, markdown to 3.11.3, ruff to 0.17.6, types-jsonschema to 4.26.0.20261006 and types-markdown to 3.11.3.20261108; the rejection lock moves coverage to 7.17.3; the workflows pin astral-sh/setup-uv at v10.4.0 and github/codeql-action at v4.39.5. The dependency and workflow receipts record what moved, and every pinned digest follows the changed files.
- The README shows the repository's header image, one badge block (CI, GitHub Sponsors, Buy Me a Coffee, the licence, REUSE, OpenSSF Best Practices), the group map linking `docs/ecosystem.md`, the page the group shares, a Standards section, and the PROTOSCIENCE, ANULUM and Fortis Studio logos at fixed heights; the brand marks are kept in `docs/assets/brand/`. `COMPLIANCE.md` and `PRACTICES.md` state, from measured facts, the standards and practices the repository implements and those planned.
- The brand marks and logos are the shared brand kit's files: their metadata is the house set (title, author, description, copyright, comment) with no tool name, and every repository of every group carries the same bytes. The decoded images are unchanged. The ANULUM logo, the Fortis Studio logo and the ANULUM company logo are owner-supplied marks like the others: `REUSE.toml` places them under `LicenseRef-Owner-Supplied-Emblem` instead of the repository licence, and that licence text names them. Every pinned size and digest follows.
- The source release v0.1.0 is archived on Zenodo. The README shows its DOI (10.5281/zenodo.24989077, all versions), `CITATION.cff` carries the version, the release date and both DOIs, and `COMPLIANCE.md` marks Semantic Versioning as implemented. The documentation policy accepts this one DOI and still refuses every other.
- The open Dependabot updates are adopted: the development lock moves coverage to 7.18.0, griffelib to 2.4.1, markdown to 3.11.4, mkdocstrings to 1.0.8, mkdocstrings-python to 2.0.11, pyyaml to 6.0.4 and types-markdown to 3.11.4.20261128; the rejection lock moves coverage to 7.18.0; the workflows pin astral-sh/setup-uv at v10.4.2. The dependency and workflow receipts record what moved, and every pinned digest follows the changed files.
- The open Dependabot updates are adopted: the development lock moves types-markdown to 3.11.4.20261206. The dependency receipt records what moved, and every pinned digest follows the changed files.
- `codemeta.json` describes the repository in the CodeMeta vocabulary: name, version, DOI, licence, author, repository and keywords, read from `CITATION.cff`, `.zenodo.json` and `repository-domain.json`. A test fails when the files disagree, and the repository policy requires the file and its licence sidecar.
- The documentation workflow publishes the validated documentation on GitHub Pages. Its validation job keeps read-only permissions and uploads the site it built; a new `pages` job, run only for a push to `main`, deploys that site with the pinned `actions/deploy-pages` and is the only job that holds `pages: write` and `id-token: write`. The workflow policy admits exactly that job and that upload, and refuses any other permission, environment, trigger, runner, action pin or input; `workflow-provenance.json` records both actions.
- The dependency chain is up to date: the development lock moves markdown to 3.11.5. The dependency receipt records what moved, and every pinned digest follows the changed files.
