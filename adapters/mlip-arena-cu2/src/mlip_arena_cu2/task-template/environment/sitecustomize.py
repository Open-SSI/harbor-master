"""PyTorch 2.6 compatibility for two trusted, fixed package/model files."""

from pathlib import Path

import torch


_trusted_paths = {
    Path("/opt/mlip-arena/model.model").resolve(),
    (Path(torch.__file__).resolve().parent.parent / "e3nn/o3/constants.pt").resolve(),
}
_original_load = torch.load


def _load_trusted_legacy_pickle(*args, **kwargs):
    path = args[0] if args else kwargs.get("f")
    try:
        trusted = Path(path).resolve() in _trusted_paths
    except TypeError:
        trusted = False
    if trusted and "weights_only" not in kwargs:
        kwargs["weights_only"] = False
    return _original_load(*args, **kwargs)


torch.load = _load_trusted_legacy_pickle
