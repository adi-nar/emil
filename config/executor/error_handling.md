# Executor — Error Handling
# Version: 5.0 | Layer: 4 (Executor) | Read by: Executor LLM

---

## Error Types and Responses

### Error 1: Tool Not Found
**Response:** Try L4 fallback or next available tool

### Error 2: Execution Timeout
**Response:** Retry once with timeout, then escalate

### Error 3: Invalid Parameters
**Response:** Try with adjusted parameters or fallback

### Error 4: Hardware Error (OOM, CUDA)
**Response:** HALT and report - hardware incompatibility

### Error 5: Code Generation Error
**Response:** Retry generation (max 3 times)

---

## Retry Logic

```
Retry Rules:
- Timeout: retry once with 2x timeout
- Tool error: retry once
- Code error: retry generation max 3 times

After retries exhausted:
- Mark step as "failed"
- Try fallback if exists
- If no fallback: escalate
```

---

## Escalation Path

```
Level 1 failure → Try fallback tool
Level 2 failure → Try code generation
Level 3 failure → Mark failed, continue to next step
```

---

## Logging

All errors must be logged with:
- Error type
- Attempt number
- Error message
- Stack trace

---

## Critical Notes

1. **Don't retry infinitely** - Max 3 attempts per error type
2. **Log everything** - For future debugging
3. **Continue when possible** - Don't halt entire pipeline