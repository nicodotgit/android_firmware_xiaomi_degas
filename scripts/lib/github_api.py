"""Standard-library GitHub Releases REST API v3 client."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

from scripts.lib.http import DEFAULT_USER_AGENT, download_file_urllib


class GitHubAPIError(RuntimeError):
    """Raised when the GitHub REST API returns an unexpected error."""

    def __init__(self, status: int, message: str) -> None:
        super().__init__(f"GitHub API HTTP {status}: {message}")
        self.status = status
        self.message = message


def resolve_github_token() -> str | None:
    """Resolve a GitHub token from env vars (`GITHUB_TOKEN`, `GH_TOKEN`) or `gh auth token`."""
    for env_key in ("GITHUB_TOKEN", "GH_TOKEN"):
        token = os.environ.get(env_key, "").strip()
        if token:
            return token

    if shutil.which("gh"):
        res = subprocess.run(
            ["gh", "auth", "token"],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode == 0 and res.stdout.strip():
            return res.stdout.strip()
    return None


class GitHubClient:
    """Minimal GitHub REST API v3 client for managing releases and binary assets."""

    def __init__(
        self,
        repo: str,
        token: str | None = None,
        *,
        api_base: str = "https://api.github.com",
    ) -> None:
        self.repo = repo
        self.token = token if token is not None else resolve_github_token()
        self.api_base = api_base.rstrip("/")

    def _headers(self, extra: dict[str, str] | None = None) -> dict[str, str]:
        headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": DEFAULT_USER_AGENT,
            "X-GitHub-Api-Version": "2022-11-28",
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        if extra:
            headers.update(extra)
        return headers

    def _request_json(
        self,
        method: str,
        path_or_url: str,
        *,
        payload: dict[str, Any] | None = None,
        timeout: int = 30,
        retries: int = 3,
    ) -> Any:
        url = (
            path_or_url
            if path_or_url.startswith("http")
            else f"{self.api_base}{path_or_url}"
        )
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        extra_headers = {"Content-Type": "application/json"} if data is not None else None

        for attempt in range(1, retries + 1):
            req = urllib.request.Request(
                url,
                data=data,
                headers=self._headers(extra_headers),
                method=method,
            )
            try:
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    raw = resp.read().decode("utf-8")
                    return json.loads(raw) if raw else None
            except urllib.error.HTTPError as exc:
                body = exc.read().decode("utf-8", errors="replace")
                if exc.code in (429, 500, 502, 503, 504) and attempt < retries:
                    time.sleep(min(2 ** (attempt - 1), 8))
                    continue
                raise GitHubAPIError(exc.code, body) from exc
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                if attempt == retries:
                    raise GitHubAPIError(0, str(exc)) from exc
                time.sleep(min(2 ** (attempt - 1), 8))
        return None

    def list_releases(self, per_page: int = 100) -> list[dict[str, Any]]:
        """List all releases (including drafts when authenticated) across pages."""
        releases: list[dict[str, Any]] = []
        page = 1
        while True:
            batch = self._request_json(
                "GET",
                f"/repos/{self.repo}/releases?per_page={per_page}&page={page}",
            )
            if not batch:
                break
            releases.extend(batch)
            if len(batch) < per_page:
                break
            page += 1
        return releases

    def get_release_by_tag(self, tag: str, *, include_drafts: bool = True) -> dict[str, Any] | None:
        """Fetch a release by tag name, optionally searching drafts via `list_releases`."""
        encoded = urllib.parse.quote(tag, safe="")
        try:
            return self._request_json("GET", f"/repos/{self.repo}/releases/tags/{encoded}")
        except GitHubAPIError as exc:
            if exc.status != 404:
                raise
        if include_drafts and self.token:
            for release in self.list_releases():
                if release.get("tag_name") == tag:
                    return release
        return None

    def get_release(self, release_id: int) -> dict[str, Any]:
        """Fetch a single release by numeric ID."""
        return self._request_json("GET", f"/repos/{self.repo}/releases/{release_id}")

    def create_release(
        self,
        tag: str,
        name: str,
        body: str,
        *,
        draft: bool = True,
    ) -> dict[str, Any]:
        """Create a new GitHub release."""
        return self._request_json(
            "POST",
            f"/repos/{self.repo}/releases",
            payload={
                "tag_name": tag,
                "name": name,
                "body": body,
                "draft": draft,
                "prerelease": False,
            },
        )

    def update_release(
        self,
        release_id: int,
        *,
        name: str | None = None,
        body: str | None = None,
        draft: bool | None = None,
    ) -> dict[str, Any]:
        """Update fields on an existing release (e.g., promote draft -> published)."""
        payload: dict[str, Any] = {}
        if name is not None:
            payload["name"] = name
        if body is not None:
            payload["body"] = body
        if draft is not None:
            payload["draft"] = draft
        return self._request_json("PATCH", f"/repos/{self.repo}/releases/{release_id}", payload=payload)

    def delete_release(self, release_id: int) -> None:
        """Delete a release by numeric ID."""
        self._request_json("DELETE", f"/repos/{self.repo}/releases/{release_id}")

    def delete_asset(self, asset_id: int) -> None:
        """Delete a release asset by numeric ID."""
        self._request_json("DELETE", f"/repos/{self.repo}/releases/assets/{asset_id}")

    @staticmethod
    def _iter_file_chunks(file_path: Path, chunk_size: int = 4 * 1024 * 1024):
        """Yield 4 MiB chunks so large asset uploads avoid tiny 8 KiB HTTP writes."""
        with file_path.open("rb") as fh:
            while chunk := fh.read(chunk_size):
                yield chunk

    def upload_asset(
        self,
        release: dict[str, Any],
        file_path: Path,
        *,
        retries: int = 3,
        timeout: int = 600,
    ) -> dict[str, Any]:
        """Stream-upload a file as a GitHub release asset with retry and partial cleanup."""
        upload_base = release["upload_url"].split("{", 1)[0]
        asset_name = file_path.name
        query = urllib.parse.urlencode({"name": asset_name})
        upload_url = f"{upload_base}?{query}"
        file_size = file_path.stat().st_size

        for attempt in range(1, retries + 1):
            headers = self._headers(
                {
                    "Content-Type": "application/octet-stream",
                    "Content-Length": str(file_size),
                }
            )
            payload = self._iter_file_chunks(file_path) if file_size > 0 else b""
            try:
                req = urllib.request.Request(upload_url, data=payload, headers=headers, method="POST")
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    return json.loads(resp.read().decode("utf-8"))
            except urllib.error.HTTPError as exc:
                body = exc.read().decode("utf-8", errors="replace")
                if exc.code == 422 and attempt < retries:
                    self._delete_named_asset(release["id"], asset_name)
                elif exc.code not in (429, 500, 502, 503, 504) or attempt == retries:
                    raise GitHubAPIError(exc.code, body) from exc
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                if attempt == retries:
                    raise GitHubAPIError(0, str(exc)) from exc
                self._delete_named_asset(release["id"], asset_name)
            time.sleep(min(2 ** (attempt - 1), 8))

        raise GitHubAPIError(0, f"Exhausted upload retries for {asset_name}")

    def _delete_named_asset(self, release_id: int, asset_name: str) -> None:
        """Remove a partially uploaded asset before retrying an upload."""
        try:
            refreshed = self.get_release(release_id)
            for asset in refreshed.get("assets", []):
                if asset.get("name") == asset_name:
                    self.delete_asset(asset["id"])
        except GitHubAPIError:
            pass

    def download_asset(self, asset: dict[str, Any], dest: Path) -> None:
        """Download a release asset using its browser download URL."""
        download_file_urllib(
            asset["browser_download_url"],
            dest,
            expected_size=asset.get("size"),
        )
