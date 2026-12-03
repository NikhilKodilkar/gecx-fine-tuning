# Models (seed4242 / Q8_0)

## LoRA adapter (bf16 winner seed4242)

- WSL source: `/home/nikhil/gecx-training-checkpoints/runB/final_lr2e-4_seed4242/adapter`
- Status: Copied from `\\wsl$\Ubuntu\home\nikhil\gecx-training-checkpoints\runB\final_lr2e-4_seed4242\adapter` into `models/seed4242_adapter/`.

## Q8_0 GGUF

- WSL source: `/home/nikhil/gecx-training-checkpoints/runC/gguf_q8_0_gguf/Qwen3.5-4B.Q8_0.gguf`
- Size: ~4.3G
- SHA256: `5e2ac30975ba16c10cb28a9b2854493ce1414cf2ce84acc544c715deffc7c8f2`
- Status: GGUF ~4.3G **not copied** into release/ (size). Exact source: `/home/nikhil/gecx-training-checkpoints/runC/gguf_q8_0_gguf/Qwen3.5-4B.Q8_0.gguf`  SHA256=`5e2ac30975ba16c10cb28a9b2854493ce1414cf2ce84acc544c715deffc7c8f2`.

To copy GGUF into this folder from WSL:

```bash
mkdir -p /mnt/d/projects/gecx-optimizer/release/models
cp -a /home/nikhil/gecx-training-checkpoints/runC/gguf_q8_0_gguf/Qwen3.5-4B.Q8_0.gguf /mnt/d/projects/gecx-optimizer/release/models/
sha256sum /mnt/d/projects/gecx-optimizer/release/models/Qwen3.5-4B.Q8_0.gguf
```
