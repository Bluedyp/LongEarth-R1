# LongEarth-Bench

LongEarth-Bench is a dataset for question answering over satellite image sequences.
It contains 120,367 English question–answer pairs across 12 tasks, covering
evolution summarization, spatial reasoning, anomaly identification, and logical
prediction. Imagery is obtained directly from the five source datasets.

## Dataset at a glance

| Split | QA pairs | Image references |
|---|---:|---:|
| Train | 101,940 | 1,624,430 |
| Test | 18,427 | 274,273 |
| Total | 120,367 | 1,898,703 |

## How the QA pairs were constructed

1. Select observations of the same location from each source and arrange them into time series. Keep source identifiers and timestamps where available.
2. Construct questions around observed changes such as building growth, flooding, land-cover change, cloud or snow interference, and crop phenology. Derive answers from the evidence relevant to each question, such as building or land-cover masks, parcel annotations, observation-quality masks, or measured image changes.
3. For controlled anomaly tasks, record the position of repeated or reordered frames. For prediction tasks, use a selected observation as the answer target and supply the context frames to the reader.
4. Write each example as a question–answer pair with its task ID and ordered frame paths.

## JSON format

`dataset/train.json` and `dataset/test.json` are UTF-8 arrays. Each record contains a public
sample ID (`id`), source (`dataset`), task (`task_id`, `task`), ordered
relative image paths (`video`), and the question and answer (`conversations`).
Read `video` in the supplied order, including repeated frames. Optional
fields provide timestamps, sensor information, or supporting annotations.
See `dataset/release_info.json` for source and task counts.

## 1. Obtain the source images

Download and extract the assets below into their matching directories under
`dataset/raw/`. The supplied JSON files define the splits and order the observations.

| Directory under `dataset/raw/` | Upstream download | Required files |
|---|---|---|
| `sn7` | [SpaceNet 7](https://spacenet.ai/sn7-challenge/) | `SN7_buildings_train.tar.gz`, containing monthly `images/*.tif`. |
| `dynearth` | [DynamicEarthNet](https://mediatum.ub.tum.de/1650201) | Planet Fusion surface reflectance: dated GeoTIFFs in `PF-SR` folders. |
| `sdsu` | [SDSU Midwest Flood 2019](https://github.com/youngsunjang/SDSU_MidWest_Flood_2019) | Use the original archive linked by the authors and retain the `Image/*.png` names. |
| `flair2` | [IGN FLAIR #2](https://ignf.github.io/FLAIR/FLAIR2/flair_2.html) | Sentinel-2 imagery archives (train and test), with `SEN2_sp_*_data.npy`. Aerial images are not needed. |
| `pastis-r` | [PASTIS-R](https://zenodo.org/records/5735646) | The optical arrays `DATA_S2/S2_*.npy` and parcel arrays `ANNOTATIONS/ParcelIDs_*.npy` from `PASTIS-R.zip`. Sentinel-1 arrays are not needed. |

For archive downloads, run `bash dataset/download_sources.sh SOURCE dataset/archives`. It downloads
SpaceNet 7, FLAIR #2 or PASTIS-R archives to `dataset/archives/`, and prints the
provider access page for DynamicEarthNet or SDSU. SpaceNet may require an AWS
CLI configuration. Extract downloaded archives into the matching `dataset/raw/`
subdirectories before preparing the images.

Example layout:

```text
dataset/raw/
  sn7/
  dynearth/
  sdsu/
  flair2/
  pastis-r/
```

For imagery attribution and terms, see the source pages linked above.

## 2. Prepare the image inputs

Use Python 3.10+ and install Noto Sans CJK Bold (on Debian/Ubuntu:
`fonts-noto-cjk`). Set `--font` if the font is installed elsewhere.

```bash
python -m pip install -r requirements.txt
python dataset/rebuild_images.py --raw ./dataset/raw --output ./dataset --workers 8
```

The script rebuilds referenced images only. It copies original SDSU PNGs;
crops SpaceNet 7 monthly mosaics; renders and crops DynamicEarthNet Planet
Fusion RGB; renders FLAIR #2 Sentinel-2 B04/B03/B02; and reconstructs
selected PASTIS-R frames with the released per-frame source indices, display
parameters and parcel marks. The recipe is compressed JSON Lines and contains
source indices, crop offsets and rendering parameters, not satellite images.

By default the images are placed under `dataset/images/` beside the released JSON.
With `--output /path/to/dataset`, resolve `video` paths against that root.
Use `--sources` to prepare one provider at a time, or `--overwrite` to
regenerate existing files.



<div align="center">

# LongEarth-R1

### Benchmarking and Aligning Vision-Language Models for Long-Horizon Earth Observation Reasoning

**AAAI 2027**

[![Paper](https://img.shields.io/badge/arXiv-Paper-b31b1b)](https://arxiv.org/abs/2608.13344)
[![AAAI](https://img.shields.io/badge/AAAI-2027-2980b9)](https://aaai.org/)
[![Model](https://img.shields.io/badge/HuggingFace-Model-ffcc00)](https://huggingface.co/)
[![Dataset](https://img.shields.io/badge/HuggingFace-Dataset-ffcc00)](https://huggingface.co/)

<img src="assets/teaser.png" width="95%">

</div>

