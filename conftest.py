"""Pytest fixtures for gcp-game-rule-sample (Cross-Project IAM / ADC / Impersonation)."""
from __future__ import annotations

import base64
import json
import os
from pathlib import Path
import random
import re
import secrets
from typing import Any

import jinja2
import jinja2.sandbox
import pytest

try:
    from names_generator import generate_name as _generate_name
except ImportError:  # pragma: no cover
    _generate_name = None  # type: ignore[assignment]

_FALLBACK_ADJECTIVES = ("brisk", "calm", "clever", "keen", "nimble", "swift", "vivid", "warm")
_FALLBACK_NOUNS = ("badger", "cedar", "falcon", "harbor", "meadow", "otter", "ridge", "summit")


def _resolve_project_id() -> str:
    for key in ("GCP_TARGET_PROJECT_ID", "GOOGLE_CLOUD_PROJECT", "GOOGLE_PROJECT"):
        val = os.getenv(key, "").strip()
        if val:
            return val
    return "test-gcp-project"


def _resolve_region() -> str:
    for key in ("GCP_TARGET_REGION", "GOOGLE_REGION", "GOOGLE_CLOUD_REGION"):
        val = os.getenv(key, "").strip()
        if val and val.lower() != "global":
            return val
    return "us-central1"


def _resolve_credentials() -> tuple[Any, str | None]:
    """Resolve GCP credentials via OAuth token or ADC (+ optional SA impersonation).

    Never reads Service Account JSON key files.
    """
    impersonate_sa = (
        os.getenv("GCP_TARGET_IMPERSONATE_SA", "").strip()
        or os.getenv("GOOGLE_IMPERSONATE_SERVICE_ACCOUNT", "").strip()
        or None
    )
    oauth_token = os.getenv("GOOGLE_OAUTH_ACCESS_TOKEN", "").strip()

    try:
        if oauth_token:
            from google.oauth2.credentials import Credentials as OAuthCredentials

            creds: Any = OAuthCredentials(token=oauth_token)
        else:
            import google.auth

            creds, _ = google.auth.default(
                scopes=["https://www.googleapis.com/auth/cloud-platform"]
            )

        if impersonate_sa:
            from google.auth import impersonated_credentials

            creds = impersonated_credentials.Credentials(
                source_credentials=creds,
                target_principal=impersonate_sa,
                target_scopes=["https://www.googleapis.com/auth/cloud-platform"],
            )
        return creds, impersonate_sa
    except Exception:
        return None, impersonate_sa


def _make_random_helpers(seed: str) -> tuple[Any, Any]:
    rng = random.Random(seed)

    def random_name() -> str:
        if _generate_name is not None:
            raw = _generate_name(style="hyphen", seed=rng.randint(0, 2**31 - 1))
        else:
            raw = f"{rng.choice(_FALLBACK_ADJECTIVES)}-{rng.choice(_FALLBACK_NOUNS)}"
        cleaned = re.sub(r"[^a-z0-9-]", "-", raw.lower()).strip("-")
        return cleaned or "gcp-item"

    def random_number(low: int = 100, high: int = 999) -> int:
        return rng.randint(int(low), int(high))

    return random_name, random_number


def _render_session_json(
    session_path: Path,
    *,
    project_id: str,
    gcp_region: str,
    seed: str,
) -> dict[str, Any]:
    raw_text = session_path.read_text(encoding="utf-8")
    random_name, random_number = _make_random_helpers(seed)
    env = jinja2.sandbox.SandboxedEnvironment(undefined=jinja2.StrictUndefined)
    template = env.from_string(raw_text)
    rendered = template.render(
        random_name=random_name,
        random_number=random_number,
        student_id=lambda: os.getenv("GCP_GAME_STUDENT_ID", "student-001"),
        base64_encode=lambda text: base64.b64encode(str(text).encode("utf-8")).decode("ascii"),
        project_id=project_id,
        gcp_region=gcp_region,
        lab_sa_email=os.getenv("GCP_LAB_SA_EMAIL", ""),
    )
    data = json.loads(rendered)
    if not isinstance(data, dict):
        raise ValueError(f"{session_path} must render to a JSON object")
    return data


@pytest.fixture(scope="module")
def json_input(request: pytest.FixtureRequest) -> dict[str, Any]:
    """Load or render session.json and inject Project B credentials and runtime metadata."""
    task_dir = Path(request.fspath).parent
    project_id = _resolve_project_id()
    gcp_region = _resolve_region()
    seed = os.getenv("GCP_GAME_SESSION_SEED", "").strip() or secrets.token_hex(6)

    session_path = task_dir / "session.json"
    data: dict[str, Any] = (
        _render_session_json(
            session_path,
            project_id=project_id,
            gcp_region=gcp_region,
            seed=seed,
        )
        if session_path.exists()
        else {}
    )
    pre_rendered = os.getenv("GCP_GAME_SESSION_JSON", "").strip()
    if pre_rendered:
        override = json.loads(pre_rendered)
        if not isinstance(override, dict):
            raise ValueError("GCP_GAME_SESSION_JSON must decode to a JSON object")
        data.update(override)
    elif not session_path.exists():
        raise FileNotFoundError(f"Missing session.json in {task_dir}")

    creds, impersonate_sa = _resolve_credentials()
    data.setdefault("project_id", project_id)
    data.setdefault("gcp_region", gcp_region)
    data.setdefault("task_dir", str(task_dir))
    data.setdefault("session_seed", seed)
    if impersonate_sa:
        data.setdefault("impersonate_sa", impersonate_sa)
    data["credentials"] = creds
    return data
