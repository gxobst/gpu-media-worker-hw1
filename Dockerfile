FROM nvidia/cuda:12.4.1-runtime-ubuntu22.04

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    HF_HOME=/opt/hf-cache

RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 python3-pip && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt

# Pre-download Sana weights during image build (ungated, no HF token needed)
RUN python3 -c "from diffusers import SanaSprintPipeline; import torch; SanaSprintPipeline.from_pretrained('Efficient-Large-Model/Sana_Sprint_0.6B_1024px_diffusers', torch_dtype=torch.bfloat16)"

COPY records.csv generate.py ./

CMD ["bash", "-c", "export CONTAINER_START_TS=$(date +%s.%N) && python3 generate.py"]