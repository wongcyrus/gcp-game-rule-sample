"""/tmp-isolated Terraform lifecycle & GCP propagation helpers for sample tasks."""
from __future__ import annotations

from collections.abc import Callable
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
from typing import Any, TypeVar

import jinja2
import jinja2.sandbox
import pytest

_T = TypeVar("_T")

_TF_BLOCK_RE = re.compile(r'^\s*(resource|module|data)\s+"', re.MULTILINE)


def _plugin_cache_dir() -> Path:
    env_dir = os.getenv("TF_PLUGIN_CACHE_DIR", "").strip()
    path = Path(env_dir) if env_dir else (Path(tempfile.gettempdir()) / "gcp-game-tf-plugin-cache")
    path.mkdir(parents=True, exist_ok=True)
    return path


def _seed_root_dir(json_input: dict[str, Any]) -> Path:
    seed = str(json_input.get("session_seed") or "default").strip()
    safe_seed = re.sub(r"[^a-zA-Z0-9_-]", "_", seed)
    root = Path(tempfile.gettempdir()) / "gcp-game-tf" / safe_seed
    root.mkdir(parents=True, exist_ok=True)
    return root


def _build_tf_env(json_input: dict[str, Any]) -> dict[str, str]:
    env = os.environ.copy()
    env["TF_IN_AUTOMATION"] = "1"
    env["TF_INPUT"] = "0"
    env["TF_PLUGIN_CACHE_DIR"] = str(_plugin_cache_dir())
    env["GOOGLE_PROJECT"] = str(json_input["project_id"])
    env["GOOGLE_REGION"] = str(json_input["gcp_region"])

    impersonate_sa = (
        str(json_input.get("impersonate_sa") or "").strip()
        or os.getenv("GCP_TARGET_IMPERSONATE_SA", "").strip()
    )
    if impersonate_sa:
        env["GOOGLE_IMPERSONATE_SERVICE_ACCOUNT"] = impersonate_sa
    else:
        env.pop("GOOGLE_IMPERSONATE_SERVICE_ACCOUNT", None)
    return env


