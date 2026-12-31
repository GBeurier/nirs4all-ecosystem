# Candidate cohorts: test the chain before releasing it

A *candidate cohort* names, for each member of the dependency chain, the source
to test: a commit, a branch, a local working tree, or the published release.
`scripts/n4a_cohort.py` assembles that cohort from source without publishing
anything and runs the chain's gates in one go, from cheap to expensive, then
says which layer broke first. Once a cohort is green, `release-plan` prints the
ordered release of exactly the tested commits.

Chain order (the order of the summary and of releases): Methods, Formats,
DAG-ML-Data, IO, DAG-ML, Core, SDK, Studio, Web.

## Files

| File | Role |
| --- | --- |
| `scripts/n4a_cohort.py` | `init`, `run`, `summary`, `release-plan`. |
| `scripts/n4a_cohort_studio_e2e.py` | One real Studio run on the cohort (called by the Studio gate). |
| `docs/contracts/release/cohort/members.n4a.json` | Reviewed recipes (`n4a.cohort-members/v1`): per member its Python projects, native build, published packages, release tags and gates. Version sources come from `aggregation-manifest.n4a.json` for its components. |
| `docs/contracts/release/cohort/*.n4a.json` | Reviewed cohort manifests (`n4a.candidate-cohort/v1`), such as `acceptance-20261118.n4a.json`. |
| `.github/workflows/candidate-cohort.yml` | The same run on a hosted Linux runner. |

## Manifest

```json
{
  "schema_version": "n4a.candidate-cohort/v1",
  "cohort_id": "io-fix",
  "python": "3.11",
  "tier": "fast",
  "pin_alignment": "refuse",
  "members": {
    "io": "path:../_worktrees/2026-11-18-io-partial-targets",
    "dag_ml": {"ref": "fix/standard-scale-ddof-20261118"},
    "core": {"ref": "cbef8977ec7381e96d7611602783a308f6eaa94e", "note": "PR #26"},
    "methods": {"ref": "published", "native_ref": "50b307dd2fc76c0a04ff06e83c316d408c19fc68"}
  }
}
```

- A member is `published` unless listed. `ref` is a 40-hex commit, a branch or
  tag (resolved once and recorded), or `path:<dir>` (a working tree, including
  uncommitted files; relative to the manifest). `source` optionally names the
  repository to read commits from; the default is the sibling checkout, then
  GitHub. Sources are read with `git ls-tree`/`git cat-file` and copied into
  the build root, so member checkouts are never modified. Set `expected_commit`
  alongside `ref` to refuse a source ref that no longer resolves to its reviewed
  commit. Use fully qualified `refs/tags/…` names for the tagged source cohort.
- New `core` and `sdk` refs both select `GBeurier/nirs4all`. For example,
  `--set core=main --set sdk=main` reads Core from `core/` and Python from
  the repository root. For local candidates, point both `path:` values at the
  repository root. Separate snapshots allow different commits, each with
  its own `r/` package and root workflows. These gates do not qualify R.
  The reviewed pre-merge Core commits listed in `members.n4a.json` retain
  their original source repository. The release plan uses the Rust, Python, npm
  and MATLAB/Octave package versions for their respective Core tags.
  MATLAB/Octave ships as a GitHub release asset.
- `published` installs the release the product ships: when Studio is a source
  member, a published Python member comes from PyPI at Studio's exact `install`
  version (`recommended-config.json`, `required` block), so the cohort tests the
  environment users get. `version` pins another release explicitly.
  `published:latest` opts into the newest release within Studio's declared
  `range` instead (it cannot be combined with `version`); for example
  `--set sdk=published:latest`, or `published:latest` in a workflow dispatch
  input.
- Published Methods still provides the native library to Rust consumers:
  `native_ref` names its runtime commit (default: the cohort Core's
  `compat/upstreams.toml`). Methods Python wheels are not built from source;
  a Methods source ref must say `"python": "published"` explicitly.
- `pin_alignment`: Cargo's `[patch]` applies only when the cohort version
  satisfies the consumer's requirement. With `refuse` (default) the run stops
  and lists every requirement that would make Cargo silently keep the registry
  version. With `align`, those requirements are rewritten to the cohort version
  in the build root only and reported; a release plan then refuses until the
  consumers commit those pin updates. When Cargo's existing lock prefers a
  different registry version of an admitted cohort crate, the runner selects
  the cohort version with a targeted update in the build root before compiling.
  After every Cargo gate the consumer's lockfile is checked: a cohort crate still resolved from crates.io fails the
  gate with `PATCH IGNORED`.

