"""Compatibility for trusted serialized models and configuration names.

New code must use the pocketweave namespace. Legacy names are resolved only
when imported by older checkpoint/configuration metadata.
"""
from importlib import import_module, util
from importlib.abc import MetaPathFinder, Loader
import sys

_PREFIXES = {"omtra": "pocketweave", "omtra_pipelines": "pipelines",
             "pocketweave_pipelines": "pipelines", "routines": "workflows",
             "pharmit_utils": "pipelines.pharmit_utils"}
_MODULES = {"omtra.models.omtra": "pocketweave.models.pocketweave"}

def _symbol(name):
    if name == "OMTRA":
        return "PocketWeave"
    if name == "OMTRADataset":
        return "PocketWeaveDataset"
    if name.startswith("omtra_"):
        return "pocketweave_" + name[len("omtra_"):]
    return name

class _AliasLoader(Loader):
    def __init__(self, target):
        self.target = target

    def create_module(self, spec):
        return None

    def exec_module(self, module):
        target = import_module(self.target)
        module.__getattr__ = lambda name: getattr(target, _symbol(name))
        if hasattr(target, "__path__"):
            module.__path__ = list(target.__path__)
        module.__doc__ = target.__doc__

class _LegacyFinder(MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        first, _, remainder = fullname.partition(".")
        if first not in _PREFIXES:
            return None
        mapped = _MODULES.get(fullname, _PREFIXES[first] + ("." + remainder if remainder else ""))
        canonical = util.find_spec(mapped)
        if canonical is None:
            return None
        return util.spec_from_loader(fullname, _AliasLoader(mapped),
                                     is_package=canonical.submodule_search_locations is not None)

def install():
    if not any(isinstance(finder, _LegacyFinder) for finder in sys.meta_path):
        sys.meta_path.insert(0, _LegacyFinder())

def register_config_resolvers(omega_conf, root):
    omega_conf.register_new_resolver("pocketweave_root", root, replace=True)
    omega_conf.register_new_resolver("omtra_root", root, replace=True)
