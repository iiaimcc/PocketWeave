"""Exercise legacy serialized metadata without executing a trained model."""
import importlib
import importlib.machinery
import pickle
import sys
import types

from pocketweave.utils import pocketweave_root
from pocketweave._compat import register_config_resolvers

def test_legacy_import_and_pickle_global():
    legacy = importlib.import_module("omtra.utils")
    assert legacy.omtra_root is pocketweave_root
    assert pickle.loads(b"comtra.utils\nomtra_root\n.") is pocketweave_root

def test_legacy_model_class_global_resolution(monkeypatch):
    # Synthetic model module: checks name resolution, not the pretrained weights.
    target = types.ModuleType("pocketweave.models.pocketweave")
    target.__spec__ = importlib.machinery.ModuleSpec(target.__name__, loader=None)
    class PocketWeave:
        pass
    target.PocketWeave = PocketWeave
    monkeypatch.setitem(sys.modules, target.__name__, target)
    monkeypatch.delitem(sys.modules, "omtra.models.omtra", raising=False)
    try:
        assert pickle.loads(b"comtra.models.omtra\nOMTRA\n.") is PocketWeave
        from hydra.utils import get_class
        assert get_class("omtra.models.omtra.OMTRA") is PocketWeave
    finally:
        sys.modules.pop("omtra.models.omtra", None)

def test_legacy_configuration_resolver():
    from omegaconf import OmegaConf
    register_config_resolvers(OmegaConf, pocketweave_root)
    config = OmegaConf.create({"old": "${omtra_root:}", "new": "${pocketweave_root:}"})
    assert config.old == config.new == pocketweave_root()

def test_checkpoint_directory_configuration(tmp_path, monkeypatch):
    from pocketweave.utils.checkpoints import TASK_TO_CHECKPOINT, get_checkpoint_path_for_task
    task = next(iter(TASK_TO_CHECKPOINT))
    checkpoint = tmp_path / TASK_TO_CHECKPOINT[task]
    checkpoint.parent.mkdir(parents=True)
    checkpoint.touch()
    monkeypatch.delenv("POCKETWEAVE_CHECKPOINT_DIR", raising=False)
    monkeypatch.setenv("OMTRA_CHECKPOINT_DIR", str(tmp_path))
    assert get_checkpoint_path_for_task(task) == checkpoint
    monkeypatch.setenv("POCKETWEAVE_CHECKPOINT_DIR", str(tmp_path))
    assert get_checkpoint_path_for_task(task) == checkpoint


def test_missing_checkpoint_fails_before_gpu_import(tmp_path):
    import subprocess
    import sys
    checkpoint = tmp_path / "missing.ckpt"
    result = subprocess.run([sys.executable, "-m", "pocketweave.cli", "--task",
                             "denovo_ligand_condensed", "--checkpoint", str(checkpoint)],
                            capture_output=True, text=True)
    assert result.returncode != 0
    assert "Checkpoint does not exist" in result.stdout

def test_legacy_pipeline_and_workflow_names():
    for legacy, canonical in (
        ("omtra_pipelines", "pipelines"),
        ("pocketweave_pipelines", "pipelines"),
        ("routines", "workflows"),
        ("pharmit_utils", "pipelines.pharmit_utils"),
    ):
        current = importlib.import_module(canonical)
        old = importlib.import_module(legacy)
        assert list(old.__path__) == list(current.__path__)
