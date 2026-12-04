"""The only module that talks to the Cribl Stream REST API (single-instance mode)."""

import json
import time

import requests

# Fields Cribl adds to every event. They are not part of the pack output.
INTERNAL_FIELD_PREFIXES = ("__", "cribl_")
INTERNAL_FIELDS = {"_time"}


class CriblError(Exception):
    """Cribl returned an unexpected response."""


class CriblGateway:
    def __init__(self, base_url: str, username: str, password: str | None, timeout_seconds: float = 30):
        self._api = f"{base_url.rstrip('/')}/api/v1"
        self._username = username
        self._password = password
        self._timeout = timeout_seconds
        self._session = requests.Session()

    def wait_until_healthy(self, attempts: int = 60, interval_seconds: float = 2) -> None:
        for _ in range(attempts):
            try:
                if self._session.get(f"{self._api}/health", timeout=5).status_code == 200:
                    return
            except requests.ConnectionError:
                pass
            time.sleep(interval_seconds)
        raise CriblError(f"{self._api}/health did not return 200. Start Cribl with `make cribl-up`.")

    def log_in(self) -> None:
        if not self._password:
            raise CriblError("CRIBL_PASSWORD is not set. Run `make setup` to create .env from .env.example.")
        body = self._call("POST", "/auth/login", json={"username": self._username, "password": self._password})
        self._session.headers["Authorization"] = f"Bearer {body['token']}"

    def install_pack(self, pack_id: str, archive: bytes) -> None:
        """Replace any installed pack with this id by the pack in archive."""
        if pack_id in self._installed_pack_ids():
            self._call("DELETE", f"/packs/{pack_id}")
        upload = self._call(
            "PUT",
            "/packs",
            params={"filename": f"{pack_id}.crbl", "size": len(archive)},
            data=archive,
            headers={"Content-Type": "application/octet-stream"},
        )
        self._call("POST", "/packs", json={"source": upload["source"], "id": pack_id})
        for _ in range(20):
            if pack_id in self._installed_pack_ids():
                return
            time.sleep(0.5)
        raise CriblError(f"pack {pack_id} did not appear in GET /packs after install")

    def run_through_pack(self, pack_id: str, events: list[dict]) -> list[dict]:
        """Run events through the pack's routes and pipelines. Return the output events without Cribl internal fields."""
        sample = self._call(
            "POST", "/system/samples", json={"sampleName": f"{pack_id}-test.json", "context": {"events": events}}
        )["items"][0]
        try:
            body = self._call(
                "POST",
                "/preview",
                json={
                    "mode": "pipe",
                    "pipelineId": f"pack:{pack_id}",
                    "level": 3,
                    "sampleId": sample["id"],
                    "dropped": True,
                    "cpuProfile": False,
                    "timeout": 10000,
                    "memory": 2048,
                },
            )
        finally:
            self._call("DELETE", f"/system/samples/{sample['id']}")
        # A function that fails to load or throws does not stop the preview: the event passes the
        # function unchanged and the error is only in stderr. Treat every error line as a failure.
        errors = _error_lines(body.get("stderr", ""))
        if errors:
            raise CriblError("Cribl reported pipeline errors:\n  " + "\n  ".join(errors))
        return [_without_internal_fields(event) for event in body["items"]]

    def _installed_pack_ids(self) -> set[str]:
        return {pack["id"] for pack in self._call("GET", "/packs")["items"]}

    def _call(self, method: str, path: str, **kwargs) -> dict:
        response = self._session.request(method, f"{self._api}{path}", timeout=self._timeout, **kwargs)
        if not response.ok:
            raise CriblError(f"{method} {path} returned HTTP {response.status_code}: {response.text[:500]}")
        try:
            return response.json()
        except json.JSONDecodeError as error:
            raise CriblError(f"{method} {path} did not return JSON: {response.text[:500]}") from error


def _error_lines(stderr: str) -> list[str]:
    lines = []
    for line in stderr.splitlines():
        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            continue
        if entry.get("level") == "error":
            error = entry.get("error", {})
            detail = error.get("message", "") if isinstance(error, dict) else str(error)
            lines.append(f"{entry.get('channel')}: {entry.get('message')}: {detail}")
    return lines


def _without_internal_fields(event: dict) -> dict:
    return {
        key: value
        for key, value in event.items()
        if key not in INTERNAL_FIELDS and not key.startswith(INTERNAL_FIELD_PREFIXES)
    }
