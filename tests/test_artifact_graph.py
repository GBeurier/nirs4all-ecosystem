import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PLANNER = ROOT / "scripts/n4a_artifact_graph.py"
GRAPH = ROOT / "docs/contracts/release/artifact-graph.n4a.json"


def run(*args):
    return subprocess.run(
        [sys.executable, str(PLANNER), *args], check=False, text=True, capture_output=True
    )


def plan(*args):
    result = run(*args)
    result.check_returncode()
    return json.loads(result.stdout)


def index(result, phase):
    return {row["artifact"]: row for row in result[phase]}


def test_io_browser_change_reassembles_browser_consumers_only():
    result = plan("--artifact", "io.browser")
    builds = index(result, "builds")
    assert set(builds) == {
        "io.browser", "io.demo", "preflight.site", "quali.site", "web.site", "web.offline-app"
    }
    assert builds["web.site"]["candidate_inputs"] == ["io.browser"]
    assert {"core.npm", "io.node-wasm", "methods.wasm"} <= set(builds["web.site"]["baseline_inputs"])
    assert not result["admission_review"]
    assert index(result, "refresh_after_promotion")["cockpit.site"]["if_promoted"] == [
        "preflight.site", "quali.site", "web.site"
    ]


def test_node_wasm_change_does_not_replace_browser_wasm_inside_quali():
    result = plan("--artifact", "io.node-wasm")
    builds = index(result, "builds")
    checks = index(result, "qualification")
    assert set(builds) == {"io.node-wasm", "web.site", "web.offline-app"}
    assert "core.npm" in checks
    assert "quali.site" not in checks


def test_io_core_change_rebuilds_embedded_code_and_requalifies_runtime_consumers():
    result = plan("--artifact", "io.core-crate")
    builds = index(result, "builds")
    checks = index(result, "qualification")
    assert {"core.python-wheel", "core.native-wasm", "core.npm", "studio.sidecar",
            "studio.docker-image", "web.site", "quali.site", "datasets.wasm"} <= builds.keys()
    assert {"sdk.python-wheel", "papers.readers-check", "domains.python-bridge"} <= checks.keys()
    assert "papers.document-site" not in checks
    assert {"sdk.python-wheel", "papers.python-wheel", "papers.document-site", "domains.site",
            "dag.python-wheel", "methods.wasm", "studio.frontend"}.isdisjoint(builds)
    assert {"core.python-wheel", "io.python-wheel"} <= set(checks["sdk.python-wheel"]["candidate_inputs"])
    assert "sdk.python-wheel" in builds["studio.linux-installer"]["baseline_inputs"]
    assert {"io.browser", "core.npm"} <= set(builds["web.site"]["candidate_inputs"])
    assert {"candidate": "io.node-wasm", "consumer": "domains.site"} in result["admission_review"]
    seen = set()
    for entry in result["builds"]:
        assert set(entry["candidate_inputs"]) <= seen
        seen.add(entry["artifact"])


def test_methods_wasm_change_reassembles_demos_without_recompiling_native_code():
    result = plan("--artifact", "methods.wasm")
    builds = index(result, "builds")
    checks = index(result, "qualification")
    assert {"domains.site", "preflight.site", "web.site", "quali.site"} <= builds.keys()
    assert {"domains.wasm", "preflight.wasm"} <= checks.keys() - builds.keys()
    assert {"domains.rust", "preflight.python-wheel"}.isdisjoint(checks)


def test_preflight_rust_change_consumes_candidate_crate_in_domains():
    result = plan("--artifact", "preflight.rust-crates")
    builds = index(result, "builds")
    assert set(builds) == {
        "preflight.rust-crates", "preflight.python-wheel", "preflight.wasm", "preflight.site",
        "domains.rust", "domains.wasm", "domains.site", "domains.native-cli", "preflight.native-cli"
    }
    assert builds["domains.wasm"]["candidate_inputs"] == ["preflight.rust-crates"]
    assert builds["domains.site"]["candidate_inputs"] == ["domains.wasm"]


def test_sdk_wheel_change_uses_existing_native_sidecar_and_retests_papers_reader():
    result = plan("--artifact", "sdk.python-wheel")
    builds = index(result, "builds")
    checks = index(result, "qualification")
    assert set(builds) == {
        "sdk.python-wheel", "studio.linux-installer", "studio.windows-installer", "studio.docker-image"
    }
    assert {"studio.macos-installer", "papers.readers-check"} <= checks.keys()
    assert "sdk.python-wheel" in checks["papers.readers-check"]["candidate_inputs"]
    assert "studio.sidecar" in builds["studio.linux-installer"]["baseline_inputs"]


@pytest.mark.parametrize(
    ("changed", "consumer"),
    [
        ("formats.python-wheel", "sdk.python-wheel"),
        ("methods.r-package", "r.source-package"),
        ("dag.native-cli", "r.source-package"),
        ("core.archive-cli", "core.matlab-octave"),
        ("dag.native-cli", "core.matlab-octave"),
        ("methods.matlab-octave", "core.matlab-octave"),
    ],
)
def test_installed_dependencies_requalify_existing_clients(changed, consumer):
    result = plan("--artifact", changed)
    assert consumer not in index(result, "builds")
    assert changed in index(result, "qualification")[consumer]["candidate_inputs"]


def test_octave_source_archive_does_not_embed_native_io():
    result = plan("--artifact", "io.core-crate")
    assert "core.matlab-octave" not in index(result, "builds")
    checks = index(result, "qualification")
    assert "core.archive-cli" in checks["core.matlab-octave"]["candidate_inputs"]


