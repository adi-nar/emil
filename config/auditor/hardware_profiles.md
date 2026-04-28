# Auditor — Hardware Profiles
# Version: 5.0 | Layer: 3 (Auditor) | Read by: Auditor LLM

---

## Hardware Profiles

Two main profiles determine tool selection.

---

## M4 Air (Development)

```json
{
  "profile": "m4_air",
  "gpu_vram_gb": 0,
  "cuda": false,
  "max_model_params_b": 8,
  "preferred_backends": ["metal", "cpu"],
  "reject": ["cuda_only", "requires_gpu", "model_gt_8b"]
}
```

**Tool Filtering Rules:**
- Reject any tool requiring CUDA
- Reject tools requiring models > 8B parameters
- Only allow CPU-based or Metal-compatible tools

---

## Blackwell 98GB (Production)

```json
{
  "profile": "blackwell",
  "gpu_vram_gb": 98,
  "cuda": true,
  "max_model_params_b": 70,
  "preferred_backends": ["cuda", "triton"],
  "reject": []
}
```

**Tool Filtering Rules:**
- Allow CUDA tools
- Allow up to 70B parameter models
- Full tool suite available

---

## Resolution

The Auditor resolves hardware from:
1. User-provided JSON (if specified)
2. config/hardware.yaml (default)
3. Default: blackwell

---

## Critical Notes

1. **Executable filters tools** - Executor never sees incompatible tools
2. **No CUDA guards in Executor** - This is handled pre-execution

---

## Related Files

- `config/hardware.yaml` - Config file