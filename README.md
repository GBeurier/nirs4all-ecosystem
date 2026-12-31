# nirs4all-ecosystem

> **This repository is not a monorepo.** It is a *minimal* parent repository which groups
> projects from the **nirs4all** ecosystem in the form of **Git submodules**.
> Each project remains an **independent repository** (history, issues, releases and
> own access rights). This repository only **references a specific commit** of
> each; it does not contain their code.

See the [19 December SDK snapshot](snapshots/SDK_2026-12-19.md) for the
multimodal packages, split placement, workspace recovery and distribution
status. The [operation matrix](snapshots/SDK_2026-12-19.csv) lists each
checked case and expected refusal by client. The
[previous snapshot](snapshots/SDK_2026-12-18.md) covers Python 1.8.

## SDK 1.11.1 and neural regression

The [Linux CPU cohort](docs/contracts/release/cohort/sdk-1.11.1.n4a.json)
selects [DAG-ML 0.13.1](https://github.com/GBeurier/dag-ml/commit/bcee2a873537ac2422aa5969e12a28a9c1db3634),
Core 0.11.3 and [Python SDK 1.11.1](https://github.com/GBeurier/nirs4all/commit/87acc0cd602fc6a50ff788a458c905dfe6e8408e).
[Core 0.11.3 and R 0.12.1](https://github.com/GBeurier/nirs4all/commit/9af68db328ee9a5b9ad8277f7fe94a3a0f548f66)
share a release commit. The [unified submodule](nirs4all) also includes
the subsequent Conda recipe update.

The [shared conformance run](https://github.com/GBeurier/nirs4all/actions/runs/52989757715)
on that Core release commit passed 319 scenarios on each of Python, R, Rust, Octave and Node, plus 157
negative controls. The [neural exchange check](docs/CANDIDATE_COHORT.md#neural-regression-exchange)
separately compares predictions from a fitted PyTorch regressor across these hosts.

## SDK 1.11 source selection — December 2026

The [SDK manifest](docs/contracts/release/cohort/sdk-1.11.0.n4a.json)
selects the Linux CPU packages for the [candidate checks](docs/CANDIDATE_COHORT.md).
The [artifact graph](docs/contracts/release/ARTIFACT_GRAPH.md) tracks the
input revisions of the other products. The links below preserve the original
release sources. The current [nirs4all submodule](nirs4all) contains the
Python SDK at its root, Core in `core/` and R in `r/`. Each package keeps
its own release channel.

| Project | Version | Source |
| --- | --- | --- |
| Methods | 1.11.0 | [`936ffbbd`](https://github.com/GBeurier/nirs4all-methods/commit/936ffbbdb51cd3a0396040f57b9b39855d1947c2) |
| DAG-ML Data | 0.4.0 | [`105127a8`](https://github.com/GBeurier/dag-ml-data/commit/105127a8ba26187f06ad18c34ce9daa5bf0c3843) |
| DAG-ML | 0.13.0 | [`707138fb`](https://github.com/GBeurier/dag-ml/commit/707138fbca1a99f82ba74a10af4c21f22b3d2a3f) |
| Formats | 0.6.0 | [`58341c93`](https://github.com/GBeurier/nirs4all-formats/commit/58341c932117d5ed1738ffb1483fa0c11b3d857a) |
| IO | 0.8.0 | [`52b8e347`](https://github.com/GBeurier/nirs4all-io/commit/52b8e3471e75ba197cfaa2257210d21953c3bfe8) |
| Datasets | 0.5.0 | [`486b7b19`](https://github.com/GBeurier/nirs4all-datasets/commit/486b7b19d4069cd7fc6fe3eb107ceee89ff45464) |
| Core | 0.11.2 | [`f298a905`](https://github.com/GBeurier/nirs4all-core/commit/f298a90590a9ecaa4480df5fd8a1c81d18ca6b4c) |
| Python SDK | 1.11.0 | [`c2a3b567`](https://github.com/GBeurier/nirs4all/commit/c2a3b567f10806baa32ce0227be9aaeb8f66a046) |
| R | 0.12.0 | [`57385c90`](https://github.com/GBeurier/nirs4all-r/commit/57385c90267c8f7af73c58bb45de023f537e540f) |
| Recipes | 0.3.0 | [`03d9ef07`](https://github.com/GBeurier/nirs4all-recipes/commit/03d9ef07bf4b8f4470e5905d18cf6e95464047dd) |
| Providers | 0.4.0 | [`3b65c0c9`](https://github.com/GBeurier/nirs4all-providers/commit/3b65c0c91edc5477d020b5ca7f2e3af762254e78) |
| UI | 0.4.1 | [`314ae0ce`](https://github.com/GBeurier/nirs4all-ui/commit/314ae0cea89217835be95562255640b78acb97a5) |
| Web | 0.8.0 | [`0e027e95`](https://github.com/GBeurier/nirs4all-web/commit/0e027e955f3c3fa32dcebff13b8a1fa39ef431be) |
| Preflight | 0.4.0 | [`24533b4c`](https://github.com/GBeurier/nirs4all-preflight/commit/24533b4c405d4cfdfa3f22aa601295af66426360) |
| Domains | 0.3.0 (native source prerelease) | [`5d4fd08a`](https://github.com/dcornet/nirs4all-domains/commit/5d4fd08af7a9c035c9f4c21d17f18651504e952a) |
| Quali | 0.3.0 | [`6f41dfb9`](https://github.com/GBeurier/nirs4all-quality/commit/6f41dfb9704ffe957819700b99752a0842d5a568) |
| Device | 0.3.0 | [`dc6d893f`](https://github.com/GBeurier/nirs4all-device/commit/dc6d893f93007c1f18e1a6c307dc912471d10b00) |
| Arena | 0.2.0 | [`b10fb71b`](https://github.com/GBeurier/nirs4all-benchmarks/commit/b10fb71bda0d4d3208830d6cca55d9ce3e8fa888) |
| Cluster | 0.2.0 | [`5bfe8c11`](https://github.com/GBeurier/nirs4all-cluster/commit/5bfe8c110804c97049a97cd2971f55defa4f0b00) |

The [shared host run](https://github.com/GBeurier/nirs4all-core/actions/runs/52838639571)
checked 319 scenarios on Python, R, Octave, Node and Rust. Installed-package
checks and product deployments have their own scope. [Web](https://web.nirs4all.org/)
0.8.0 bundles Core 0.11.0 and UI 0.4.1. Python SDK 1.11.0 requires Core
0.11.1 or later in the 0.11 series. Studio retains its independent release cycle.

The [Domains native profile](https://github.com/dcornet/nirs4all-domains/blob/5d4fd08af7a9c035c9f4c21d17f18651504e952a/docs/INTEGRATION.md)
uses Core 0.11.1 for new fits and Preflight 0.4 for native qualification.
Its F4.3 browser and browser reference programs retain Preflight 0.3 and
Methods 1.5.1. Strict numerical parity remains unqualified with the same
seven mismatches on Linux and four on Windows as in Domains 0.2.0.

The November [aggregation manifest](docs/contracts/release/aggregation-manifest.n4a.json),
[generated lock](docs/contracts/release/aggregation-lock.n4a.lock.json),
[surface matrix](docs/contracts/release/public-v1-surface-matrix.n4a.json) and
[native ledger](docs/contracts/release/native-capability-ledger.v1.json)
retain their recorded profiles. The earlier end-to-end plans depend on
scripts retired in the December Core and SDK sources. Their historical
evidence does not qualify those paths on SDK 1.11.

## Historical owner cohort — November 2026

The 19–20 November source cohort selects these immutable published releases:

| Owner | Version | Selected source |
| --- | --- | --- |
| Methods | 1.5.1 | [`25041f88`](https://github.com/GBeurier/nirs4all-methods/releases/tag/v1.5.1) |
| DAG-ML | 0.5.0 | [`d3608565`](https://github.com/GBeurier/dag-ml/releases/tag/v0.5.0) |
| DMD | 0.2.17 | [`854d5beb`](https://github.com/GBeurier/dag-ml-data/releases/tag/v0.2.17) |
| Formats | 0.2.19 | [`5499372e`](https://github.com/GBeurier/nirs4all-formats/releases/tag/v0.2.19) |
| IO | 0.3.8 | [`ce82e0ac`](https://github.com/GBeurier/nirs4all-io/releases/tag/v0.3.8) |
| Core | 0.6.1 | [`d82bea70`](https://github.com/GBeurier/nirs4all-core/releases/tag/v0.6.1) |
| Datasets | 0.3.23 | [`c8aef1ec`](https://github.com/GBeurier/nirs4all-datasets/releases/tag/v0.3.23) |

The lock and owner gitlinks select source; the packages' artifacts, native
profiles and consumer qualification remain separate evidence. Core's Rust
aggregate retains its declared owner dependencies; selecting newer IO or
Datasets source here does not replace Core's compiled dependencies. The native
ledger names the actual Core 0.6.1 Windows storage-write receipt. The
[Python SDK 1.6.1](https://github.com/GBeurier/nirs4all/releases/tag/1.6.1),
[Studio 0.19.2](https://github.com/GBeurier/nirs4all-studio/releases/tag/0.19.2) and
[Web](https://web.nirs4all.org/) follow their independent release gates.
R-universe registry source selection and served platform propagation are also
separate; an updated registry does not establish a completed binary build.

Providers **0.2.12** is public from
[`93cf8381`](https://github.com/GBeurier/nirs4all-providers/commit/93cf8381de15adff54d30255da295666f8deb096),
and Papers **0.2.5** is public from
[`3ba64e79`](https://github.com/GBeurier/nirs4all-papers/commit/3ba64e79e8e7b6950f5628c6ba34d42474338b94).
Their selected source references are included in this parent; this does not assert
that their current Main branches or public sites have been updated.
R **0.8.0** is the independent `nirs4all-r` product, selected from
[`d1d7517c`](https://github.com/GBeurier/nirs4all-r/releases/tag/v0.8.0).
Its selected R-universe source, Linux, macOS ARM and Windows archives are served
with matching versions and source identities; archive checks are separate from
local runtime execution. Methods/pls4all1.5.1, IO0.3.8 and Datasets0.3.22
R-universe archives were checked in the same platform cohort.
Web **0.6.0** is deployed at [web.nirs4all.org](https://web.nirs4all.org/):
the served build supports direct original-publisher acquisition through the
Datasets/IO owners. Public imports stay in browser session memory.
Studio **0.19.2** adopts the public SDK 1.6.1 and its qualified native cohort.
Installer channels publish independently after their own packaged runtime gates;
the release page lists the artifacts actually available. Source selection does
not assert availability or qualification of every platform.
Studio GUI migration remains outside this source update.

Domains **0.2.0** is an explicitly qualified native Rust/Python source prerelease,
selected from [`477f47de`](https://github.com/dcornet/nirs4all-domains/releases/tag/v0.2.0).
Its native cohort adopts Preflight 0.3.0, Methods 1.5.1 and DAG-ML 0.5.0.
The native scientific and Python gates passed. The entire browser cohort remains
**unqualified**: its strict numerical gate retains the existing seven Ubuntu and
four Windows failures from the separately accepted F4.3 Main integration.
The failure fields and values are unchanged; all 3,237,280 compared Linux
native/WASM report numeric values are bit-identical to that accepted baseline.
Passing browser lifecycle/export checks do not qualify numerical parity.
The prerelease and [integration PR](https://github.com/dcornet/nirs4all-domains/pull/21)
record these limits; no PyPI or crates publication is asserted.
Domains is not an aggregation-lock member.

The [2026.07 profile](docs/contracts/release/history/2026.07-refactor/aggregation-lock.n4a.lock.json)
is retained as historical provenance and is not the active CI selection.

## Historical public cohort — 3 November 2026

The following records the publication state on 3 November. Its versions, source
pins and deployment descriptions are historical, not the current integration status.

Python SDK **1.4.15**, Core **0.4.7**, DAG-ML **0.3.44**, Data **0.2.16**,
Formats **0.2.14**, Methods **1.3.14**, IO **0.2.14**, Datasets **0.3.18**,
UI **0.2.1**, Web **0.5.0**, Benchmarks **0.1.9**,
Repository **0.1.13**, Cluster **0.1.5** and Tools **0.0.8** are published.
R **0.7.4** is pinned to its tag and served by R-universe.
[Studio 0.15.10](https://github.com/GBeurier/nirs4all-studio/releases/tag/0.15.10)
has public Linux, Windows, macOS ARM and macOS Intel installers and checksums.
[Preflight 0.1.6](https://github.com/GBeurier/nirs4all-preflight/releases/tag/v0.1.6)
and [Domains v0.1.0-alpha.17](https://github.com/dcornet/nirs4all-domains/releases/tag/v0.1.0-alpha.17)
join the public submodules; Domains remains an alpha prerelease.
Quality **0.0.6** was published separately and its submodule tracks the current
publication head. Providers **0.2.11** and Device **0.1.1** are also pinned to
their published release tags. The website tracks its current publication head;
the cockpit snapshot follows the completed collect and Pages deployment.
The full restorable state (every pin, registry version, Studio runtime identity and
open item) is frozen in [snapshots/ECOSYSTEM_2026-11-03.md](snapshots/ECOSYSTEM_2026-11-03.md).

The **8 October** local qualification passed **11/11 scenarios and 70 artifacts**;
the [published evidence ledger](docs/contracts/e2e/latest-runtime-evidence-ledger.n4a.json)
preserves those sources, numerical tolerances and local performance results,
without the legacy-converter scenario retired with `nirs4all-tools` on 19 December 2026.
Python/DAG refit predictions matched; browser predictions met their declared
tolerance. Cross-validation metrics were not asserted identical. This cohort
update preserves that historical evidence; it does not record a new scientific
qualification of the November releases.

The [common guide and Legacy Python documentation](https://gbeurier.github.io/nirs4all/)
are public. Existing Read the Docs routes redirect there; a new native RTD build
requires RTD to remove its administrative block. The
[public cockpit](https://cockpit.nirs4all.org/) tracks registry and deployment
state. Full scientific E2E and performance qualification runs locally;
hosted workflows package and verify deliveries, with short platform UI checks.

## Projects referenced

| Submodule | Tracked branch | Visibility |
| --- | --- | --- |
| `nirs4all-aom` | `main` | public |
| `dag-ml` | `main` | public |
| `dag-ml-data` | `main` | public |
| `nirs4all-benchmarks` | `main` | public |
| `nirs4all-recipes` | `main` | public |
| `nirs4all` | `main` | public Python SDK, portable Core and R package |
| `nirs4all-studio` | `main` | public |
| `nirs4all-web` | `main` | public client-side-only browser/WASM app |
| `nirs4all-quality` | `main` | public client-side-only NIRS lab quality app |
| `nirs4all-device` | `main` | public phone/tablet spectrometer workbench |
| `nirs4all-providers` | `main` | public provider/client contracts and Python client |
| `nirs4all-ui` | `main` | public shared Studio/Web React components |
| `nirs4all-cockpit` | `main` | public release/status cockpit |
| `nirs4all-org` | `main` | public |
| `nirs4all-papers` | `main` | public |
| `nirs4all-preflight` | `main` | public preflight checks |
| `nirs4all-domains` | `main` | public domain packages (alpha; dcornet) |
| `nirs4all-formats` | `main` | public |
| `nirs4all-io` | `main` | public |
| `nirs4all-methods` | `main` | public |
| `nirs4all-datasets` | `main` | public |
| `nirs4all-cluster` | `main` | public |

> **`nirs4all-formats`vs`nirs4all-io`.** Reading responsibilities of
> files and assembly of datasets have been separated: > - **`nirs4all-formats`** (formerly`nirs4all-io`): Rust library of
> *readers* of spectroscopic files (read only, ~45 formats). > - **`nirs4all-io`** (new): *assembly bridge* of datasets
> (resolution → inference → configuration → materialization). Python in phase 1
> (`SpectroDataset`compatible), Rust in phase 2 (`dag-ml-data`compatible). > It consumes`nirs4all-formats`for reading files.

## Release topology notes

- Core owns the portable aggregate in `nirs4all/core`. The R host lives in `nirs4all/r`.
- The active aggregation lock is narrower than the product matrix. CI materializes
  its exact commits and validates the manifest/lock, surface matrix and evidence-bound
  native ledger. Parent source gitlinks do not replace that selected-member gate.
- Runtime dependency artifacts follow the selected owners' manifests and exact pins;
  a newer source gitlink does not silently upgrade a consumed artifact. See the
  [distribution note](docs/RELEASE_DISTRIBUTION_MATRIX.md) for scope and checks.
- Select affected package builds, product assemblies and runtime tests with the
  [artifact release graph](docs/contracts/release/ARTIFACT_GRAPH.md). The graph
  planner reports reusable baseline inputs and the work needed for a clean qualification.
- Test unreleased commits across the whole chain before releasing any of them with a
  [candidate cohort](docs/CANDIDATE_COHORT.md) (`scripts/n4a_cohort.py`): one run builds
  the chain from source and names the first broken layer; its release plan tags only
  the tested commits, in dependency order.
- `nirs4all-web` is the **client-side-only** browser/WASM product surface. Its release surface must not imply a Python server or Python parity proof by itself.
- `nirs4all-quality` is a **client-side-only** browser/WASM quality workflow surface built from the same core/UI direction; it is tracked publicly because the cockpit links and monitors it.
- `nirs4all-device` is a **phone/tablet spectrometer workbench** surface. The cockpit tracks its public Pages app and GitHub Android debug APK; these do not claim production-store delivery or hardware validation.
- `nirs4all-ui` is a shared React component and pure TypeScript view-model package consumed by product surfaces such as Studio/Web. It is accounted for as a public release surface outside the aggregation lock, not as a backend, parser, persistence, ML, or parity-proof surface.
- `nirs4all-providers` is a separately published Python client (`GBeurier/nirs4all-providers`), but the canonical provider surface for core/R/WASM/native consumers remains the neutral contracts under `docs/contracts/providers/`.
- `nirs4all-org` and `nirs4all-cockpit` are publication surfaces outside the aggregation lock. They should be accounted for as public release surfaces, not as aggregate-core lock members.
- Required scientific checks report actual failures and skips. R product qualification follows `nirs4all/r` and its declared native prerequisites; a missing R runtime is not green evidence. Package and source accounting do not qualify an operation.

## Cloner

Full clone (parent + submodule contents):

```bash
git clone --recurse-submodules git@github.com:GBeurier/nirs4all-ecosystem.git
```

Initialize the submodules after a simple clone:

```bash
git submodule update --init --recursive
```

### Partial pull

This parent repository references only public submodules. To initialize a subset
of the ecosystem, target the desired paths:

```bash
git submodule update --init nirs4all nirs4all-formats nirs4all-io   # exemple
```

## To update

Bring all submodules to the last commit of their tracked branch:

```bash
git submodule update --remote --merge
```

Global status of all submodules:

```bash
git submodule foreach 'git status --short'
```

## Freeze state

After a`git submodule update --remote --merge`, the submodule pointers have
moved locally but **are not fixed**. To freeze the state in the repository
parent, you must **commit the pointers**:

```bash
git add .
git commit -m "Update submodule pointers"
git push
```

## Script

```bash
./pull-all.sh   # updates the parent, (re)initializes, then synchronizes the submodules
```

## License

`nirs4all-ecosystem` is a meta-repository of git submodules: **each submodule carries its own license**
(see that project). This repository's own glue (README, scripts, CI) is dual-licensed open-source —
**`CeCILL-2.1 OR AGPL-3.0-or-later`** — with an optional **commercial license** (for any commercial use,
contact <nirs4all-admin@cirad.fr>). See [`LICENSING.md`](LICENSING.md) and [`LICENSES/`](LICENSES/).
