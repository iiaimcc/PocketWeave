# PocketWeave

**Molecular generation, conditioned by structure.**

A flow-matching toolkit for three-dimensional molecular design, conformer generation and protein–ligand docking. Run models from the command line or use the interactive molecular-design workspace.

[Get started](#get-started) · [Workflows](#workflows) · [Training](#training) · [Evaluation](#evaluation) · [Web application](#web-application)

## Get started

PocketWeave targets Linux with Python 3.11 and an NVIDIA GPU (CUDA 12.1 recommended).

```bash
git clone https://github.com/iiaimcc/PocketWeave.git
cd PocketWeave
mamba create -n pocketweave python=3.11
mamba activate pocketweave
bash scripts/build_env.sh
pocketweave --help
```

For model sampling, obtain authorized pretrained weights from the [v0 collection](https://bits.csb.pitt.edu/files/OMTRA/omtra_v0_weights/) and place each checkpoint directory in `pocketweave/trained_models/`. The CLI selects the appropriate v0 checkpoint for each task automatically. The [v0.1 multitask weights](https://bits.csb.pitt.edu/files/OMTRA/omtra_v0.1_weights/) can be used by passing their checkpoint file explicitly with `--checkpoint`.

Generate molecules around a binding site defined by a receptor and reference ligand:

```bash
pocketweave --task fixed_protein_ligand_denovo_condensed \
  --protein_file receptor.pdb \
  --pocket_ligand reference.sdf \
  --n_samples 50 \
  --output_dir outputs/design
```

A reference ligand is one way to define a pocket. You may instead pass a center with `--pocket_center X Y Z` or specify residue ranges with `--pocket_residues A:123-130,B:50-55`.

Use `POCKETWEAVE_CHECKPOINT_DIR` to configure an alternative checkpoint storage location. Import and configuration compatibility is provided for legacy weight metadata. Load checkpoints only from trusted sources.

## Workflows

Select a task with `--task`.

| Goal | Task | Inputs |
| :--- | :--- | :--- |
| Generate a molecule from scratch | `denovo_ligand_condensed` | — |
| Generate ligand conformations | `ligand_conformer_condensed` | Ligand |
| Design for a binding pocket | `fixed_protein_ligand_denovo_condensed` | Receptor, pocket |
| Dock a ligand | `rigid_docking_condensed` | Receptor, ligand, pocket |
| Design around a pharmacophore | `denovo_ligand_from_pharmacophore_condensed` | Pharmacophore |
| Generate constrained conformers | `ligand_conformer_from_pharmacophore_condensed` | Ligand, pharmacophore |
| Design with pocket and pharmacophore constraints | `fixed_protein_pharmacophore_ligand_denovo_condensed` | Receptor, pocket, pharmacophore |
| Dock with pharmacophore constraints | `rigid_docking_pharmacophore_condensed` | Receptor, ligand, pocket, pharmacophore |

**Conformers and docking**

```bash
pocketweave --task ligand_conformer_condensed \
  --ligand_file molecule.sdf --n_samples 20 --output_dir outputs/conformers

pocketweave --task rigid_docking_condensed \
  --protein_file receptor.pdb --ligand_file ligand.sdf \
  --pocket_ligand ligand.sdf --n_samples 10 --output_dir outputs/docking
```

**Pharmacophore-guided design**

```bash
pocketweave mol2pharm reference.sdf -o constraints.json --pretty

pocketweave --task denovo_ligand_from_pharmacophore_condensed \
  --pharmacophore_file constraints.json --n_samples 100 \
  --output_dir outputs/pharmacophore
```

Pharmacophores may be supplied as JSON, XYZ or SDF. JSON describes spatial features, for example `{"points":[{"name":"Aromatic","x":10.5,"y":20.3,"z":15.2,"enabled":true}]}`.

Use `--n_timesteps` to control integration steps, `--stochastic_sampling` for stochastic integration, and `--n_lig_atoms_mean` / `--n_lig_atoms_std` to configure ligand size. Optional `--metrics` and `--visualize` flags enable evaluation and trajectory output. See `pocketweave --help` for the complete CLI.

## Datasets

Each dataset needs to be prepared separately before training or benchmark evaluation. Follow its own access and redistribution terms.

| Dataset | Default local location | Preparation |
| :--- | :--- | :--- |
| Pharmit | `data/pharmit/` | [Pipeline](pipelines/pharmit_dataset/readme.md) |
| PLINDER | `data/plinder/` | [Pipeline](pipelines/plinder_dataset/readme.md) |
| CrossDocked | `data/crossdocked/internal_split0/` | [Pipeline](pipelines/crossdocked_dataset/README.md) |

Two auxiliary data files are not bundled. Where permitted, restore the following files at their respective local paths and check their published versions:

- [External CrossDocked split](https://github.com/gnina/OMTRA/blob/fe31dc7c6e05545a83a628871240b91803ef3f14/omtra_pipelines/crossdocked_dataset/crossdocked_external_splits/split_by_name.pt) → `pipelines/crossdocked_dataset/crossdocked_external_splits/split_by_name.pt`. SHA-256: `7ba210bc9b8a89034b8e189f26dd055141b0cbcc7aab66898d68e84140ad6e3b`.
- [Filtered PLINDER table](https://github.com/gnina/OMTRA/blob/fe31dc7c6e05545a83a628871240b91803ef3f14/omtra_pipelines/plinder_dataset/plinder_filtered.parquet) → `pipelines/plinder_dataset/plinder_filtered.parquet`. SHA-256: `4a1021d2760f5ff4d8c42e2fa2e935beea33fc7b59d3c7fc00540dd95cf8b049`.

The filtered table is referenced by ligand-size distribution routines. Also see `pipelines/pharmit_utils/pharmit.py` for the prepared Pharmit Zarr dataset interface.

## Training

The Hydra configuration system separates the model, training schedule, task mixtures and data paths. The default configuration is [configs/config.yaml](configs/config.yaml); task mixtures are defined under [configs/task_group/](configs/task_group/).

```bash
python workflows/train.py \
  name=protein_design task_group=pharmit5050_cond_a \
  pharmit_path=data/pharmit plinder_path=data/plinder \
  trainer=distributed trainer.devices=2 num_workers=6 \
  max_steps=600000 edges_per_batch=230000 graph=more_prot
```

Choose the actual number of GPUs and adjust the model, data paths and batch size for your environment. The `task_phases` configuration controls sampling probabilities and `dataset_task_coupling` defines task–dataset associations. Use the Hydra run output directory to locate training artifacts.

## Evaluation

Generate samples and calculate metrics with the [evaluation pipeline](pipelines/docking_eval/readme.md). For a PLINDER generation benchmark:

```bash
python pipelines/docking_eval/docking_eval.py \
  --ckpt_path /path/to/last.ckpt \
  --task fixed_protein_ligand_denovo_condensed \
  --dataset plinder --split test \
  --n_samples 100 --n_replicates 100 --max_batch_size 100 \
  --timeout 2700 \
  --sys_idx_file pipelines/docking_eval/eval_idx_files/plinder_eval_sys_idxs.csv
```

The same pipeline accepts `--samples_dir` for existing structures instead of model sampling. Configure the external scoring software and dataset inputs before running. The evaluation documentation describes metric options and dependencies.

## Web application

Launch the application from the repository root using Docker Compose and the NVIDIA Container Toolkit:

```bash
cd web
docker compose up --build -d
```

Open **http://localhost:5900** to use the frontend. The stack includes a React interface, Python API, Redis queue and GPU worker. Model checkpoints are mounted from `pocketweave/trained_models/`. See [deployment settings](web/START.md) for ports and environment variables.

For command-line use in Docker rather than the web stack, run `docker build -t pocketweave:local .` at the repository root and `source scripts/docker-cli-setup.sh`.

## Development

| Path | Responsibility |
| --- | --- |
| `pocketweave/` | Model, molecular representation, inference and Python API |
| `configs/` | Hydra configuration and experiment defaults |
| `workflows/` | Training and sampling entry points |
| `pipelines/` | Dataset preparation, analysis and evaluation |
| `web/` | API, GPU worker, frontend and Compose deployment |
| `scripts/` | Environment setup and administrative maintenance |
| `notebooks/` | Research demonstrations |
| `tests/` | Integration and compatibility tests |

Existing deployments can keep the same images and Compose service names. Use
`web/` instead of `pocketweave_webapp/`, `workflows/` instead of `routines/`,
and `pipelines/` instead of `pocketweave_pipelines/`. Trusted legacy checkpoint
module names and Hydra resolvers remain supported after importing
`pocketweave`; new code should use the current import names. The original
dataset source links and checksums above remain unchanged.

Run the lightweight CPU integration tests in the installed environment:

```bash
python -m pytest tests/integration/test_mol2pharm.py \
  tests/integration/test_checkpoint_compatibility.py \
  tests/integration/test_cli.py::test_cli_help
```

Full GPU model execution and benchmark reproduction require separately provisioned data and weights.
