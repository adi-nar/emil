# Executor — Token Management
# Version: 5.0 | Layer: 4 (Executor) | Read by: Executor LLM

---

## Token Budget

**Per-Run Budget:** ~150K tokens

---

## Tracking

```python
class TokenBudget:
    max_tokens = 150000
    used_tokens = 0
    
    def reserve(self, amount):
        if self.used_tokens + amount > self.max_tokens:
            raise TokenBudgetError("Would exceed budget")
    
    def consume(self, amount):
        self.used_tokens += amount
    
    def compress_if_needed(context):
        if len(context) > 2000:
            # Use rtk to compress
            return compress(context)
        return context
```

---

## Compression Triggers

- Observation trace > 2000 tokens
- After EACH iteration
- Before next generation

---

## Failure Modes

If budget EXCEEDED:
- Fail immediately
- Report partial results
- Log remaining work

---

## Critical Notes

1. **Track every call** - Don't miss any
2. **Compress early** - Before hitting limit
3. **Fail fast** - Don't continue with no budget