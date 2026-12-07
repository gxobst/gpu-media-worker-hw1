import csv
import json
import os
import statistics
import time
from pathlib import Path

import torch
from diffusers import SanaSprintPipeline
from PIL import Image, ImageDraw, ImageFont

MODEL_ID = "Efficient-Large-Model/Sana_Sprint_0.6B_1024px_diffusers"
STYLE_SUFFIX = (
    ", flat editorial vector illustration on warm cream paper, "
    "centered composition, clean lines, no text, no letters"
)


def make_card(art: Image.Image, term: str, language: str, meaning: str) -> Image.Image:
    card = Image.new("RGB", (512, 640), color=(250, 246, 238))
    card.paste(art.resize((512, 512)), (0, 0))
    draw = ImageDraw.Draw(card)
    font_lg = ImageFont.load_default(size=24)
    font_sm = ImageFont.load_default(size=15)
    draw.text((24, 528), f"{term}  [{language}]", fill=(30, 30, 35), font=font_lg)
    draw.text((24, 568), meaning, fill=(90, 90, 100), font=font_sm)
    return card


def main() -> None:
    container_start_ts = float(os.environ.get("CONTAINER_START_TS", time.time()))
    startup_s = max(0.0, time.time() - container_start_ts)

    out_dir = Path(os.environ.get("OUTPUT_DIR", "/mnt/output"))
    out_dir.mkdir(parents=True, exist_ok=True)

    t0 = time.perf_counter()
    pipe = SanaSprintPipeline.from_pretrained(
        MODEL_ID,
        torch_dtype=torch.bfloat16,
    ).to("cuda")
    torch.cuda.synchronize()
    model_load_s = time.perf_counter() - t0

    with open("records.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    per_item_s = []
    for row in rows:
        item_t0 = time.perf_counter()
        generator = torch.Generator(device="cuda").manual_seed(42 + int(row["id"]))
        image = pipe(
            prompt=row["visual_prompt"] + STYLE_SUFFIX,
            num_inference_steps=2,
            guidance_scale=4.5,
            generator=generator,
        ).images[0]
        torch.cuda.synchronize()

        card = make_card(image, row["term"], row["language"], row["meaning"])
        card.save(out_dir / f"card_{int(row['id']):02d}_{row['term'].lower()}.png")
        per_item_s.append(round(time.perf_counter() - item_t0, 4))

    metrics = {
        "model_id": MODEL_ID,
        "gpu_name": torch.cuda.get_device_name(0),
        "n_assets": len(per_item_s),
        "startup_s": round(startup_s, 4),
        "model_load_s": round(model_load_s, 4),
        "median_gen_s": round(statistics.median(per_item_s), 4),
        "mean_gen_s": round(statistics.mean(per_item_s), 4),
        "per_item_s": per_item_s,
    }

    (out_dir / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()