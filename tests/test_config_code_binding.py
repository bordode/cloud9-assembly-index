"""Configuration-to-code invariants for discovery-hook proposals.

A configuration is not an implementation or a runtime loader. Until a
reviewed application entry point is designated, hooks must remain disabled.
"""
import importlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_DIR = ROOT / "config" / "discovery_hooks"
PARKED = "proposal_only_not_runtime_verified"
IMPLEMENTED_DISABLED = "implemented_disabled_pending_integration"


def configs():
    return sorted(CONFIG_DIR.glob("*_config.json"))


def resolve(module_name, class_name):
    """Return (ok, reason) for a config's named module and class."""
    try:
        module = importlib.import_module(module_name)
    except Exception as exc:
        return False, f"{module_name} does not import: {type(exc).__name__}"
    if not hasattr(module, class_name):
        return False, f"{module_name} has no attribute {class_name}"
    return True, ""


class ConfigCodeBindingTests(unittest.TestCase):
    def test_every_config_has_a_consistent_implementation_status(self):
        paths = configs()
        self.assertTrue(paths, "No discovery-hook configuration files found")
        for path in paths:
            with self.subTest(config=path.name):
                config = json.loads(path.read_text(encoding="utf-8"))
                module_name = config.get("module")
                class_name = config.get("class")
                self.assertTrue(
                    isinstance(module_name, str) and module_name
                    and isinstance(class_name, str) and class_name,
                    f"{path.name}: module/class must be non-empty strings",
                )
                self.assertIsInstance(
                    config.get("enabled"), bool,
                    f"{path.name}: enabled must be an explicit boolean",
                )
                ok, reason = resolve(module_name, class_name)
                status = config.get("implementation_status")

                if status == PARKED:
                    self.assertIs(
                        config["enabled"], False,
                        f"{path.name}: a parked proposal cannot be enabled",
                    )
                    self.assertFalse(
                        ok,
                        f"{path.name}: {module_name}.{class_name} now resolves; "
                        "update implementation_status and review integration",
                    )
                elif status == IMPLEMENTED_DISABLED:
                    self.assertIs(
                        config["enabled"], False,
                        f"{path.name}: implemented hooks remain disabled "
                        "until loader integration is reviewed",
                    )
                    self.assertTrue(ok, f"{path.name}: {reason}")
                else:
                    self.fail(
                        f"{path.name}: unsupported implementation_status "
                        f"{status!r}; use {PARKED!r} or "
                        f"{IMPLEMENTED_DISABLED!r} pending a reviewed loader"
                    )

    def test_no_hook_is_enabled_before_a_loader_entry_point_is_reviewed(self):
        for path in configs():
            with self.subTest(config=path.name):
                config = json.loads(path.read_text(encoding="utf-8"))
                self.assertIs(
                    config.get("enabled"), False,
                    f"{path.name}: activation is blocked until a reviewed "
                    "loader entry point and runtime contract exist",
                )

    def test_documentation_matches_parked_configuration_state(self):
        readme = (CONFIG_DIR / "README.md").read_text(
            encoding="utf-8"
        ).casefold()
        all_parked = all(
            json.loads(path.read_text(encoding="utf-8")).get(
                "implementation_status"
            ) == PARKED
            for path in configs()
        )
        if all_parked:
            self.assertIn("not established as operational modules", readme)


if __name__ == "__main__":
    unittest.main()