def _serializable_vars(json_input: dict[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for k, v in json_input.items():
        if k == "credentials":
            continue
        if isinstance(v, (str, int, float, bool)):
            out[k] = v
    return out


def _render_tf_file(tf_path: Path, json_input: dict[str, Any]) -> str:
    raw = tf_path.read_text(encoding="utf-8")
    env = jinja2.sandbox.SandboxedEnvironment(undefined=jinja2.StrictUndefined)
    template = env.from_string(raw)
    return template.render(**_serializable_vars(json_input))


def _has_tf_blocks(rendered_tf: str) -> bool:
    return bool(_TF_BLOCK_RE.search(rendered_tf))


def _write_tfvars(state_dir: Path, json_input: dict[str, Any]) -> None:
    tfvars = _serializable_vars(json_input)
    (state_dir / "terraform.tfvars.json").write_text(
        json.dumps(tfvars, indent=2, sort_keys=True),
        encoding="utf-8",
    )


def _run_terraform(args: list[str], *, cwd: Path, env: dict[str, str], timeout: int = 300) -> None:
    proc = subprocess.run(
        ["terraform", *args],
        cwd=str(cwd),
        env=env,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"terraform {' '.join(args)} failed (exit {proc.returncode}):\n"
            f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
        )


def _apply_tf_in_dir(
    tf_source: Path,
    state_dir: Path,
    json_input: dict[str, Any],
) -> bool:
    rendered = _render_tf_file(tf_source, json_input)
    if not _has_tf_blocks(rendered):
        return False

    state_dir.mkdir(parents=True, exist_ok=True)
    (state_dir / "main.tf").write_text(rendered, encoding="utf-8")
    _write_tfvars(state_dir, json_input)
    env = _build_tf_env(json_input)

    if not (state_dir / ".terraform").exists():
        _run_terraform(["init", "-no-color"], cwd=state_dir, env=env, timeout=180)
    _run_terraform(["apply", "-auto-approve", "-no-color"], cwd=state_dir, env=env, timeout=300)
    return True


def deploy_setup(json_input: dict[str, Any]) -> bool:
    """Deploy setup.tf into /tmp/<seed>/setup."""
    task_dir = Path(json_input["task_dir"])
    setup_tf = task_dir / "setup.tf"
    if not setup_tf.exists():
        raise FileNotFoundError(f"Missing setup.tf in {task_dir}")
    state_dir = _seed_root_dir(json_input) / "setup"
    return _apply_tf_in_dir(setup_tf, state_dir, json_input)


def wait_setup_ready(
    json_input: dict[str, Any],
    check_fn: Callable[[dict[str, Any]], _T] | None = None,
    *,
    timeout_seconds: int = 120,
) -> _T | bool:
    """Optionally wait for setup resources to become ready via retry_on_gcp_propagation."""
    if check_fn is None:
        return True
    return retry_on_gcp_propagation(
        lambda: check_fn(json_input),
        max_attempts=max(1, timeout_seconds // 10),
        initial_delay=3.0,
        backoff=1.5,
        max_delay=15.0,
    )


def deploy_answer(json_input: dict[str, Any]) -> bool:
    """Deploy answer.tf (or ANSWER_TEMPLATE_FILE) with SKIP_ANSWER_TESTS & update_setup support."""
    skip_raw = os.getenv("SKIP_ANSWER_TESTS", "").strip().lower()
    if skip_raw in {"1", "true", "yes"}:
        pytest.skip("SKIP_ANSWER_TESTS=True")

    task_dir = Path(json_input["task_dir"])
    template_name = os.getenv("ANSWER_TEMPLATE_FILE", "answer.tf").strip() or "answer.tf"
    tf_source = task_dir / template_name
    if not tf_source.exists():
        raise FileNotFoundError(f"Missing {template_name} in {task_dir}")

    seed_root = _seed_root_dir(json_input)
    is_update_setup = str(json_input.get("answer_mode", "")).strip() == "update_setup"
    is_wrong = template_name == "wrong_answer.tf"

    if is_wrong:
        state_dir = seed_root / "wrong_answer"
        setup_dir = seed_root / "setup"
        if is_update_setup and setup_dir.exists() and not state_dir.exists():
            shutil.copytree(setup_dir, state_dir)
    elif is_update_setup:
        state_dir = seed_root / "setup"
    else:
        state_dir = seed_root / "answer"

    return _apply_tf_in_dir(tf_source, state_dir, json_input)


def destroy_task_infra(json_input: dict[str, Any]) -> None:
    """Destroy all active /tmp Terraform state directories for this task."""
    seed_root = _seed_root_dir(json_input)
    if not seed_root.exists():
        return

    env = _build_tf_env(json_input)
    errors: list[str] = []
    for phase in ("wrong_answer", "answer", "setup"):
        state_dir = seed_root / phase
        if not state_dir.exists():
            continue
        has_state = (state_dir / "terraform.tfstate").exists()
        has_main = (state_dir / "main.tf").exists()
        if has_state and has_main:
            try:
                if not (state_dir / ".terraform").exists():
                    _run_terraform(["init", "-no-color"], cwd=state_dir, env=env, timeout=180)
                _run_terraform(
                    ["destroy", "-auto-approve", "-no-color"],
                    cwd=state_dir,
                    env=env,
                    timeout=300,
                )
            except Exception as exc:
                errors.append(f"{phase}: {exc}")

    shutil.rmtree(seed_root, ignore_errors=True)
    if errors:
        raise RuntimeError("Errors during destroy_task_infra:\n" + "\n".join(errors))


def retry_on_gcp_propagation(
    fn: Callable[[], _T],
    *,
    max_attempts: int = 8,
    initial_delay: float = 3.0,
    backoff: float = 1.5,
    max_delay: float = 15.0,
    retry_assertions: bool = False,
) -> _T:
    """Retry transient GCP IAM/resource propagation errors with exponential backoff."""
    transient_names = {
        "PermissionDenied",
        "Forbidden",
        "NotFound",
        "FailedPrecondition",
        "ServiceUnavailable",
        "DeadlineExceeded",
        "Aborted",
    }
    delay = initial_delay
    last_exc: BaseException | None = None
    for attempt in range(1, max_attempts + 1):
        try:
            return fn()
        except BaseException as exc:
            is_retryable = type(exc).__name__ in transient_names or (
                retry_assertions and isinstance(exc, AssertionError)
            )
            if not is_retryable or attempt >= max_attempts:
                raise
            last_exc = exc
            time.sleep(min(delay, max_delay))
            delay *= backoff
    assert last_exc is not None
    raise last_exc