## Local loop

```bash
cd nirs4all-ecosystem
# Everything published except the IO working tree you are editing:
python3 scripts/n4a_cohort.py run --set io=path:../_worktrees/my-io-fix --set core=path:../_worktrees/my-core
# A reviewed cohort:
python3 scripts/n4a_cohort.py run --manifest docs/contracts/release/cohort/acceptance-20261118.n4a.json
# Start a manifest from sibling working trees:
python3 scripts/n4a_cohort.py init --out /tmp/cohort.json --from-siblings io core
python3 scripts/n4a_cohort.py summary            # reprint the latest summary
```

Everything lands in one build root (`--build-root`, `N4A_COHORT_BUILD_ROOT`,
default `<workspace>/_cohort-build`): `src/<repository>` snapshots laid out like
the workspace (with this runner as `src/nirs4all-ecosystem`, so member tooling
that looks for sibling checkouts finds the cohort, never other working trees), one
`.cargo/config.toml` holding the generated `[patch.crates-io]`, one shared
`target/` (dev profile with line tables only), `wheels/`, a uv cache, one
CPython 3.11 environment `env/` and `runs/<id>/` with `report.json` and a log
per step. The tool stops a large build when less than 15 GB is free
(`N4A_COHORT_MIN_FREE_GB`). Delete the build root to reclaim the space.

Steps:

1. Sources: only files whose content changed are rewritten, so Cargo and the
   wheel builds recompile only what changed.
2. Pins: requirement check, patch generation, optional alignment.
3. Native: `cmake --preset dev-release --target n4m_c` for libn4m, then an ABI
   check against the n4m crate in the graph and Studio's
   `scripts/native-runtime-contract.cjs`.
4. Wheels: `uv build --wheel` of each cohort Python project with its declared
   backend (maturin builds see the patch set); rebuilt only when the member, an
   upstream member or the patch set changed.
5. Environment: `uv` installs the cohort wheels by direct-file override (a
   cohort member never comes from PyPI), the SDK's declared test cohort with its
   CPU torch, and third-party packages from PyPI. When Studio is a source
   member, the distributions its `recommended-config.json` `required` block
   declares are installed too: those the cohort does not build come from PyPI
   at the manifest `version` of their member, otherwise at Studio's exact
   `install` version, or within Studio's declared `range` for a
   `published:latest` member. A declared distribution without an `install`
   version is refused, and so is an environment with nothing to install.
   Installed chain versions and any Python requirement that refuses a cohort
   version are reported.
6. Gates, in chain order: owner Rust suites, DAG-ML Python binding tests, Core
   Rust tests and wheel check, the SDK pull-request pytest selection, Studio
   sidecar tests and build, then one Studio end-to-end run (cohort sidecar,
   cohort environment, staged document adapters: import a three-target dataset
   with missing values, train one target to completion). `--tier full` adds
   the SDK nightly shards (with the cohort's `dag-ml-cli` and installed SDK, as
   `tests-full.yml` provides them; they need DAG-ML as a source member). A gate whose inputs are unchanged since it last
   passed is reported `CACHED`; `--no-cache` reruns it, `--only`/`--skip` pick
   gates, `--stop-after pins|native|wheels|env` stops before the gates.

## Reading the summary

One block per layer in chain order: the tested commit, then every step with
`PASS`, `FAIL`, `BLOCK` (a prerequisite failed), `CACHED` or `SKIP`, its
duration and a one-line result (the pytest or `cargo test` summary). Pytest
`XPASS(strict)`/`FAILED` lines and ignored patches are listed under their gate.
The last line names the **first broken layer**. Per-step logs are under
`runs/<id>/logs/`.

## Hosted run

