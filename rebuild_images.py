import argparse
import gzip
import json
import os
import shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import rasterio
from PIL import Image, ImageDraw, ImageFont
from rasterio.windows import Window


HERE = Path(__file__).resolve().parent
SOURCES = ("sn7", "dynearth", "sdsu", "flair2", "pastis-r")
COLORS = [(0, 232, 255), (255, 226, 64), (255, 79, 191), (105, 255, 96)]
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"


def annotate(array, parcels, ids, font):
    marks = []
    for index, parcel in enumerate(ids):
        mask = parcels == parcel
        if not mask.any():
            raise ValueError(f"Unknown PASTIS-R parcel {parcel}")
        ys, xs = np.where(mask)
        inner = mask.copy()
        inner[1:] &= mask[:-1]
        inner[:-1] &= mask[1:]
        inner[:, 1:] &= mask[:, :-1]
        inner[:, :-1] &= mask[:, 1:]
        edge = mask & ~inner
        thick = edge.copy()
        thick[1:] |= edge[:-1]
        thick[:-1] |= edge[1:]
        thick[:, 1:] |= edge[:, :-1]
        thick[:, :-1] |= edge[:, 1:]
        array[thick] = COLORS[index]
        marks.append((float(xs.mean()), float(ys.mean()), chr(65 + index), COLORS[index]))
    image = Image.fromarray(array)
    draw = ImageDraw.Draw(image)
    for x, y, label, color in marks:
        draw.ellipse((x-8, y-8, x+8, y+8), fill=(18, 22, 20), outline=color, width=2)
        left, top, right, bottom = draw.textbbox((0, 0), label, font=font)
        draw.text((x-(right-left)/2, y-(bottom-top)/2-1), label, font=font, fill=color)
    return image


def dyn_rgb(path):
    with rasterio.open(path) as source:
        bands = source.read([3, 2, 1]).astype(np.float32)
    output = np.zeros_like(bands)
    for i, band in enumerate(bands):
        positive = band[band > 0]
        if positive.size:
            low, high = np.percentile(positive, [1, 99]).astype(np.float32)
            scaled = (band-low)/(high-low) if high > low else band
            output[i] = np.clip(scaled, 0, 1)**np.float32(1/1.2)
    return (output.transpose(1, 2, 0)*255).astype(np.uint8)


def scale_rgb(values, low, high):
    values = values.astype(np.float32)
    image = np.clip((values-low)/(high-low+1e-6), 0, 1)
    return np.rint(image*255).astype(np.uint8)


def apply_scale(values, scale):
    if len(scale)==2:
        return scale_rgb(values, np.asarray(scale[0]), np.asarray(scale[1]))
    return np.stack([np.searchsorted(cutoff, band, side="right").astype(np.uint8)
                     for cutoff, band in zip(scale, values.transpose(2,0,1))], axis=-1)


def flair_frame(values, scale, header):
    if scale is None:
        scale = np.percentile(values, [2, 98], axis=(0, 1))
    frame = Image.fromarray(apply_scale(values, scale))
    if not header:
        return frame
    height, text = header
    canvas = Image.new("RGB", (frame.width, frame.height + height), "white")
    canvas.paste(frame, (0, height))
    ImageDraw.Draw(canvas).text((3, 2), text, fill=(15, 15, 15))
    return canvas


def placeholder(font_path):
    image = Image.new("RGB", (128, 128), (52, 56, 54))
    draw = ImageDraw.Draw(image)
    draw.rectangle((5, 5, 122, 122), outline=(216, 91, 73), width=3)
    font = ImageFont.truetype(font_path, 18)
    for y, t in [(50.75, "MISSING"), (75.75, "IMAGE")]:
        draw.text((63.75, y), t, anchor="mt", fill=(255, 237, 229), font=font)
    return image


def index_files(root, pattern, key):
    result = {}
    for path in sorted(root.rglob(pattern)):
        if not path.is_file():
            continue
        name = key(path)
        if name is None:
            continue
        if name in result:
            raise ValueError(f"Ambiguous upstream asset {name}: {result[name]} and {path}")
        result[name] = path
    return result


