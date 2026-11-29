# Faithful AWS mirror of modal/serve_vllm_qwen36_35b.py.
#
# Same software stack that produced the published 35B numbers: CUDA 12.8.1 *devel*
# (nvcc is mandatory -- the Qwen3-Next gated-delta-rule attention goes through
# FlashInfer, which JIT-compiles its kernel on the first inference; a runtime-only
# image loads fine, answers /v1/models 200, then dies on the first completion with
# "Could not find nvcc" and takes the server with it), vllm==0.18.1, and the
# transformers/regex bump that teaches it the qwen3_5+ architectures.
#
# GPU brand differs from Modal (H100 here vs H200 there) but nothing that decides a
# row's correctness does: same weights, same precision (bf16), same vLLM, same
# sampling. Tensor-parallel degree is a serve.sh env var (default TP=2: two H100
# 80GB hold the ~72GB weights + 60K KV, the alternative the Modal script names).
FROM nvidia/cuda:12.8.1-devel-ubuntu24.04

ENV DEBIAN_FRONTEND=noninteractive
# python3.12-dev is MANDATORY, not optional padding: Triton JIT-compiles
# cuda_utils.c on first inference with `-I/usr/include/python3.12`, so without the
# dev headers gcc dies on "Python.h: No such file or directory". vLLM then reports
# it as `Model architectures ['Qwen3_5MoeForConditionalGeneration'] failed to be
# inspected` and the server crash-loops -- a misleading error that looks like a
# model/arch problem rather than a missing build dependency. Modal's
# add_python="3.12" bundles the headers, which is why its image needs no equivalent.
RUN apt-get update && apt-get install -y --no-install-recommends \
        git python3.12 python3.12-dev python3.12-venv python3-pip curl ca-certificates && \
    rm -rf /var/lib/apt/lists/*

# uv, mirroring the Modal image's uv_pip_install path
RUN curl -LsSf https://astral.sh/uv/install.sh | sh
ENV PATH="/root/.local/bin:/opt/venv/bin:/usr/local/cuda/bin:${PATH}"
RUN uv venv /opt/venv --python 3.12
RUN uv pip install --python /opt/venv/bin/python vllm==0.18.1 "huggingface_hub[hf_transfer]"
# vLLM 0.18.1 pins a transformers that does not know qwen3_5+; the regex floor goes
# with it (a plain reinstall silently downgrades regex). Pin both, exactly as Modal.
RUN uv pip install --python /opt/venv/bin/python -U "transformers==5.5.3" "regex>=2025.10.22"

ENV HF_HUB_ENABLE_HF_TRANSFER=1 \
    VLLM_MLA_DISABLE=1 \
    CUDA_HOME=/usr/local/cuda \
    FLASHINFER_WORKSPACE_BASE=/root/.cache/vllm/flashinfer

COPY serve.sh /serve.sh
RUN chmod +x /serve.sh
ENTRYPOINT ["/serve.sh"]
