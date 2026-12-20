"""Lazy loading infrastructure for optional dependencies.

This module is IMPURE - it performs import attempts and caches results.
Import-time side effects: None (lazy loading only happens on access).
Runtime side effects: Module imports, file IO for metadata queries.

The OptionalDependency class provides lazy loading with:
- Cached import results
- Fallback factories for stub modules
- Error preservation for better diagnostics
- Thread-unsafe caching (by design - single-threaded use expected)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from importlib import import_module, metadata
from types import ModuleType
from typing import Any, Callable, Iterable, NoReturn, cast

from packaging.markers import default_environment
from packaging.requirements import Requirement

from .types import MISSING, _MissingSentinel


def _build_lightning_stub() -> ModuleType:
    """Return a minimal PyTorch Lightning stub when the dependency is absent."""

    module = ModuleType("pytorch_lightning")

    class LightningDataModule:  # pragma: no cover - simple compatibility shim
        """Lightweight stand-in for PyTorch Lightning's ``LightningDataModule``."""

        def __init__(self, *args: Any, **kwargs: Any) -> None:  # noqa: D401 - parity with real class
            pass

        def prepare_data(self, *args: Any, **kwargs: Any) -> None:  # noqa: D401 - parity with real class
            return None

        def setup(self, *args: Any, **kwargs: Any) -> None:
            return None

        def teardown(self, *args: Any, **kwargs: Any) -> None:
            return None

        def state_dict(self) -> dict[str, Any]:
            return {}

        def load_state_dict(self, state_dict: dict[str, Any]) -> None:
            return None

        def transfer_batch_to_device(self, batch: Any, device: Any, dataloader_idx: int) -> Any:
            return batch

        def on_before_batch_transfer(self, batch: Any, dataloader_idx: int) -> Any:
            return batch

        def on_after_batch_transfer(self, batch: Any, dataloader_idx: int) -> Any:
            return batch

        def train_dataloader(self, *args: Any, **kwargs: Any) -> Any:
            return []

        def val_dataloader(self, *args: Any, **kwargs: Any) -> Any:
            return []

        def test_dataloader(self, *args: Any, **kwargs: Any) -> Any:
            return []

        def predict_dataloader(self, *args: Any, **kwargs: Any) -> Any:
            return []

    setattr(module, "LightningDataModule", LightningDataModule)
    setattr(module, "__all__", ["LightningDataModule"])
    setattr(
        module,
        "__doc__",
        "Lightweight stub module that exposes a minimal LightningDataModule "
        "when PyTorch Lightning is unavailable.",
    )
    setattr(module, "__version__", "0.0.0-stub")
    return module


@dataclass
class OptionalDependency:
    """Lazily import an optional dependency and retain the import error.

    This class is impure:
    - Performs module imports on first access
    - Caches results in mutable instance state
    - May trigger fallback factory execution
    """

    module_name: str
    fallback_factory: Callable[[], ModuleType] | None = None
    _cached: ModuleType | None | _MissingSentinel = field(default=MISSING)
    _error: ModuleNotFoundError | None = field(default=None)
    _used_fallback: bool = field(default=False)
    _fallback_instance: ModuleType | None = field(default=None)

    def _attempt_import(self) -> ModuleType | None:
        try:
            module = import_module(self.module_name)
        except ModuleNotFoundError as exc:
            if self.fallback_factory is not None:
                if self._fallback_instance is None:
                    self._fallback_instance = self.fallback_factory()
                module = self._fallback_instance
                self._cached = module
                # Preserve the original error so load()/require() can re-raise it
                self._error = exc
                self._used_fallback = True
                return module
            self._cached = None
            self._error = exc
            return None
        else:
            self._cached = module
            self._error = None
            self._used_fallback = False
            return module

    def _raise_missing_error(self) -> NoReturn:
        """Raise ModuleNotFoundError for the missing dependency."""
        error = self._error
        if error is not None:
            raise error
        message = f"{self.module_name} is not installed"
        raise ModuleNotFoundError(message)

    def get(self) -> ModuleType | None:
        """Return the imported module or ``None`` when unavailable."""
        cached = self._cached
        if isinstance(cached, _MissingSentinel):
            return self._attempt_import()
        if cached is None:
            return None
        return cached

    def load(self) -> ModuleType:
        """Return the dependency, raising the original import error when absent."""
        module = self.get()
        if self._used_fallback:
            self._raise_missing_error()
        if module is None:
            self._raise_missing_error()
        return module

    def require(self, message: str) -> ModuleType:
        """Return the dependency or raise ``ModuleNotFoundError`` with ``message``."""
        try:
            return self.load()
        except ModuleNotFoundError as exc:
            raise ModuleNotFoundError(message) from exc

    def available(self) -> bool:
        """Return ``True`` when the dependency can be imported."""
        module = self.get()
        if module is None:
            return False
        if self._used_fallback:
            return False
        return True

    def reset(self) -> None:
        """Forget any cached import result."""
        self._cached = MISSING
        self._error = None
        self._used_fallback = False
        self._fallback_instance = None

    def attr(self, attribute: str) -> Any | None:
        """Return ``attribute`` from the dependency when available."""
        module = self.get()
        if module is None:
            return None
        if self._used_fallback:
            return None
        return getattr(module, attribute, None)

    @property
    def error(self) -> ModuleNotFoundError | None:
        """Return the most recent ``ModuleNotFoundError`` (if any)."""
        self.get()
        return self._error