def test_installed_workflows_and_mixed_process_have_distinct_runtime_inputs():
    installed = "core.installed-workflows-check"
    mixed = "sdk.mixed-process-check"
    shared = {"sdk.python-wheel", "r.source-package", "core.archive-cli", "dag.native-cli"}
    for gate, expected in ((installed, shared | {"core.npm", "core.matlab-octave", "methods.matlab-octave"}),
                           (mixed, shared)):
        result = plan("--artifact", gate)
        assert not result["builds"]
        assert expected <= set(index(result, "qualification")[gate]["baseline_inputs"])

    for changed in ("methods.r-package", "dag.native-cli", "core.archive-cli"):
        result = plan("--artifact", changed)
        for gate in (installed, mixed):
            assert changed in index(result, "qualification")[gate]["candidate_inputs"]
    for changed in ("methods.matlab-octave", "io.node-wasm"):
        checks = index(plan("--artifact", changed), "qualification")
        assert changed in checks[installed]["candidate_inputs"]
        assert mixed not in checks


def test_neural_exchange_tracks_the_five_readers_and_embedded_dag_code():
    gate = "core.neural-exchange-check"
    readers = {"core.archive-cli", "core.matlab-octave", "core.npm", "core.python-wheel", "r.source-package", "sdk.python-wheel"}
    baseline = plan("--artifact", gate)
    assert not baseline["builds"]
    assert readers <= set(index(baseline, "qualification")[gate]["baseline_inputs"])
    for changed in readers | {"dag.rust-crates"}:
        checks = index(plan("--artifact", changed), "qualification")
        assert changed in checks[gate]["candidate_inputs"]


def test_full_qualification_covers_every_declared_repository():
    result = plan("--full")
    graph = json.loads(GRAPH.read_text())
    builds = index(result, "builds")
    checks = index(result, "qualification")
    assert set(result["roots"]) == graph["artifacts"].keys()
    assert all(not row["baseline_inputs"] for row in builds.values())
    assert graph["artifacts"].keys() == checks.keys() | {"cockpit.site"}
    assert "dag.shared-contract-check" in checks.keys() - builds.keys()


def test_repository_selection_runs_all_its_declared_outputs():
    result = plan("--repository", "nirs4all-papers")
    assert result["roots"] == ["papers.document-site", "papers.python-wheel", "papers.readers-check"]
    assert "papers.document-site" in index(result, "builds")


def test_declared_qualification_gate_can_run_on_baseline():
    result = plan("--artifact", "dag.shared-contract-check")
    assert not result["builds"]
    assert result["qualification"] == [{
        "artifact": "dag.shared-contract-check",
        "candidate_inputs": [],
        "baseline_inputs": ["dag.rust-crates", "dmd.rust-crates"],
    }]


@pytest.mark.parametrize("selection", ["--artifact", "--repository"])
def test_unknown_selection_is_refused(selection):
    result = run(selection, "typo")
    assert result.returncode == 2
    assert "unknown artifact or repository: typo" in result.stderr


def test_material_cycles_are_refused(tmp_path):
    graph = json.loads(GRAPH.read_text())
    graph["artifacts"]["io.core-crate"]["inputs"]["io.browser"] = "compile"
    path = tmp_path / "cycle.json"
    path.write_text(json.dumps(graph))
    result = run("--graph", str(path), "--full")
    assert result.returncode == 2
    assert "nodes are in a cycle" in result.stderr


def test_release_target_bindings_reference_declared_artifacts():
    graph = json.loads(GRAPH.read_text())
    bindings = json.loads(GRAPH.with_name("artifact-release-targets.n4a.json").read_text())
    assert bindings["schema_version"] == "n4a.artifact-release-targets/v1"
    assert bindings["artifacts"].keys() <= graph["artifacts"].keys()
    for targets in bindings["artifacts"].values():
        coordinates = [(target["packageId"], target["registry"], target["name"]) for target in targets]
        assert len(set(coordinates)) == len(coordinates)
        assert all(all(coordinate) for coordinate in coordinates)
    assert bindings["artifacts"]["io.node-wasm"] == [
        {"packageId": "nirs4all-io", "registry": "npm", "name": "@nirs4all/io-wasm"}
    ]
    assert "io.browser" not in bindings["artifacts"]


def test_browser_candidate_rejects_renames_from_other_build_paths(tmp_path):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(tmp_path), *args], text=True).strip()

    git("init", "-q")
    browser = tmp_path / "bindings/wasm"
    (browser / "src").mkdir(parents=True)
    original = browser / "build.rs"
    original.write_text("fn main() {}\n")
    git("add", ".")
    author = ("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid")
    git(*author, "commit", "-qm", "Initial source")
    baseline = git("rev-parse", "HEAD")
    git("mv", "bindings/wasm/build.rs", "bindings/wasm/src/build.rs")
    git(*author, "commit", "-qm", "Move the build script into the browser module")
    helper = ROOT / "scripts/n4a_io_web_candidate.py"
    rejected = subprocess.run(
        [sys.executable, str(helper), "check-source", str(tmp_path), baseline],
        check=False, capture_output=True, text=True,
    )
    assert rejected.returncode != 0
    assert "Browser-only runner cannot qualify" in rejected.stderr
    assert "bindings/wasm/build.rs" in rejected.stderr
