# GECX Post-Call Fine-Tuning — Cursor Project Handoff

**Last updated:** 2026-11-17  
**Status:** GPU/ML environment verified; model inference smoke test not yet confirmed  
**Windows project folder:** `D:\projects\gecx-qwen-setup`  
**WSL location:** `/mnt/d/projects/gecx-qwen-setup`

> **For Cursor:** Treat the **Verified completed** section as established facts from terminal output. Treat everything marked **Planned / not verified** as work still to check or implement. Inspect the repository before assuming files or data are present. Do not overwrite existing files or change dependencies without checking.

## 1. Why we're doing this

The project is a hands-on **applied post-training research** experiment and potential enterprise contact-center offering. The hypothesis: a small, task-specialized open-weight model may approach a frontier model's quality on **healthcare contact-center post-call analysis** while reducing per-call serving cost.

The desired evidence is a **reproducible evaluation and fine-tuning study**, not simply a working demo. A target from the plan is **at least 95% of Gemini's field-level quality at no more than 10% of its serving cost per call**. This is a **hypothesis/aspiration, not a measured result**.

An additional research question: how does quality change with the number of fine-tuning examples (a learning curve), and how well does the model work on call types not seen during training?

## 2. Task definition

**Input:** A synthetic healthcare support-call transcript.  
**Output:** Structured JSON containing:

- `intent`
- `summary` (short)
- `outcome` (`resolved`, `escalated`, `callback_needed`, with taxonomy to be finalized)
- `next_step`
- `sentiment`
- `disposition_code`

Five initial call families: **appointment scheduling, prescription refills, billing questions, referrals, and insurance**. Do **not** include real patient data or PHI. Finalize schema, allowable labels, and disposition-code definitions before formal scoring/training.

## 3. Dataset status and intended design

- **User confirmed:** Synthetic transcripts were spot-checked, and the **first 1,000 are being generated**. Do not assume generation has finished or that the files have been placed in this repo.
- **Research plan:** Approximately **2,000 synthetic transcripts** in total, with an approximately **200-call frozen held-out test set**. Verify the final train/validation/test counts once generation completes.
- Preserve scenario specifications and expected labels where possible; don't rely solely on a model judging its own output.
- Include realistic long/short calls, errors and disfluencies, multiple intents, unresolved calls, ambiguous sentiment, difficult cases, and transcription artifacts.
- Hold out **whole call types or scenario families** to test generalization; avoid near-duplicate leakage between splits.
- Independently review test examples and labels, preferably using a different workflow from generation. Record generator model/version, prompts, sampling parameters, seeds, validation rules, and licensing/terms.
- Synthetic-only scores are **not evidence of real clinical/production validity**. Document this limitation. No real patient information should enter public artifacts.

## 4. Models and evaluations planned

**Primary model:** Qwen3.5-4B (verify exact checkpoint and compatibility at load time).  
**Optional second open model:** Gemma 4 E4B, only if time allows and compatibility/licensing work out.  
**Frontier baseline:** Gemini, with the model version, pricing, prompts, and settings recorded.

Minimum comparisons:

1. Untuned Qwen with fixed baseline prompt.
2. Untuned Qwen with carefully optimized/strong prompt.
3. Fine-tuned Qwen (LoRA; choose BF16 vs quantized method based on measured compatibility).
4. Gemini on the **same held-out test set and schema**.

Metrics:

- Field accuracy and/or macro F1 for `intent`, `outcome`, `disposition_code`, and `sentiment` (avoid treating skewed labels as solved by high raw accuracy).
- Independently rubric-scored summary and next-step quality.
- Schema/valid-JSON rate.
- Unseen call-type and long-vs-short performance.
- Training time and peak VRAM.
- Inference throughput, p95 latency, and **normalized cost per 1,000 calls**, using stated assumptions for local GPU pricing and Gemini API prices.
- Performance vs training-set size, if time allows (e.g. 100 / 250 / 500 / 1,000 examples).

**Non-negotiable:** Freeze evaluation cases and rubric before training. Do not train on held-out data or repeatedly tune prompts to held-out test failures. Use a separate validation set for iteration.

## 5. Verified completed — environment setup

The user executed commands and shared actual terminal output confirming:

