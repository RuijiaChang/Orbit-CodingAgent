import subprocess
import sys
from pathlib import Path

import mini_orbit


def test_mini_orbit_module_and_public_exports():
    assert mini_orbit.Orbit is not None
    assert mini_orbit.FakeModelClient is not None
    assert not hasattr(mini_orbit, "MiniAgent")
    result = subprocess.run([sys.executable, "-m", "mini_orbit", "--help"], capture_output=True, text=True, check=True)
    assert "Teaching-sized Orbit agent harness" in result.stdout


def test_readme_main_mapping_points_to_existing_files():
    repo_root = Path(__file__).resolve().parents[3]
    main_files = [
        "orbit/cli.py",
        "orbit/runtime.py",
        "orbit/agent_loop.py",
        "orbit/context_manager.py",
        "orbit/providers/clients.py",
        "orbit/tool_executor.py",
        "orbit/tools.py",
        "orbit/task_state.py",
        "orbit/run_store.py",
        "orbit/workspace.py",
    ]
    for path in main_files:
        assert (repo_root / path).exists()
