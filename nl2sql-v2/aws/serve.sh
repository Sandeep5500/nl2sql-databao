#!/usr/bin/env bash
# vLLM serve command -- byte-for-byte the Modal serve flags, with tensor/data
# parallel as env vars. VLLM_API_KEY must equal the value in ~/.nl2sql/vllm.env on
# the laptop, so the existing run scripts authenticate with no change but --endpoint.
set -euo pipefail
: "${VLLM_API_KEY:?set VLLM_API_KEY (must match ~/.nl2sql/vllm.env on the laptop)}"

MODEL="Qwen/Qwen3.6-35B-A3B"
TP="${TP:-2}"        # tensor-parallel: 2x H100 80GB per replica (the chosen config)
DP="${DP:-1}"        # data-parallel replicas; TP*DP must be <= 8 on p5.48xlarge.
                     # DP=1 -> one faithful TP=2 server (expose 2 GPUs, known-good).
                     # DP=4 -> four copies of the SAME server across all 8 H100s
                     #         (one endpoint, ~4x throughput, no effect on the number).
MAXLEN="${MAXLEN:-60000}"

echo "launching: vllm serve $MODEL  TP=$TP DP=$DP max-model-len=$MAXLEN" >&2
exec vllm serve "$MODEL" \
    --host 0.0.0.0 --port 8000 \
    --served-model-name "$MODEL" \
    --max-model-len "$MAXLEN" \
    --gpu-memory-utilization 0.92 \
    --trust-remote-code \
    --enable-auto-tool-choice \
    --tool-call-parser qwen3_coder \
    --reasoning-parser qwen3 \
    --tensor-parallel-size "$TP" \
    --data-parallel-size "$DP" \
    --api-key "$VLLM_API_KEY"
    # NOTE: no --enforce-eager (an A6000 bus-error workaround; H100 does not need it).
