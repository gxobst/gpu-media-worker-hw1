import json

# Preemptible L40S in eu-north1: $0.03/min = $0.79/hour (Nebius Compute cost estimate)
GPU_PRICE_PER_HOUR = 0.79
GITHUB_URL = "https://github.com/gxobst/gpu-media-worker-hw1"

with open("results/metrics.json", encoding="utf-8") as f:
    m = json.load(f)

price_per_sec = GPU_PRICE_PER_HOUR / 3600.0
fixed_cost_usd = (m["startup_s"] + m["model_load_s"]) * price_per_sec
marginal_cost_usd = m["mean_gen_s"] * price_per_sec

cost_n10 = (fixed_cost_usd / m["n_assets"]) + marginal_cost_usd
cost_n1000 = (fixed_cost_usd / 1000) + marginal_cost_usd

print(f"GPU: {m['gpu_name']} @ ${GPU_PRICE_PER_HOUR:.2f}/hr")
print(f"Fixed cost per run (startup + load): ${fixed_cost_usd:.5f}")
print(f"Cost per asset (N={m['n_assets']}): ${cost_n10:.5f}")
print(f"Question 6 (Median gen time, s): {m['median_gen_s']:.4f}")
print(f"Question 7 (Projected cost at N=1000, USD): {cost_n1000:.6f}\n")

print("--- COPY-PASTE LINKEDIN POST ---")
print(f"""Completed Module 1 of Production AI Agents for Generative Media!

I ran Sana on Nebius Serverless AI and generated this illustrated vocabulary flashcard (attached).
It takes {m['median_gen_s']:.2f} s to generate one asset (median of 10).
At 1000 assets, one costs about ${cost_n1000:.6f}.

The idea: visual mnemonic flashcards for untranslatable idioms across languages, built with consistent editorial vector styling so they can pair with pronunciation audio in a multi-agent study pipeline.

My code: {GITHUB_URL}

@DataTalksClub @Nebius""")