Dispatch **Candidate cohort** (`candidate-cohort.yml`) with a manifest path
and/or one ref per member. It runs the same command on `ubuntu-latest`,
fetching every member from GitHub (only pushed commits can be tested; `path:`
refs are refused), uploads the report, logs and the release plan, and writes
the summary to the job page. The token is read-only and no step tags,
publishes or deploys. A pull request that changes the runner, its workflow or
the cohort contracts runs it on `docs/contracts/release/cohort/hosted-check.n4a.json`. Windows and macOS legs are not wired: they need the
Methods presets `ci-windows-msvc-release`/`ci-macos-clang-release` in the
native step, `Scripts\python.exe` and `.exe` paths, and a process-group-free
shutdown in the Studio driver.

## Friday tagged source cohort

The weekend qualification calls this runner with
[friday-tagged.n4a.json](contracts/release/cohort/friday-tagged.n4a.json). The
first cohort selects Studio 0.19.8 and its locked owner versions, including
Formats 0.2.17, IO 0.3.8, DAG-ML 0.5.0, Core 0.6.1, and SDK 1.6.1.
Each source ref must resolve to the reviewed commit. The job rebuilds the
supported Linux source projects and runs the full test tier, including the
SDK nightly selections. Methods Python wheels and Datasets use Studio's
declared releases. The weekly report also includes the separate retained
Web, Studio wheel, Domains and release-contract checks. The tagged job uses
Rust 1.96.0 because DAG-ML v0.5.0's C conformance tests locate their library
relative to the test executable. Cargo 1.100 changes that executable's
location inside the build directory. Dispatch **Weekly retained artifact
qualification** to run the same workflow manually. For a direct dispatch of
**Candidate cohort** with this manifest, set `rust_toolchain` to `1.96.0`.

The Friday run supplies evidence for the selected versions. A newer release
series enters the cohort by updating the selected tags and their commit
identities after the affected consumers admit and qualify that series. The
weekly run uses read-only permissions. A delivery using the historical
release plan remains a separate maintainer operation.

## Release plan

```bash
python3 scripts/n4a_cohort.py release-plan --report <build-root>/latest-report.json
```

For each source member, in chain order: the tested commit, version and tag,
the workflows triggered by that tag,
the registry packages to wait for and their current state, then the consumer
pin updates that follow. It is **blocked** when the run did not pass, when pins
were aligned, when a version is already published (bump, then re-test), when a
tag exists on another commit, when a member was tested from a dirty tree, or
when the tested commit is not on the default branch. Each source member must
have a passing or cached result for every gate in the selected tier. A successful
pin check or a filtered run missing a required gate cannot authorize a release.

`--execute --confirm <first 16 hex of the manifest digest>` is for the
maintainer only: it requires `GH_TOKEN` for the `GBeurier` account, creates
each tag (or GitHub release) on the tested commit only, then waits until every
package of that member is on its registry before the next member. Rerunning it
skips tags that already point at the tested commit and refuses any other.

## Neural regression exchange

DAG-ML 0.13.1 adds graph admission for `onnx-neural-regression@1`.
Core 0.11.3 binds the embedded graph to ordered inputs and targets in a
V1 container. The Python SDK 1.11.1 exports the fitted PyTorch regressor.
R 0.12.1 and MATLAB/Octave predict through the Core CLI.

The [Linux CPU manifest](contracts/release/cohort/sdk-1.11.1.n4a.json)
checks the SDK and DAG-ML release tags against their reviewed commits.
It selects the published Core wheel, Methods 1.11.0, Formats 0.6.0,
DMD 0.4.0 and IO 0.8.0. The IO selection matches the Core CLI lock.
This exchange uses synthetic rows and requires neither the optional
Datasets package nor the UI.

```bash
python3 scripts/n4a_cohort.py run \
  --manifest docs/contracts/release/cohort/sdk-1.11.1.n4a.json \
  --stop-after pins
python3 scripts/n4a_artifact_graph.py --artifact core.neural-exchange-check
```

Omit `--stop-after pins` for the full Linux rebuild. To test Core from
source, add `--set core=9af68db328ee9a5b9ad8277f7fe94a3a0f548f66`.
All four Core tags and `r-v0.12.1` select that commit.

Run `python conformance/archives/neural.py` from `nirs4all/core/` for the
numerical check. Use the SDK with PyTorch, scikit-learn, ONNX and ONNX
Runtime CPU, the installed R package and jsonlite, Octave, Node with the
built WASM package and onnxruntime-web, and a Core CLI built with
`--features onnx-runtime`. Set `N4M_LIBRARY_PATH`, `NIRS4ALL_CORE_CLI`
and `ORT_DYLIB_PATH` to the corresponding trusted binaries. For installed
clients, set `NODE_CLIENT` to the npm project with `nirs4all` and
`onnxruntime-web`, and `NIRS4ALL_MATLAB` to the directory containing
`+nirs4all`.

