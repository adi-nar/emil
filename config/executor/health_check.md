# Executor — Health Check
# Version: 5.0 | Layer: 4 (Executor) | Read by: Executor LLM

---

## Preflight Validation

Before executing ANY code, run these checks.

---

## Check 1: Data Availability

```python
def check_data_files(step):
    required_files = step.get("data_required", [])
    for filepath in required_files:
        if not exists(filepath):
            raise DataNotFoundError(f"Required file not found: {filepath}")
```

---

## Check 2: Tool Availability

```python
def check_tools_available(step):
    if step.get("tool_name"):
        if not tool_exists(step["tool_name"]):
            raise ToolNotFoundError(f"Tool not available: {step['tool_name']}")
```

---

## Check 3: Parameter Validation

```python
def check_parameters(step):
    # Verify params match tool schema
    # Verify types are correct
    pass
```

---

## Check 4: Hardware Compatibility

```python
def check_hardware(step):
    if not step.get("hardware_compatible"):
        raise HardwareError(f"Step {step['step_id']} incompatible with hardware")
```

---

## Check 5: Token Budget

```python
def check_token_budget(required, remaining):
    if required > remaining:
        raise TokenBudgetError(f"Need {required}, have {remaining}")
```

---

## Failure Handling

If ANY check fails:
- Log the failure
- Escalate to fallback (if defined)
- Report to user

---

## Critical Notes

1. **Run before EVERY step** - No exceptions
2. **Fail fast** - Don't waste tokens on doomed steps
3. **Log everything** - For debugging