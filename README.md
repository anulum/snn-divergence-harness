<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SNN-DIVERGENCE-HARNESS — repository foundation
-->

<p align="center">
  <img src="docs/assets/snn-divergence-harness_header.png" width="1280" alt="SNN Divergence Harness: Versioned wire schemas and bounded-read offline validators for divergence reports, format conversion, stimulus manifests and event-data quality reports">
</p>

# SNN Divergence Harness

[![Repository correctness](https://github.com/anulum/snn-divergence-harness/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/anulum/snn-divergence-harness/actions/workflows/ci.yml)
[![Sponsor](https://img.shields.io/badge/Sponsor-GitHub%20Sponsors-ea4aaa?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/anulum)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-anulum-ffdd00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/anulum)
[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)](https://www.gnu.org/licenses/agpl-3.0)
[![REUSE status](https://api.reuse.software/badge/github.com/anulum/snn-divergence-harness)](https://api.reuse.software/info/github.com/anulum/snn-divergence-harness)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/17641/badge)](https://www.bestpractices.dev/projects/17641)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24989077.svg)](https://doi.org/10.5281/zenodo.24989077)

SNN Divergence Harness is being built to locate and explain differences between spiking-model executions. The repository currently contains seven repository controls covering metadata, attribution, workflows, dependency alignment, documentation, capability inventory and preflight orchestration, plus a selected native-tool bootstrap. Their full foundation qualification remains in progress. It has no executable model driver, installed package, public run command or qualified numerical result.

SNN Divergence Harness is part of the **SC Neuromorphic Computing Systems** group (SC-NEUROMORPHIC-COMPUTING-SYSTEMS). The [group and project map](docs/ecosystem.md), shared by every repository of the group, shows the whole programme and where this repository sits in it.

<p align="center">
  <a href="docs/ecosystem.md"><img src="docs/assets/sc_neurocore_group_map.svg" width="960" alt="Group map of the SC Neuromorphic Computing Systems programme: every repository and where it sits"></a>
</p>

The intended workflow binds the complete model, input, source versions, execution lane and comparison method before running either subject. It retains every attempt, compares the complete required output population and produces a result whose assumptions, limitations and source references remain visible. A reducer must preserve the admitted divergence and support a fresh replay.

Planned lanes cover deterministic discrete, deterministic floating and statistical comparisons. Statistical equivalence requires a preselected family allocation and independently established joint power; a favourable single run or failed rejection cannot establish equivalence. The planned seven external framework drivers each need their own compatible, pinned environment and real execution evidence.

See [architecture](ARCHITECTURE.md), [validation status](VALIDATION.md), [planned capabilities](ROADMAP.md) and [contribution requirements](CONTRIBUTING.md).

## Licence and contact

Source is licensed under [AGPL-3.0-or-later](LICENSE). Commercial licensing is available from Miroslav Šotek, ANULUM: protoscience@anulum.li. See [NOTICE.md](NOTICE.md) for attribution and third-party rights. No hosted service, benchmark or device qualification is advertised.

<!-- standards:start -->
<!-- tier0v2:hand-written pending-regeneration -->
## Standards

**Implements:** REUSE · SPDX 2.1 · CycloneDX 1.6 · CFF 1.2.0 · OpenSSF Best Practices (passing)

**Practices:** typed (mypy strict) · tested with 100 % statement and branch coverage · CodeQL · Bandit · Gitleaks · dependency-audited · hash-locked dependencies · independently reviewed. Details in [PRACTICES.md](PRACTICES.md); full statement with evidence in [COMPLIANCE.md](COMPLIANCE.md).
<!-- standards:end -->

<p align="center">
  <a href="https://www.anulum.li">
    <img src="docs/assets/protoscience_logo.png" height="44" alt="PROTOSCIENCE">
  </a>
  <br><br>
  <a href="https://www.anulum.li">
    <img src="docs/assets/brand/anulum_aaa_transparent.png" height="70" alt="ANULUM">
  </a>
  &nbsp;&nbsp;&nbsp;&nbsp;
  <a href="https://www.anulum.li">
    <img src="docs/assets/fortis_studio_logo.jpg" height="70" alt="Fortis Studio">
  </a>
  <br>
  <em>Developed by <a href="https://www.anulum.li">ANULUM</a> / Fortis Studio under PROTOSCIENCE</em>
</p>

The following owner reservation was added to this repository on 2026-10-20.

## Text and data mining reservation

The rightsholder, Miroslav Šotek (ANULUM), expressly reserves the use of the
works in this repository for text and data mining, including the collection of
this content for, and its use in, training, fine-tuning or evaluating machine
learning and artificial intelligence models, in accordance with Article 4(3) of
Directive (EU) 2019/790 and the national provisions transposing it.

No permission for such use has been granted beyond what the licence in
`LICENSE` grants. This reservation does not change that licence: uses the
licence permits remain permitted on its terms, including its attribution and
share-alike conditions.

Reservation made on 2026-10-19. Requests for permission: contact the
rightsholder through the contact listed in this repository.