The test standardizes float64 measurements before casting to float32.
Python, Rust, R, Octave and Node read one archive and compare both outputs
with the fitted pipeline on batches of 1, 7 and 16 held-out rows. The
absolute tolerance of `2e-6` applies to this example. Record the selected
commits, runtime versions and results separately from earlier V1 evidence.

## Rebuild the Python 1.11.0 cohort

Use [sdk-1.11.0.n4a.json](contracts/release/cohort/sdk-1.11.0.n4a.json)
to build the Linux SDK and DAG-ML 0.13.0 CLI with Core 0.11.2, Methods
1.11.0, Formats 0.6.0, DMD 0.4.0 and IO 0.8.0. The manifest checks the
source commits behind both build tags and refuses requirement changes.

```bash
python3 scripts/n4a_cohort.py run \
  --manifest docs/contracts/release/cohort/sdk-1.11.0.n4a.json
```

## Rebuild the Python 1.10.0 cohort

Use [sdk-1.10.0.n4a.json](contracts/release/cohort/sdk-1.10.0.n4a.json)
with the same published owners as 1.9.0. Only the SDK commit changes.

```bash
python3 scripts/n4a_cohort.py run \
  --manifest docs/contracts/release/cohort/sdk-1.10.0.n4a.json
```

The [hosted pre-release rebuild](https://github.com/GBeurier/nirs4all-ecosystem/actions/runs/50481291989)
used `--set sdk=e63a5bba088eade3ffff836125e85980ed30c125`. The published
tag resolves to that same commit. All six gates passed with no requirement
changes.

## Rebuild the Python 1.9.0 cohort

Use [sdk-1.9.0.n4a.json](contracts/release/cohort/sdk-1.9.0.n4a.json)
to build the Linux SDK and DAG-ML 0.12.1 CLI against the published
Core 0.10.0 wheel and the other pinned owners. The manifest checks
the SDK and DAG-ML commits and refuses dependency range changes.

```bash
python3 scripts/n4a_cohort.py run \
  --manifest docs/contracts/release/cohort/sdk-1.9.0.n4a.json
```

The [hosted pre-release rebuild](https://github.com/GBeurier/nirs4all-ecosystem/actions/runs/50459138356)
used `--set sdk=77381856cf09fcce3cdaa819db2626bdfaa71a66`. The published
tag resolves to that same commit. All six gates passed with no requirement
changes. The [installed client results](../snapshots/SDK_2026-12-19.md)
cover split placement, model exchange, workspace recovery and mixed execution.

## Reproduce the Python 1.8.0 cohort

Use [sdk-1.8.0.n4a.json](contracts/release/cohort/sdk-1.8.0.n4a.json) for the
Linux Python SDK and DAG-ML rebuild. Both source tags are checked against
their commits. The other Python owners come from the registry. Run
`python3 scripts/n4a_cohort.py run --manifest docs/contracts/release/cohort/sdk-1.8.0.n4a.json`.
Append `--stop-after pins` for a source and requirements check only.

The [original hosted run](https://github.com/GBeurier/nirs4all-ecosystem/actions/runs/50363092058)
exposed two test failures. Use Rust 1.96.0 for the original DAG C harness.
Newer Cargo layouts can put a test and its dynamic library in different
directories. The original SDK replay check can also exceed its tolerance
when a float32 model sees the same rows in a different batch order.

To reproduce the [corrected run](https://github.com/GBeurier/nirs4all-ecosystem/actions/runs/50383472220),
keep the manifest, full tier and refusal of pin changes. Set the workflow
inputs `dag_ml` and `sdk` to the following commits, or use these CLI overrides.

```bash
python3 scripts/n4a_cohort.py run \
  --manifest docs/contracts/release/cohort/sdk-1.8.0.n4a.json \
  --set dag_ml=14cd1e03c035d528966a3ae814890329ce53a606 \
  --set sdk=4274e6c20e6e3a7d4e9c8cef50312d47a7ae7d1c
```

DAG now resolves the selected library through Cargo when the sibling is
absent. The SDK checks replay against the original model in matching
orders and separately checks the effect of batch order in target units.
The runtime source matches the release tags. The two test revisions
leave the published artifacts unchanged.

This manifest leaves the Friday Studio cohort unchanged. The full tier covers
the gates listed in the member recipes. Use the SDK full suite for the remaining
pipeline and serial tests and the [installed workflow and mixed process checks](contracts/release/ARTIFACT_GRAPH.md)
for R, Octave, Node and the external workers. The Python SDK publisher runs on
a numeric tag push. Its recovery workflow verifies an existing tag on main.

## Known limits

- Web vendors published npm bytes pinned by hash; testing cohort WASM there
  needs a Web owner capability. Datasets, Formats and DAG-ML-Data are
  buildable members, but Methods Python wheels are not built from source.
- The Studio end-to-end run uses the dev-profile sidecar binary, not a packaged
  Electron application.

## Studio hotfix plan

Use `studio-hotfix-plan` to plan a DAG-ML-only delta against a tagged Studio
baseline. The command reads exact Git objects from the Studio, DAG-ML, Core
and SDK sibling checkouts. It needs Python 3.11 and `packaging`.

```bash
python scripts/n4a_cohort.py studio-hotfix-plan \
  --studio-tag "$STUDIO_TAG" --studio-sha "$STUDIO_SHA" \
  --dag-sha "$DAG_SHA" --dag-version "$DAG_VERSION" \
  --compatible-patch --json-out studio-hotfix-plan.json
```

On GitHub Actions, dispatch **Studio hotfix plan** with the same identities.
`compatible_patch` records the DAG-ML owner's classification under the
[version policy](contracts/release/VERSION_CONSTRAINTS.md). A source path cannot
prove that a scientific change is compatible. Leave this input clear when the
owner has not classified the change.

A binding-only change proposes rebuilding the DAG-ML wheel and qualifying the
retained native stack. A change to the native DAG runtime also proposes a
Core Python wheel and new Studio sidecars. The retained SDK wheel is named by
its published SHA-256. Studio's install ranges and the SDK source requirements
must admit the proposed versions. The installed SDK gate still has to verify
the wheel bytes and its real dependency resolution. The Core wheel's proposed
patch version is subject to the owner's release metadata and registry checks.

A candidate plan lists prospective build, qualification, registry and served
checks. Artifacts can prepare from candidate sources while publication is
pending. Publication follows the selected SDK wheel check and the composed
Studio source-cohort check. macOS packaged qualification depends on the public
runtime it installs. Cockpit waits for all six Studio channels to be publicly
verified. The plan marks release commits still to freeze and places those
steps before the affected build or packaging jobs. Final Studio packaging must
verify that any retained sidecar still matches its build inputs. The Python-only
route needs Studio to record the native DAG and the DAG wheel identities
independently when they differ.

Unknown changes, version-series changes and unconfirmed compatibility return
`requires-full-plan` (exit 2). Documentation-only or empty runtime deltas return
`no-runtime-change`.

The plan creates no release and provides no publication authority. Existing
owner workflows continue to build and publish in their current order until
they support consuming the planned artifacts and receipts.

### Rehearse the retained artifact handoff

Dispatch **Studio hotfix artifact rehearsal** with a published Studio tag and
its exact commit. The workflow prepares the Linux x64 wheel inputs, uploads one
artifact, then qualifies that artifact by ID in a separate job. The pull
request check uses the published Studio 0.19.8 baseline.

Studio's own wheelhouse staging command rechecks the transferred wheels with
registry fetch disabled. The SDK test installs those exact files, uses the
locked versions of indirect dependencies, and exercises native fit and cold
replay in a fresh process. The producer builds the locked pure-Python PyOPLS
wheel once. The qualification job installs binary wheels only.

The last job downloads the qualified bundle again and reconciles each required
wheel with the published PyPI digest. The test exercises a compile-free return
to the selected artifact. Enable `rehearse_retry` on a manual dispatch to fail
the first attempt after verification. Rerun the failed job to confirm that the
producer and qualifier remain on the original attempt. The workflow performs
no registry writes and runs no Studio installer. A release candidate still
needs its applicable owner and packaged platform gates.