| Item | Verified state |
| --- | --- |
| Host OS | Windows 11 |
| WSL distro | `Ubuntu`, WSL2 (Docker Desktop was previously the default WSL distro; Ubuntu was launched and made default) |
| Linux OS | Ubuntu **24.04.4 LTS** |
| Windows project directory | `D:\projects\gecx-qwen-setup` (freshly created) |
| WSL project directory | `/mnt/d/projects/gecx-qwen-setup` |
| Python system version | **3.12.3** |
| Active virtual environment | `(gecx-qwen)`; previously created at `~/venvs/gecx-qwen` |
| GPU | NVIDIA **GeForce RTX 4090**, **24.0 GiB** reported by PyTorch |
| Driver and CUDA in `nvidia-smi` | NVIDIA-SMI **610.57.01**, KMD **610.88**, CUDA UMD **13.3** |
| PyTorch | **2.14.1+cu132** |
| PyTorch CUDA check | `torch.cuda.is_available()` returned **True** |
| Triton | **3.8.0** |
| Triton GPU target | `GPUTarget(backend='cuda', arch=89, warp_size=32)` |
| Unsloth | `import unsloth` succeeded; reported `Unsloth: OK` |

**Problems encountered and status:**

- Early shell was Docker Desktop's WSL distro, not Ubuntu; corrected by launching Ubuntu.
- Earlier Triton JIT output showed `Python.h: No such file or directory`. Following development-header troubleshooting, Triton target detection and Unsloth imports succeeded without that error. **A complete GPU model forward/backward training test has not yet run**, so do not consider kernels fully proven.
- Unsloth still warns: **installed xFormers cannot load with PyTorch 2.14.1+cu132; it falls back to PyTorch attention**. This is **not currently blocking import**, but may affect performance or training. Do not randomly reinstall CUDA/PyTorch/xFormers.
- Some `torch.utils._pytree` Enum deprecation warnings appeared; no blocking error.
- `nvidia-smi` previously reported ~2,983 MiB already in use; account for other GPU workloads.

## 6. Commands to resume / inspect state

Run these in **Ubuntu WSL**, not Docker Desktop:

```bash
cd /mnt/d/projects/gecx-qwen-setup
source ~/venvs/gecx-qwen/bin/activate

which python
python --version
python - <<'PY'
import torch, triton
from triton.runtime import driver
print('torch:', torch.__version__)
print('CUDA:', torch.cuda.is_available())
print('GPU:', torch.cuda.get_device_name(0))
print('Triton:', triton.__version__)
print('Target:', driver.active.get_current_target())
PY

nvidia-smi
```

Recommended storage split:

- Code/configs and manageable JSONL datasets on `D:\projects\gecx-qwen-setup`.
- Python environment and Hugging Face model cache **inside Ubuntu's Linux filesystem** for speed. Example cache setup:

```bash
mkdir -p ~/ai-model-cache
export HF_HOME="$HOME/ai-model-cache"
```

Persist `HF_HOME` later if desirable; it was suggested but **not confirmed set**. Likewise, project subfolders and `.gitignore` were previously suggested, but their creation **has not been verified**. Check before recreating.

## 7. Most recent proposed next action — NOT YET VERIFIED

The previous assistant provided a `scripts/test_qwen.py` example and asked the user to run:

```bash
cd /mnt/d/projects/gecx-qwen-setup
source ~/venvs/gecx-qwen/bin/activate
export HF_HOME="$HOME/ai-model-cache"
python scripts/test_qwen.py
```

**There is no user confirmation that `scripts/test_qwen.py` exists, that Qwen weights were downloaded, or that inference ran successfully.** First inspect files. If absent, create an explicit smoke-test script. The previously suggested loader was:

```python
import torch
from unsloth import FastLanguageModel

model, tokenizer = FastLanguageModel.from_pretrained(
    model_name="unsloth/Qwen3.5-4B",
    max_seq_length=2048,
    load_in_4bit=False,
    load_in_16bit=True,
    full_finetuning=False,
)
FastLanguageModel.for_inference(model)
```

**Compatibility warning:** Check the exact checkpoint, Unsloth support, and the loader/API parameters against the currently installed package before committing to this snippet. `Qwen3.5-4B` is an intended checkpoint name, **not yet confirmed loadable in this environment**. Do not silently substitute a different model; document any change and rationale.

Smoke-test input: a short appointment-scheduling transcript. Verify that the model loads on GPU, produces sensible JSON with the six fields, records peak VRAM, and does not confuse extra reasoning tokens with the final answer. The first call is **only a smoke test**, not a benchmark.

