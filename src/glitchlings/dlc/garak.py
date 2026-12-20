"""Register Glitchlings as garak buffs for the lifetime of a Python process."""

from __future__ import annotations

import sys
from collections.abc import Iterator
from types import ModuleType
from typing import Any

from ..compat.loaders import garak_buffs
from ..constants import DEFAULT_ATTACK_SEED
from ..util.adapters import coerce_gaggle
from ..zoo import BUILTIN_GLITCHLINGS, get_glitchling_class

__all__ = ["patch_garak", "unpatch_garak"]

_MODULE = "garak.buffs.glitchlings"
_PREFIX = "buffs.glitchlings."
_NAMES = tuple(sorted(g.name for g in BUILTIN_GLITCHLINGS.values()))
_registered: ModuleType | None = None


def _make_module() -> ModuleType:
    """Build native Buff subclasses without importing garak at DLC import time."""
    from garak import _config
    from garak.buffs.base import Buff

    class GlitchlingBuff(Buff):  # type: ignore[misc]
        DEFAULT_PARAMS = {"params": None, "seed": None}
        _supported_params = ("params", "seed")

        def __init__(self, config_root: Any = _config) -> None:
            super().__init__(config_root=config_root)
            seed = self.seed
            if seed is None:
                seed = getattr(getattr(config_root, "run", None), "seed", None)
            if seed is None:
                seed = DEFAULT_ATTACK_SEED
            params = {} if self.params is None else self.params
            if not isinstance(params, dict) or "seed" in params:
                raise ValueError("Use a params dictionary with seed set separately")
            glitchling = get_glitchling_class(type(self).__name__)(**params)
            self._gaggle = coerce_gaggle(glitchling, seed=seed)

        def transform(self, attempt: Any) -> Iterator[Any]:
            """Edit only the final user turn of the copy provided by Buff.buff."""
            prompt = attempt.prompt
            if prompt and prompt.turns and prompt.turns[-1].role == "user":
                message = prompt.last_message()
                if message.text:
                    text = self._gaggle.corrupt(message.text)
                    # garak keeps independent copies for reporting and generation.
                    message.text = text
                    attempt.conversations[0].last_message().text = text
            yield attempt

    module = ModuleType(_MODULE, "Glitchlings text augmentation buffs")
    module.__file__ = __file__  # garak reads the module mtime for plugin metadata
    for name in _NAMES:
        attrs = {"__module__": _MODULE, "__doc__": f"Apply {name} to the final user message."}
        setattr(module, name, type(name, (GlitchlingBuff,), attrs))
    return module


def patch_garak() -> tuple[str, ...]:
    """Expose all built-ins to garak's discovery, configuration and plugin loader.

    Call once before selecting buffs. Repeated calls return the same plugin paths.
    No plugin files or on-disk cache entries are installed.
    """
    global _registered
    paths = tuple(_PREFIX + name for name in _NAMES)
    if _registered is not None:
        return paths

    buffs = garak_buffs.require("Install 'glitchlings[garak]' on Python 3.11+ to use garak buffs.")
    from garak import _plugins

    cache = _plugins.PluginCache.instance()["buffs"]
    if (
        _MODULE in sys.modules
        or hasattr(buffs, "glitchlings")
        or any(path.startswith(_PREFIX) for path in cache)
    ):
        raise RuntimeError(f"Refusing to replace an existing {_MODULE} plugin")

    module = _make_module()
    # garak 0.18 imports by qualified module name but selects from its cache.
    sys.modules[_MODULE] = module
    try:
        entries = {_PREFIX + name: _plugins.plugin_info(getattr(module, name)) for name in _NAMES}
    except BaseException:
        del sys.modules[_MODULE]
        raise
    setattr(buffs, "glitchlings", module)
    cache.update(entries)
    _registered = module
    return paths


def unpatch_garak() -> None:
    """Remove the in-memory registrations and instances created by this DLC."""
    global _registered
    if _registered is None:
        return

    from garak import _plugins, buffs

    cache = _plugins.PluginCache.instance()["buffs"]
    for name in _NAMES:
        cache.pop(_PREFIX + name, None)
        _plugins.PluginProvider._instance_cache.pop(getattr(_registered, name), None)
    if getattr(buffs, "glitchlings", None) is _registered:
        delattr(buffs, "glitchlings")
    if sys.modules.get(_MODULE) is _registered:
        del sys.modules[_MODULE]
    _registered = None


def main() -> None:
    """Forward CLI arguments to garak with the additional buffs registered."""
    already_patched = _registered is not None
    try:
        patch_garak()
    except ModuleNotFoundError as exc:
        raise SystemExit(str(exc)) from exc
    try:
        from garak import cli

        cli.main(sys.argv[1:])
    finally:
        if not already_patched:
            unpatch_garak()


if __name__ == "__main__":
    main()
