"""Each pytest session gets a fresh, unique temporary directory outside the repository (avoids Windows
cleanup/lock races on a shared base directory and keeps test artefacts out of the working tree)."""

from __future__ import annotations

import tempfile


def pytest_configure(config):
    if not config.option.basetemp:
        config.option.basetemp = tempfile.mkdtemp(prefix="omai-pytest-")