## 8. Concrete next work, in order

### Phase A — Get one untuned model run working

- [ ] Inspect repo and confirm paths, `scripts/`, `data/`, configs, and `.gitignore`.
- [ ] Verify exact Qwen checkpoint availability and compatibility with Unsloth/PyTorch.
- [ ] Download/load Qwen in BF16, unless a justified alternative is needed.
- [ ] Run a single short synthetic call; capture output, VRAM, runtime, errors/warnings.
- [ ] Pin/freeze exact package versions, model revision, tokenizer/template, prompt, and inference configuration.

### Phase B — Build trustworthy evaluation before training

- [ ] Finalize JSON schema, disposition taxonomy, label rules, and output parsing.
- [ ] Import the first 1,000 generated records **once available** and validate format/labels/duplicates.
- [ ] Freeze and version an independently checked evaluation set; maintain a separate validation set.
- [ ] Implement deterministic field scoring, JSON schema validation, and a summary/next-step scoring rubric.
- [ ] Measure untuned Qwen and strong-prompt Qwen. Save item-level predictions as well as aggregates.
- [ ] Run Gemini comparison on identical evaluation data, recording API model ID, pricing assumptions, usage, and settings.

### Phase C — First fine-tuning experiment

- [ ] Convert records into the model's chat-template supervised fine-tuning format.
- [ ] Start with a small subset to validate training (e.g. 50–100 examples), then scale if it works.
- [ ] Prefer standard BF16 LoRA initially if model guidance and VRAM permit; 4-bit QLoRA is a fallback to benchmark rather than an assumption.
- [ ] Log seed, train/validation splits, config, loss, peak VRAM, duration, and adapter output.
- [ ] Evaluate trained model on the *unchanged* frozen test set only at planned milestones.

### Phase D — Research and business outputs

- [ ] Training-data size vs quality curve.
- [ ] Failure analysis: label confusion, hallucinated next steps, long-call degradation, schema errors.
- [ ] Compare cost/latency carefully and transparently; local hardware cost is not automatically zero.
- [ ] Reproducible GitHub repository, model/data cards, limitations, and technical article or paper.
- [ ] Position possible enterprise value as an experimental cost-reduction approach, not a proven product.

## 9. Important research / implementation cautions

1. **Synthetic data bias:** Models may learn artifacts of the generator rather than real-world call behaviors. Include independently authored, realistically noisy, human-reviewed tests; do not claim production generalization.
2. **Health data:** Use synthetic/de-identified material only; avoid patient PHI and any real healthcare transcripts without permissions and governance.
3. **License/terms:** Confirm data-generator terms, Qwen model license/revision, Gemini API usage terms, and rights to release training data or derivatives.
4. **Model comparison:** Match input, schema, evaluation cases, temperature, max output budget, and clear JSON parsing. Some model APIs have differing structured-output capabilities; disclose differences.
5. **Cost:** Measure actual token counts/time and declare local GPU operating-cost assumptions. Distinguish API cost from hardware amortization.
6. **Deployment constraints:** BF16 4B model weights are about 8 GB before overhead; long healthcare transcripts and training activations require additional VRAM. Start with 2K-token smoke tests before full-length examples.
7. **xFormers warning:** Only investigate if actual inference/training fails or performance suffers; avoid unplanned package upgrades.

## 10. Suggested first Cursor instruction

> Inspect `D:\projects\gecx-qwen-setup` (WSL: `/mnt/d/projects/gecx-qwen-setup`) without modifying any existing files. Check whether `scripts/test_qwen.py` exists. I have verified Ubuntu 24.04.4 WSL2, RTX 4090 24GB, torch 2.14.1+cu132, Triton 3.8.0, and Unsloth import. Do not claim model inference or fine-tuning has worked yet. Verify model/loading compatibility, then create or repair a minimal **untuned Qwen3.5-4B BF16 inference smoke test** that produces the six GECX JSON fields from one synthetic healthcare transcript, logs exact package/model revisions and peak GPU memory, and saves results under `results/`. Keep Python environment/cache in Ubuntu, code on D:. Do not train or modify dataset until baseline and frozen evaluation plan are in place.

---

**Project source:** User's `GECX Post-Call Fine-Tuning Plan.md` and subsequent terminal results shared in the conversation. This handoff preserves the current state; it does not imply the model download, smoke test, dataset completion, or fine-tuning have happened.
