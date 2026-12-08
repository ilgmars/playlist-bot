"""Tests for install.sh."""

from __future__ import annotations

import os
import shutil
import stat
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
BASH_BIN = shutil.which("bash") or "/bin/bash"


class TestInstallScript:
    def test_install_sh_exists_and_passes_syntax_and_help(self):
        script = REPO_ROOT / "install.sh"
        assert script.exists(), "install.sh must exist at repository root"
        mode = script.stat().st_mode
        assert bool(mode & stat.S_IXUSR), "install.sh must be executable"

        syntax = subprocess.run(  # noqa: S603
            [BASH_BIN, "-n", str(script)],
            capture_output=True,
            text=True,
            check=False,
        )
        assert syntax.returncode == 0, syntax.stderr

        help_res = subprocess.run(  # noqa: S603
            [BASH_BIN, str(script), "--help"],
            capture_output=True,
            text=True,
            check=False,
        )
        assert help_res.returncode == 0
        assert "Usage:" in help_res.stdout
        assert "Cloudflare" in help_res.stdout

    def test_install_sh_non_interactive_generates_env_and_shows_guides(self, tmp_path: Path):
        script = REPO_ROOT / "install.sh"
        env_out = tmp_path / ".env.generated"
        env = {
            **os.environ,
            "DISCORD_TOKEN": "MTIzNDU2Nzg5.test.token",
            "DISCORD_CLIENT_ID": "123456789012345678",
            "DISCORD_CLIENT_SECRET": "discord-secret-xyz",
            "PUBLIC_URL": "https://music.example.com",
            "BOT_ADMIN_IDS": "987654321098765432",
            "ENABLE_CLOUDFLARE_TUNNEL": "y",
            "CF_TUNNEL_TOKEN": "eyJhIjoiY2ZfdG9rZW5fdGVzdCJ9",
        }
        res = subprocess.run(  # noqa: S603
            [
                BASH_BIN,
                str(script),
                "--non-interactive",
                "--dry-run",
                "--env-file",
                str(env_out),
            ],
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )
        assert res.returncode == 0, f"install.sh failed: {res.stderr}\n{res.stdout}"
        # Check that guides and direct URLs are shown during installation
        assert "https://discord.com/developers/applications" in res.stdout
        assert "https://one.dash.cloudflare.com" in res.stdout

        assert env_out.exists()
        content = env_out.read_text(encoding="utf-8")
        assert "DISCORD_TOKEN=MTIzNDU2Nzg5.test.token" in content
        assert "CF_TUNNEL_TOKEN=eyJhIjoiY2ZfdG9rZW5fdGVzdCJ9" in content
        assert "KEYCLOAK" not in content
        assert "SESSION_SECRET=" in content