def save(image, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    temp = target.with_suffix(target.suffix + ".part")
    if isinstance(image, Path):
        shutil.copyfile(image, temp)
    else:
        image.save(temp, format="TIFF" if target.suffix == ".tif" else "PNG")
    os.replace(temp, target)


def records():
    with gzip.open(HERE / "image_recipes.jsonl.gz", "rt", encoding="utf-8") as stream:
        for line in stream:
            yield json.loads(line)


def main():
    parser = argparse.ArgumentParser(description="Rebuild only the frames referenced by LongEarth-Bench.")
    parser.add_argument("--raw", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=HERE)
    parser.add_argument("--sources", nargs="+", choices=SOURCES, default=SOURCES)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--font", default=FONT)
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    chosen = [r for r in records() if r["source"] in args.sources]
    if args.limit is not None:
        chosen = chosen[:args.limit]
    indexes = {}
    patterns = {
        "sn7": ("*.tif", lambda p: (p.parent.parent.name, p.name) if p.parent.name=="images" else None),
        "dynearth": ("*.tif", lambda p: (p.parent.parent.name+"_"+p.parents[3].name, p.stem)
                     if p.parent.name=="PF-SR" else None),
        "sdsu": ("*.png", lambda p: p.name if p.parent.name=="Image" else None),
        "flair2": ("SEN2_sp_*_data.npy", lambda p: p.name),
        "pastis-r": ("*.npy", lambda p: p.name if p.parent.name in ("DATA_S2","ANNOTATIONS")
                     and p.name.startswith(("S2_","ParcelIDs_")) else None),
    }
    for source in args.sources:
        root = args.raw / source
        if not root.is_dir():
            raise FileNotFoundError(root)
        indexes[source] = index_files(root, *patterns[source])

    def process(record):
        source = record["source"]
        idx = indexes.get(source)
        outputs = [(args.output / f[0], f) for f in record["frames"]]
        pending = [(path, f) for path, f in outputs if args.overwrite or not path.is_file()]
        if pending:
            key = record.get("input")
            if source == "sdsu":
                for path, _ in pending:
                    save(idx[key], path)
            elif source == "sn7":
                with rasterio.open(idx[tuple(key)]) as dataset:
                    for path, f in pending:
                        y, x = f[1:3]
                        rgb = dataset.read([1, 2, 3], window=Window(x, y, 256, 256))
                        save(Image.fromarray(rgb.transpose(1, 2, 0)), path)
            elif source == "dynearth":
                rgb = dyn_rgb(idx[tuple(key)])
                for path, f in pending:
                    y, x = f[1:3]
                    save(Image.fromarray(rgb[y:y+256, x:x+256]), path)
            elif source == "flair2":
                raw = np.load(idx[key], mmap_mode="r")
                for path, f in pending:
                    _, frame, scale, header, _ = f
                    save(flair_frame(raw[frame,[2,1,0]].transpose(1,2,0),scale,header), path)
            elif key is None:
                for path, _ in pending:
                    save(placeholder(args.font), path)
            else:
                raw = np.load(idx[f"S2_{key}.npy"], mmap_mode="r")
                parcels = np.load(idx[f"ParcelIDs_{key}.npy"])
                font = ImageFont.truetype(args.font, 12)
                for path, f in pending:
                    _, frame, ids, scale, _ = f
                    values = raw[frame,[2,1,0]].transpose(1,2,0)
                    rgb = apply_scale(values,scale)
                    save(annotate(rgb, parcels, ids, font), path)
        return len(outputs)

    n = 0
    with ThreadPoolExecutor(args.workers) as pool:
        for i, frames in enumerate(pool.map(process, chosen), 1):
            n += frames
            if i % 100 == 0:
                print(f"{i:,}/{len(chosen):,} groups; {n:,} frames", flush=True)
    print(f"Done: {n:,} frames across {len(chosen):,} groups.")


if __name__ == "__main__":
    main()