# ---------------------------------------------------------------------------
# Global dependency instances (mutable singletons)
# ---------------------------------------------------------------------------

pytorch_lightning = OptionalDependency(
    "pytorch_lightning",
    fallback_factory=_build_lightning_stub,
)
datasets = OptionalDependency("datasets")
garak_buffs = OptionalDependency("garak.buffs")
verifiers = OptionalDependency("verifiers")
jellyfish = OptionalDependency("jellyfish")
jsonschema = OptionalDependency("jsonschema")
torch = OptionalDependency("torch")
tinker_data = OptionalDependency("tinker_cookbook.supervised.data")


def reset_optional_dependencies() -> None:
    """Clear cached optional dependency imports (used by tests)."""
    for dependency in (
        pytorch_lightning,
        datasets,
        garak_buffs,
        verifiers,
        jellyfish,
        jsonschema,
        torch,
        tinker_data,
    ):
        dependency.reset()


# ---------------------------------------------------------------------------
# Convenience accessors
# ---------------------------------------------------------------------------


def get_datasets_dataset() -> Any | None:
    """Return Hugging Face ``Dataset`` class when the dependency is installed."""
    return datasets.attr("Dataset")


def require_datasets(message: str = "datasets is not installed") -> ModuleType:
    """Ensure the Hugging Face datasets dependency is present."""
    return datasets.require(message)


def get_pytorch_lightning_datamodule() -> Any | None:
    """Return the PyTorch Lightning ``LightningDataModule`` when available."""
    return pytorch_lightning.attr("LightningDataModule")


def require_pytorch_lightning(message: str = "pytorch_lightning is not installed") -> ModuleType:
    """Ensure the PyTorch Lightning dependency is present."""
    return pytorch_lightning.require(message)


def require_verifiers(message: str = "verifiers is not installed") -> ModuleType:
    """Ensure the verifiers dependency is present."""
    return verifiers.require(message)


def require_jellyfish(message: str = "jellyfish is not installed") -> ModuleType:
    """Ensure the jellyfish dependency is present."""
    return jellyfish.require(message)


def require_torch(message: str = "torch is not installed") -> ModuleType:
    """Ensure the PyTorch dependency is present."""
    return torch.require(message)


def get_torch_dataloader() -> Any | None:
    """Return PyTorch ``DataLoader`` when the dependency is installed."""
    torch_module = torch.get()
    if torch_module is None:
        return None

    utils_module = getattr(torch_module, "utils", None)
    if utils_module is None:
        return None

    data_module = getattr(utils_module, "data", None)
    if data_module is None:
        return None

    return getattr(data_module, "DataLoader", None)


# ---------------------------------------------------------------------------
# Extras metadata inspection (impure - queries package metadata)
# ---------------------------------------------------------------------------


def get_installed_extras(
    extras: Iterable[str] | None = None,
    *,
    distribution: str = "glitchlings",
) -> dict[str, bool]:
    """Return a mapping of optional extras to installation availability."""
    try:
        dist = metadata.distribution(distribution)
    except metadata.PackageNotFoundError:
        return {}

    provided = {extra.lower() for extra in dist.metadata.get_all("Provides-Extra") or []}
    targets = {extra.lower() for extra in extras} if extras is not None else provided
    requirements = dist.requires or []
    mapping: dict[str, set[str]] = {extra: set() for extra in provided}

    for requirement in requirements:
        names = _extras_from_requirement(requirement, provided)
        if not names:
            continue
        req_name = _requirement_name(requirement)
        for extra in names:
            mapping.setdefault(extra, set()).add(req_name)

    status: dict[str, bool] = {}
    for extra in targets:
        deps = mapping.get(extra)
        if not deps:
            status[extra] = False
            continue
        status[extra] = all(_distribution_installed(dep) for dep in deps)
    return status


def _distribution_installed(name: str) -> bool:
    try:
        metadata.distribution(name)
    except metadata.PackageNotFoundError:
        return False
    return True


def _extras_from_requirement(requirement: str, candidates: set[str]) -> set[str]:
    req = Requirement(requirement)
    if req.marker is None:
        return set()
    extras: set[str] = set()
    for extra in candidates:
        environment = {k: str(v) for k, v in default_environment().items()}
        environment["extra"] = extra
        if req.marker.evaluate(environment):
            extras.add(extra)
    return extras


def _requirement_name(requirement: str) -> str:
    req = Requirement(requirement)
    return cast(str, req.name)


__all__ = [
    # Core class
    "OptionalDependency",
    # Global instances
    "pytorch_lightning",
    "datasets",
    "garak_buffs",
    "verifiers",
    "jellyfish",
    "jsonschema",
    "torch",
    "tinker_data",
    # Accessors
    "get_datasets_dataset",
    "require_datasets",
    "get_pytorch_lightning_datamodule",
    "require_pytorch_lightning",
    "require_verifiers",
    "require_jellyfish",
    "require_torch",
    "get_torch_dataloader",
    # Utilities
    "reset_optional_dependencies",
    "get_installed_extras",
]
