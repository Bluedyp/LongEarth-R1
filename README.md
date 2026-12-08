<div align="center">

# LongEarth-R1

### Benchmarking and Aligning Vision-Language Models for Long-Horizon Earth Observation Reasoning

[![Paper](https://img.shields.io/badge/arXiv-Paper-b31b1b)](https://arxiv.org/abs/2608.13344)
[![Dataset](https://img.shields.io/badge/Hugging_Face-Dataset-ffcc00)](https://huggingface.co/datasets/Bluedyp/LongEarth-Bench)

Yupan Ding · Jing Xiao · Zhenyuan Zhang · Chaofeng Chen · Liang Liao · Gui-Song Xia · Mi Wang

</div>

## 🔥 News

- **[2026.12.07]** 🚀 LongEarth-Bench is now publicly available!
- **[2026.12.01]** 🎉 LongEarth-R1 has been accepted to AAAI 2027!

---

## Overview

LongEarth-R1 studies long-horizon reasoning over satellite image sequences. The accompanying **LongEarth-Bench** benchmark contains **120,367 question–answer (QA) pairs** and **409,579 unique image files**, including derived images. Sequences average **15.77 frame positions** and contain up to **30** positions. Unlike single-image benchmarks, its questions require models to connect evidence across ordered observations.

This repository currently provides the benchmark splits, source-image preparation metadata, and utilities for reconstructing the referenced imagery. The paper describes the benchmark and the LongEarth-R1 training approach.

## Benchmark at a glance

| Split | QA pairs | Frame positions | Unique image files | Unique sequences | Average frames | Maximum frames |
|---|---:|---:|---:|---:|---:|---:|
| Train | 101,940 | 1,624,430 | 362,386 | 82,413 | 15.94 | 30 |
| Test | 18,427 | 274,273 | 47,193 | 14,406 | 14.88 | 30 |
| **Total** | **120,367** | **1,898,703** | **409,579** | **96,819** | **15.77** | **30** |

- **12 tasks** across evolution summarization, spatial reasoning, anomaly identification, and logical prediction.
- **Five source datasets:** DynamicEarthNet, SpaceNet 7, SDSU Midwest Flood 2019, FLAIR #2, and PASTIS-R.
- **30,000 training samples** include structured reasoning traces linking evidence to answers.

Frame positions include **2,051 missing-frame placeholders**. Unique image files are deduplicated by normalized path, exclude placeholders, and include derived images. Unique sequences are deduplicated by ordered image-path sequence. Split, source, task, and image-recipe counts are recorded in `dataset/release_info.json`.

## Dataset access

The released benchmark is available on [Hugging Face](https://huggingface.co/datasets/Bluedyp/LongEarth-Bench). This repository also includes the split JSON files under `dataset/`.

Load the local splits with Python:

```python
import json
from pathlib import Path

data_dir = Path("dataset")
with (data_dir / "train.json").open(encoding="utf-8") as f:
    train = json.load(f)
with (data_dir / "test.json").open(encoding="utf-8") as f:
    test = json.load(f)

print(f"train={len(train):,}, test={len(test):,}")
```

Each record includes an ID, source dataset, task ID and name, ordered image paths in `video`, and the question–answer turns in `conversations`. Optional fields provide timestamps, sensor information, or supporting annotations. Preserve the order of `video` entries, including repeated frames.

## Repository structure

```text
.
├── assets/
│   └── README.md
├── dataset/
│   ├── train.json
│   ├── test.json
│   ├── image_recipes.jsonl.gz
│   ├── release_info.json
│   ├── download_sources.sh
│   └── rebuild_images.py
├── evaluation/
│   └── README.md
├── scripts/
│   └── README.md
├── training/
│   └── README.md
├── CITATION.cff
├── README.md
└── requirements.txt
```

Each reserved directory contains a short README.md so it remains visible on GitHub and explains what belongs there.

## Reconstruct the referenced imagery

The image files are not bundled in this repository. Obtain the source data from the providers below, then reconstruct only the images referenced by the benchmark. Source imagery remains subject to each provider’s terms.

| Source directory | Dataset | Required source files |
|---|---|---|
| `sn7` | [SpaceNet 7](https://spacenet.ai/sn7-challenge/) | `SN7_buildings_train.tar.gz` with monthly `images/*.tif` |
| `dynearth` | [DynamicEarthNet](https://mediatum.ub.tum.de/1650201) | Planet Fusion surface-reflectance GeoTIFFs in `PF-SR` folders |
| `sdsu` | [SDSU Midwest Flood 2019](https://github.com/youngsunjang/SDSU_MidWest_Flood_2019) | Original archive; retain the `Image/*.png` names |
| `flair2` | [FLAIR #2](https://ignf.github.io/FLAIR/FLAIR2/flair_2.html) | Sentinel-2 archives containing `SEN2_sp_*_data.npy` |
| `pastis-r` | [PASTIS-R](https://zenodo.org/records/5735646) | `DATA_S2/S2_*.npy` and `ANNOTATIONS/ParcelIDs_*.npy` from `PASTIS-R.zip` |

Install the Python dependencies:

```bash
python -m pip install -r requirements.txt
```

The helper downloads SpaceNet 7, FLAIR #2, and PASTIS-R archives. For DynamicEarthNet and SDSU it prints the provider pages, where the original imagery must be obtained.

```bash
bash dataset/download_sources.sh sn7 dataset/archives
```

Extract each source into its matching directory under `dataset/raw/`. The expected layout is:

```text
dataset/raw/
├── sn7/
├── dynearth/
├── sdsu/
├── flair2/
└── pastis-r/
```

On Debian or Ubuntu, install Noto Sans CJK Bold for PASTIS-R annotations with `sudo apt install fonts-noto-cjk`. Use `--font` to specify another font path when needed. Then rebuild the referenced images:

```bash
python dataset/rebuild_images.py --raw ./dataset/raw --output ./dataset --workers 8
```

Images are written under `dataset/images/`, matching the relative paths in each example’s `video` field. Use `--sources` to prepare one provider at a time and `--overwrite` to regenerate existing images. The compressed `image_recipes.jsonl.gz` file stores source indices, crop locations, and rendering parameters; it does not contain satellite imagery.

For imagery attribution and usage terms, consult the original dataset pages linked above.

## Citation

If you use this work, please cite the paper:

```bibtex
@misc{ding2026longearth,
  title         = {LongEarth-R1: Benchmarking and Aligning Vision-Language Models for Long-Horizon Earth Observation Reasoning},
  author        = {Yupan Ding and Jing Xiao and Zhenyuan Zhang and Chaofeng Chen and Liang Liao and Gui-Song Xia and Mi Wang},
  year          = {2026},
  eprint        = {2608.13344},
  archivePrefix = {arXiv},
  primaryClass  = {cs.AI}
}
```

GitHub can also use the metadata in `CITATION.cff` to provide a **Cite this repository** option.

## License

This repository does not currently include a standalone license file. Before reusing or redistributing the code or data, check the [dataset page](https://huggingface.co/datasets/Bluedyp/LongEarth-Bench) and the terms of each upstream imagery provider.
