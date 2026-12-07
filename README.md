# Untranslatable Words — GPU Media Worker

A batch GPU worker that turns ten "untranslatable" words into illustrated vocabulary flashcards in **one run**. Each card pairs a generated editorial illustration with the word, its language and a short definition — a visual mnemonic for ideas that resist literal translation, and an asset format that can later be paired with pronunciation audio in a multi-agent study pipeline.

This is **Homework 1 (GPU Media Worker)** for the DataTalks.Club × Nebius course [Production AI Agents for Generative Media](https://github.com/DataTalksClub/production-ai-agents-for-media-generation). The deliverable is ten generated assets, a measurement of the run, and a self-hosting-vs-API cost comparison.

> **No live demo URL.** This is a batch job, not a hosted app. The generated assets and the raw run metrics are committed in [`results/`](results/), and a sample card is embedded below.

---

## Problem

Some words carry a feeling that no single English word captures: the German *Fernweh* (longing for distant places), the Japanese *Tsundoku* (buying books and letting them pile up), the Portuguese *Saudade*. A plain glossary entry is easy to forget because it gives no image to hold on to.

Generating one such card with a hosted image API is easy, but doing it for hundreds of vocabulary records turns per-call fees and cold-start latency into the dominant cost. The interesting engineering question is what one *batch* run on a preemptible GPU actually costs per asset, and how many assets it takes before self-hosting beats the API.

This project answers that with a deliberately small, fully reproducible run: ten prompts, one container, one model load, ten generations, and a cost breakdown split into fixed and marginal cost.

---

## Demo

One generated card, straight from `results/`:

![Fernweh flashcard](results/card_01_fernweh.png)

The worker applies one shared style suffix to every prompt (`flat editorial vector illustration on warm cream paper, centered composition, clean lines, no text, no letters`) so the ten cards look like a single set rather than ten unrelated images. The text is added after generation with Pillow, which keeps the model from trying to render letters.

More samples: [Komorebi](results/card_02_komorebi.png) · [Tsundoku](results/card_06_tsundoku.png) · [Meraki](results/card_09_meraki.png) · [all ten records](records.csv)

Example output of the cost analysis (see [Cost analysis](#cost-analysis) for the full breakdown):

```text
GPU: NVIDIA L40S @ $0.79/hr
Fixed cost per run (startup + load): $0.00202
Cost per asset (N=10): $0.00032
Question 6 (Median gen time, s): 0.4385
Question 7 (Projected cost at N=1000, USD): 0.000123
```

---

## Homework 1 answers at a glance

| # | Question | Answer | Evidence |
|---|---|---|---|
| 1 | Creative idea | Illustrated flashcards for untranslatable words, using one consistent editorial style so they can later pair with pronunciation audio in a multi-agent study pipeline. | [records.csv](records.csv), [`generate.py`](generate.py) |
| 2 | Model | `Efficient-Large-Model/Sana_Sprint_0.6B_1024px_diffusers` (Sana Sprint 0.6B) | [`generate.py:12`](generate.py), [`results/metrics.json`](results/metrics.json) |
| 3 | Modality | Image | [`generate.py`](generate.py), [`results/*.png`](results/) |
| 4 | How it was run | Batch Job — a GPU container whose entrypoint records startup time and writes to `OUTPUT_DIR` (default `/mnt/output`). **Confirm against the run you submitted.** | [`Dockerfile`](Dockerfile), [`generate.py:31-35`](generate.py) |
| 5 | GPU | NVIDIA L40S | [`results/metrics.json`](results/metrics.json) |
| 6 | Median generation time per asset | **0.4385 s** | [`results/metrics.json`](results/metrics.json) |
| 7 | Projected cost per asset at N=1000 | **$0.0001232** | [`analyze_costs.py`](analyze_costs.py), calculation below |

---

## Does it work well?

### Evaluation and measurement

There is **no automated image-quality evaluation** in this submission. The homework is about generating and *measuring* a run, so the evaluation here is a timing and cost measurement, not a quality score. The ten generated cards are committed so a reviewer can inspect them manually.

What was measured, from a single ten-asset run on an L40S:

| Metric | Value |
|---|---|
| Container startup | 4.1932 s |
| Model load | 5.0255 s |
| Median generation per asset | 0.4385 s |
| Mean generation per asset | 0.5522 s |
| Slowest asset (first, warm-up) | 1.6008 s |
| Ten generations, total | 5.5216 s |
| Whole run | 14.7403 s |

Raw per-asset times are in [`results/metrics.json`](results/metrics.json). The first asset is roughly 3–4× slower than the rest (1.60 s vs ~0.42 s), which is consistent with one-off kernel warm-up; that is why the median is the better headline number for a steady-state asset and the mean is used for the conservative cost projection.

To rerun the measurement, run the job again and replace `results/metrics.json`; then run `python analyze_costs.py`.

### Testing

**No automated test suite.** The project is a single-script batch worker, and no tests are included. Verification is by inspecting the ten committed PNGs and by re-running `analyze_costs.py` against the committed metrics. This is a known gap, listed under [Limitations](#limitations).

### Monitoring / run artifacts

There is no dashboard or live monitoring. The run writes [`results/metrics.json`](results/metrics.json) — model ID, GPU name, asset count, startup, model load, median/mean generation time and every per-asset time — alongside the ten PNGs. That file is the only runtime telemetry, and it is what the cost script reads.

---

## Cost analysis

The run used a preemptible L40S in **eu-north1** at **$0.79/hour**, taken from the Nebius Compute cost estimate for this run (the rate configured in [`analyze_costs.py:4`](analyze_costs.py)):

| Line item | Estimate |
|---|---|
| Preemptible NVIDIA L40S Intel — GPU, 1 GPU | $0.02/min |
| Preemptible NVIDIA L40S Intel — CPU, 8 vCPU | $0.02/min |
| Preemptible NVIDIA L40S Intel — RAM, 32 GiB | $0.01/min |
| Disk (Network SSD), 250 GiB | $0.01/min |
| **Total compute + storage** | **$0.03/min = $0.79/hour** |

At $0.79/hour, one GPU-second costs $0.00021944.

| Cost component | Calculation | Value |
|---|---|---|
| Fixed cost per run | (4.1932 + 5.0255 s) × $0.00021944 | **$0.002023** |
| Marginal cost per asset | 0.5522 s × $0.00021944 | **$0.0001212** |
| Cost per asset at N=10 | $0.002023 / 10 + $0.0001212 | **$0.0003235** |
| Cost per asset at N=1000 | $0.002023 / 1000 + $0.0001212 | **$0.0001232** |
| Whole 10-asset run | 14.7403 s × $0.00021944 | **$0.003235** |

### Self-host vs per-call API

The closest per-call equivalent is `fal-ai/sana/sprint` on fal.ai, which sells the same Sana Sprint model at **$0.0025 per megapixel** ([model card](https://fal.ai/models/fal-ai/sana/sprint/llms.txt), checked 2026-12-07). The worker generates 1024×1024 images (~1 MP), so the comparison price is **$0.0025 per image**. Replicate's `nvidia/sana` is another host, but charges per-run rather than per-image, so fal is the cleaner like-for-like comparison.

Breakeven solves `fixed / N + marginal = api_price`:

```text
N = 0.002023 / (0.0025 - 0.0001212) ≈ 0.85 assets
```

So self-hosting is already cheaper on the **first** asset of a batch of this size — the fixed startup and load cost is tiny compared with the per-call price, and the marginal generation cost is about **21× lower** than the API price. At N=1000, self-hosting costs about **$0.0001232** per asset versus **$0.0025** via the API (roughly 20× cheaper).

This comparison is directional: it uses compute time only. It excludes image-build time, container registry and object-storage egress, and any idle time while an Endpoint stays `RUNNING`. Those items matter for a real deployment but do not change the order of magnitude here.

---

## Quickstart

### Prerequisites

- Python 3.12+ (the course uses `uv`; this repo has a plain `requirements.txt`)
- Docker with NVIDIA Container Toolkit
- A CUDA-capable NVIDIA GPU (the reference run used an L40S)
- A [Nebius AI Cloud](https://console.nebius.com/) project with GPU credits for the cloud path, or your own CUDA GPU for the local path
- Network access to Hugging Face for the Sana weights (the image downloads them at build time)

### Reproduce locally

```bash
git clone https://github.com/gxobst/gpu-media-worker-hw1.git
cd gpu-media-worker-hw1

pip install -r requirements.txt

# Generate all ten cards into ./results
OUTPUT_DIR=./results python generate.py

# Recompute the cost report from results/metrics.json
python analyze_costs.py
```

On Windows PowerShell, set the output directory inline instead:

```powershell
$env:OUTPUT_DIR = "./results"
python generate.py
python analyze_costs.py
```

### Build and run the container

```bash
docker build -t gpu-media-worker-hw1 .
docker run --gpus all \
  -e CONTAINER_START_TS=$(date +%s.%N) \
  -v "$PWD/results:/mnt/output" \
  gpu-media-worker-hw1
```

The image bakes the Sana weights into `/opt/hf-cache` at build time, so the GPU run does not pay a download. `CONTAINER_START_TS` lets the script measure startup separately from model load; the `Dockerfile` CMD sets it automatically.

---

## Data and configuration

### Input data

[`records.csv`](records.csv) is the only data input. Each row has `id`, `term`, `language`, `meaning` and `visual_prompt`. The ten records are: Fernweh (German), Komorebi (Japanese), Sobremesa (Spanish), Hygge (Danish), Waldeinsamkeit (German), Tsundoku (Japanese), Saudade (Portuguese), Fika (Swedish), Meraki (Greek) and Wanderlust (German).

To generate a different set, replace the rows and keep the same columns. Seeds are deterministic (`42 + id`), so the same record and model produce the same image.

### Environment variables

| Variable | Default | Purpose |
|---|---|---|
| `CONTAINER_START_TS` | now | Unix timestamp at container start; used to measure startup time |
| `OUTPUT_DIR` | `/mnt/output` | Directory for the ten PNGs and `metrics.json` |

No API keys or secrets are needed: the model is open-weight and the weights are ungated.

### Dependencies

[`requirements.txt`](requirements.txt) lists `torch`, `diffusers`, `transformers`, `accelerate`, `pillow`, `sentencepiece` and `protobuf` with minimum versions. They are lower bounds, not pins — see [Limitations](#limitations).

---

## Deployment

There is no public deployment, which is appropriate for a batch homework run. The intended cloud path is a **Nebius Serverless AI Job**: the Dockerfile packages the worker, the Job mounts an output location at `/mnt/output`, and the container stops as soon as `generate.py` exits, so nothing bills while idle. An Endpoint would bill while `RUNNING` even with no requests, which is the wrong shape for this workload.

To deploy your own version, build and push the image to a registry your Job can pull from, create a preemptible L40S Job with that image, mount an S3-compatible output bucket at `/mnt/output`, and collect the PNGs plus `metrics.json` when the Job completes. Then update `GPU_PRICE_PER_HOUR` in [`analyze_costs.py`](analyze_costs.py) to the rate shown in your Job details and rerun it.

---

## Architecture

```mermaid
flowchart LR
    CSV["records.csv<br/>10 words + visual prompts"] --> IMG["Docker image<br/>deps + Sana weights baked in"]
    IMG --> JOB["One batch run<br/>preemptible L40S"]
    JOB --> LOAD["Model load<br/>bfloat16 on CUDA"]
    LOAD --> GEN["generate.py<br/>seed 42+id, 2 steps, CFG 4.5"]
    GEN --> CARD["Pillow compositing<br/>512×640 card + caption"]
    CARD --> OUT["results/<br/>10 PNGs + metrics.json"]
    OUT --> COST["analyze_costs.py<br/>fixed / marginal cost + breakeven"]
```

The flow is one startup, one model load, ten generations. `generate.py` times each phase with `time.perf_counter()` and `torch.cuda.synchronize()`, writes the cards and a `metrics.json`, and prints the same JSON to stdout. `analyze_costs.py` is a separate, CPU-only step, so the cost math can be rerun without a GPU.

---

## Project structure

```text
.
├── Dockerfile            # GPU worker image; bakes in Sana weights, sets startup timestamp
├── requirements.txt      # Python dependencies for the worker
├── generate.py           # Loads Sana, generates 10 cards, writes metrics.json
├── analyze_costs.py      # CPU-only cost report, API comparison and breakeven
├── records.csv           # Input: 10 untranslatable words and their visual prompts
└── results/
    ├── card_01_fernweh.png … card_10_wanderlust.png
    │                       # Generated 512×640 flashcards (the 10 submitted assets)
    └── metrics.json      # Raw timings for the run
```

---

## Decisions and trade-offs

- **Sana Sprint 0.6B over a larger image model.** It generates a 1024px image in ~0.44 s median, which makes a ten-asset batch finish in seconds. The trade-off is detail and prompt fidelity: these are clean editorial illustrations, not photorealistic output. That was the right fit for flashcards.
- **Preemptible L40S over an on-demand GPU or an Endpoint.** At $0.79/hour (eu-north1) it keeps the whole run around $0.0032, and a batch Job stops billing when it finishes. The trade-off is that the GPU can be reclaimed mid-run; for a ten-asset, ~15-second job the exposure is negligible.
- **Weights baked into the image over loading at runtime.** Moving the Hugging Face download into `docker build` means the GPU bills only for compute. The trade-off is a larger image and a rebuild whenever the model changes.
- **Two inference steps over more.** The default is fast enough for the flat-vector style; more steps would improve detail at roughly linear cost. This keeps the headline "cost per asset" low.
- **Pillow captions over in-image text.** Diffusion models still struggle with legible letters. Drawing the term, language and meaning after generation guarantees correct text.
- **Deterministic seeds (`42 + id`).** Makes the run reproducible for reviewers and lets a future run regenerate one card without changing the others.

---

## CI/CD

There is no CI/CD pipeline. Nothing runs automatically on push: no linting, no tests, no rebuild, no deployment. The Dockerfile is built manually. Given the size of the project this is acceptable, but it is called out here rather than implied otherwise.

---

## Limitations

- **No automated tests and no quality evaluation.** Correctness is checked by looking at the committed PNGs, not by a scoring script.
- **Dependencies are lower bounds, not pinned.** `requirements.txt` uses `>=`, so a rebuild months later may resolve different versions and produce different images. The course's Docker lesson recommends pinned versions for reproducibility.
- **The $0.79/hour rate is a cost estimate**, not a final invoice. Per-minute line items are rounded in the Nebius console, and spot prices can change; re-check Billing → Usage after the run.
- **The 10-asset cost excludes egress and image-build time**, so it covers only the compute and disk in the estimate above.
- **No authentication, no API layer and no object-storage integration in the code itself** — output goes to a mounted path. The bucket wiring is the Job's responsibility.
- **A preemptible GPU can be interrupted.** This run is short enough that it is not a practical issue, but the script does not checkpoint or resume.

---

## Future work

- Pin exact dependency versions (or move to `uv.lock`) and re-run to confirm the same cards.
- Add a small image-quality check — e.g. verify each PNG is non-blank, has the expected dimensions and contains distinct content — so a broken run fails loudly.
- Add pronunciation audio for each term with a TTS model, turning the flashcard set into a true multimodal study asset (this is the natural Homework 3 / capstone extension).
- Add a `--limit` and `--resume` flag so a larger batch can survive a spot interruption without redoing finished records.
- Wire the worker behind a small FastAPI endpoint for on-demand generation, and measure the Endpoint's idle cost separately from the Job's cost.

---

## Self-evaluation against Homework 1

| Criterion | Status | Evidence |
|---|---|---|
| 10 media assets in one run | Met | 10 PNGs in [`results/`](results/) |
| Notebook or `.py` script | Met | [`generate.py`](generate.py) |
| Report model, generation time, cost per asset and creative idea | Met | [answers](#homework-1-answers-at-a-glance), [cost analysis](#cost-analysis) |
| Find a per-call API price for the same/equivalent model | Met | fal.ai `sana/sprint` at $0.0025/MP, [linked](https://fal.ai/models/fal-ai/sana/sprint/llms.txt) |
| Compute self-host breakeven in number of assets | Met | ~0.85 assets, [calculation](#self-host-vs-per-call-api) |
| Project cost per asset to N=1000 | Met | $0.0001232 |
| Measure startup, model load and per-asset time | Met | [`results/metrics.json`](results/metrics.json) |

This is a self-assessment, not the reviewer's score. The two items a reviewer should check carefully are the run mode (Job vs DevLab vs Endpoint) and the fact that $0.79/hour is a console estimate rather than a final invoice; both are noted in [Limitations](#limitations).
