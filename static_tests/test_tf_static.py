"""Offline static validation tests for all sample tasks under tests/sample/."""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import sys

import hcl2
import jinja2
import pytest

SAMPLE_REPO_ROOT = Path(__file__).resolve().parent.parent
SAMPLE_TESTS_ROOT = SAMPLE_REPO_ROOT / "tests" / "sample"
BUILDER_REPO_ROOT = Path(
    os.getenv("GCP_RULE_BUILDER_ROOT", str(SAMPLE_REPO_ROOT.parent / "gcp-game-rule-builder"))
)

REQUIRED_FILES: tuple[str, ...] = (
    "__init__.py",
    "challenge.md",
    "instruction.md",
    "concept.md",
    "metadata.json",
    "session.json",
    "setup.tf",
    "answer.tf",
    "wrong_answer.tf",
    "test_01_setup.py",
    "test_02_ready.py",
    "test_03_answer.py",
    "test_05_check.py",
    "test_06_cleanup.py",
)

_LOWERCASE_RESOURCE_RE = re.compile(r"^[a-z][a-z0-9-]{1,62}$")


def _discover_sample_tasks() -> list[Path]:
    if not SAMPLE_TESTS_ROOT.is_dir():
        return []
    return sorted(
        (
            p
            for p in SAMPLE_TESTS_ROOT.iterdir()
            if p.is_dir() and not p.name.startswith((".", "__"))
        ),
        key=lambda p: p.name,
    )


def _strip_hcl_quotes(val: str) -> str:
    if len(val) >= 2 and val[0] == '"' and val[-1] == '"':
        return val[1:-1]
    return val


@pytest.mark.parametrize("task_dir", _discover_sample_tasks(), ids=lambda p: p.name)
def test_sample_task_contract_and_policy(task_dir: Path) -> None:
    """Verify 13-file + metadata.json contract, session.json rendering, and HCL2 policy."""
    for fname in REQUIRED_FILES:
        assert (task_dir / fname).is_file(), f"Missing required file: {task_dir / fname}"

    # 1. session.json StrictUndefined rendering & lowercase naming
    raw_session = (task_dir / "session.json").read_text(encoding="utf-8")
    env = jinja2.Environment(undefined=jinja2.StrictUndefined)
    rendered = env.from_string(raw_session).render(
        random_name=lambda: "brisk-otter",
        random_number=lambda low=100, high=999: 421,
        student_id=lambda: "student-001",
        base64_encode=lambda s: "dGVzdA==",
        project_id="sample-project",
        gcp_region="us-central1",
        lab_sa_email="lab@sample-project.iam.gserviceaccount.com",
    )
    session_data = json.loads(rendered)
    assert isinstance(session_data, dict)
    for key, val in session_data.items():
        if key.endswith("_name") and isinstance(val, str):
            assert _LOWERCASE_RESOURCE_RE.match(val), f"{key}={val!r} must be lowercase [a-z0-9-]"

    # 2. HCL2 parse & single-project safety checks on .tf files
    for tf_name in ("setup.tf", "answer.tf", "wrong_answer.tf"):
        tf_text = (task_dir / tf_name).read_text(encoding="utf-8")
        rendered_tf = env.from_string(tf_text).render(
            **{k: v for k, v in session_data.items() if isinstance(v, (str, int, float, bool))},
            project_id="sample-project",
            gcp_region="us-central1",
        )
        parsed = hcl2.loads(rendered_tf)
        for res_block in parsed.get("resource", []):
            for raw_type, instances in res_block.items():
                res_type = _strip_hcl_quotes(str(raw_type))
                assert res_type not in {
                    "google_project_services",
                    "google_project_iam_policy",
                    "google_project_iam_binding",
                    "google_kms_key_ring",
                    "google_kms_crypto_key",
                }, f"{task_dir.name}/{tf_name} uses forbidden resource {res_type}"
                for _, props in instances.items():
                    if res_type == "google_project_service":
                        dod = props.get("disable_on_destroy")
                        if isinstance(dod, list):
                            dod = dod[0]
                        assert dod is False, f"{tf_name} google_project_service must set disable_on_destroy = false"
                    if res_type == "google_storage_bucket":
                        fd = props.get("force_destroy")
                        if isinstance(fd, list):
                            fd = fd[0]
                        assert fd is True, f"{tf_name} google_storage_bucket must set force_destroy = true"

    # 3. Ensure answer.tf != wrong_answer.tf
    assert (task_dir / "answer.tf").read_text(encoding="utf-8") != (
        task_dir / "wrong_answer.tf"
    ).read_text(encoding="utf-8")

    # 4. Run full builder validator if gcp-game-rule-builder is available
    if BUILDER_REPO_ROOT.is_dir():
        if str(BUILDER_REPO_ROOT) not in sys.path:
            sys.path.insert(0, str(BUILDER_REPO_ROOT))
        os.environ.setdefault("GOOGLE_GENAI_USE_VERTEXAI", "TRUE")
        os.environ.setdefault("GOOGLE_CLOUD_PROJECT", "sample-ai-project")
        os.environ.setdefault("GCP_TARGET_PROJECT_ID", "sample-target-project")
        os.environ.setdefault("GCP_RULE_TESTS_ROOT", str(SAMPLE_REPO_ROOT / "tests"))
        os.environ.setdefault("GCP_RULE_GAME_NAME", "sample")
        os.environ.setdefault("GCP_RULE_PYTEST_ROOTDIR", str(SAMPLE_REPO_ROOT))
        os.environ.setdefault("GCP_RULE_UNSUCCESSFUL_ROOT", str(SAMPLE_REPO_ROOT / "unsuccessful"))
        from agents.gcp_task_validator import validate_task_directory

        result = validate_task_directory(task_dir.name, task_dir)
        assert result.is_valid, f"validate_task_directory failed for {task_dir.name}: {result.reason}"
