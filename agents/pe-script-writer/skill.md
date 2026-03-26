---
name: script-writer
description: >
  Use when a Python tool script needs to be created, updated, or fixed.
  Triggers on: "write a tool", "build a script", "Python script for",
  "create a tool for", "fix this tool", "update the script",
  or when any routine step requires a tool that does not exist yet.
  This is a meta-skill — the S.A.R. framework calls it automatically
  when a routine needs a tool. Also handles bug fixes and API changes.
---

# Script Writer Skill

## Goal

Produce a production-ready Python tool that follows the S.A.R. tool standard. Every tool: one job, standard return format, error handling, testable, documented. This skill also updates existing tools when they break or need changes.

## Required Context

Before executing, check:
1. `tools/` directory — scan for existing tools to avoid duplicates
2. `config/.env.example` — see which API keys are already configured
3. `knowledge/tool-stack.md` — API details, rate limits, endpoints (if available)

## Step 1: Classify the Request

Determine what is needed:

**A. New tool** — A tool that does not exist yet
**B. Fix existing tool** — A tool exists but is broken (API changed, bug, auth failure)
**C. Enhance existing tool** — A tool works but needs new capability

### For New Tools

1. Check `tools/` directory for any tool that already does this job
2. Check `departments/product-engineering/tools/utils.py` for shared functions that could help
3. If a similar tool exists, confirm with user: "tools/[name].py already handles [X]. Should I extend it or build a separate tool?"
4. If no duplicate, proceed to Step 2

### For Fixes

1. Read the existing tool file
2. Read the error message or description of the problem
3. Diagnose the root cause (API change, auth issue, data format, logic bug)
4. Fix the specific issue without rewriting the entire tool
5. Test the fix
6. Log the fix in `knowledge/learnings/`

### For Enhancements

1. Read the existing tool file
2. Understand the new requirement
3. Add the capability while maintaining backward compatibility
4. Ensure existing __main__ tests still pass
5. Add new test case for the enhancement

## Step 2: Define the Tool Specification

Before writing any code, document what the tool does:

```
TOOL SPEC:
- Name: [tool_name.py]
- Purpose: [One sentence]
- Category: [Research | Enrichment | Generation | Delivery | Utility]
- Input: [What it receives — parameter names and types]
- Output: [What it returns — always the standard dict]
- Dependencies: [pip packages needed]
- API Keys: [Which .env variables, if any]
- Rate Limits: [If calling an external API]
- Error Cases: [What can go wrong]
```

Get user confirmation on the spec before writing code (unless this skill was invoked automatically by a routine — in that case, proceed).

## Step 3: Write the Tool

Follow this template exactly:

```python
"""
Tool: [NAME]
Purpose: [One sentence]
Inputs: [parameter names and types]
Outputs: dict with success, data, error
Dependencies: [packages]
API Keys: [.env variable names]
"""

import os
import json
from dotenv import load_dotenv

load_dotenv()


def tool_name(param_one: str, param_two: str = None) -> dict:
    """
    [What this function does]

    Args:
        param_one: [description]
        param_two: [description, optional]

    Returns:
        dict: success (bool), data (any), error (str or None)
    """
    try:
        # -- Validate inputs ----------------------------------
        if not param_one:
            return {
                "success": False,
                "data": None,
                "error": "Missing required input: param_one"
            }

        # -- Load API key (if needed) -------------------------
        api_key = os.getenv("API_KEY_NAME")
        if not api_key:
            return {
                "success": False,
                "data": None,
                "error": "API_KEY_NAME not found in .env"
            }

        # -- Execute core logic -------------------------------
        # [The actual work happens here]
        result = None  # Replace with actual logic

        # -- Validate output ----------------------------------
        if not result:
            return {
                "success": False,
                "data": None,
                "error": "No result returned from [operation]"
            }

        # -- Log and return -----------------------------------
        print(f"[TOOL: tool_name] Success.")
        return {"success": True, "data": result, "error": None}

    except Exception as e:
        print(f"[TOOL: tool_name] Error: {str(e)}")
        return {"success": False, "data": None, "error": str(e)}


# -- Direct execution for testing -----------------------------
if __name__ == "__main__":
    # Test with sample data
    test_result = tool_name("test_input")
    print(json.dumps(test_result, indent=2, default=str))
```

### Mandatory Code Rules

1. **Return format is sacred.** Every tool returns `{"success": bool, "data": any, "error": str or None}`. No exceptions. No variations.

2. **Input validation first.** Check all required parameters exist before doing anything else.

3. **API key validation.** If the tool uses an API, check the key exists before making any calls.

4. **try/except wraps everything.** The outer function is always wrapped. Inner operations can have their own try/except for specific error handling.

5. **Print logging.** Every tool prints `[TOOL: name] Success` or `[TOOL: name] Error: message`. This is how routines trace execution.

6. **__main__ block required.** Every tool must be independently runnable for testing.

7. **Docstring required.** Every tool has a module docstring (top of file) AND a function docstring.

8. **No hardcoded secrets.** All API keys via `os.getenv()`. All secrets in `config/.env`.

9. **One function per tool.** The main function is the tool. Helper functions are fine, but the tool IS the main function.

10. **Type hints on all parameters.** Every function signature includes type hints.

## Step 4: Handle Dependencies

If the tool requires pip packages not in the standard library:

1. List all required packages in the module docstring
2. Check if a `requirements.txt` exists in the project root
3. If yes, add the new packages
4. If no, create one
5. Note the installation command: `pip install [package] --break-system-packages`

Common dependencies for GTM Signal Studio tools:

| Package | Use Case |
|---------|----------|
| requests | API calls (Apollo, Clay, Smartlead, fal.ai) |
| python-dotenv | Loading .env files |
| Pillow | Image processing (logo overlay) |
| pandas | CSV/data processing |
| airtable-python-wrapper | Airtable operations |
| beautifulsoup4 | Web scraping |

## Step 5: Update .env.example

If the new tool requires API keys not already in `config/.env.example`:

1. Add the new key name with empty value
2. Add a comment explaining which tool uses it

```
# Used by tools/generate_infographic.py
FAL_API_KEY=
```

## Step 6: Test the Tool

After writing the tool, run it:

1. Execute the `__main__` block with test data
2. Verify the output matches the standard return format
3. Verify error handling by testing with missing inputs
4. If the tool makes API calls, verify the endpoint responds

Test cases to run:
- Happy path (valid inputs → expected output)
- Missing required input → graceful error
- Missing API key → clear error message
- Invalid input type → meaningful error
- API failure (if applicable) → error with useful message

## Step 7: Register the Tool

After the tool is created and tested:

1. If a signal-registry exists, update it to reference the new tool
2. If a routine references a tool that didn't exist, confirm it now points to the correct file
3. Update `knowledge/learnings/` with the new tool creation

## Step 8: Quality Gates

**Gate 1 — Structure:**
- [ ] Module docstring present (purpose, inputs, outputs, deps, keys)
- [ ] Function docstring present (description, args, returns)
- [ ] Type hints on all parameters
- [ ] Standard return format used throughout
- [ ] __main__ block present

**Gate 2 — Safety:**
- [ ] No hardcoded API keys or secrets
- [ ] All API keys loaded via os.getenv()
- [ ] Missing key check before any API call
- [ ] try/except wraps the main function body

**Gate 3 — Quality:**
- [ ] Input validation for all required params
- [ ] Output validation before returning
- [ ] Print logging for success and error paths
- [ ] Error messages are specific and actionable

**Gate 4 — Testing:**
- [ ] __main__ block runs without errors
- [ ] Happy path produces correct output
- [ ] Error paths produce correct error format

**Gate 5 — No Duplicates:**
- [ ] Checked tools/ directory for existing tools
- [ ] No tool already handles this job
- [ ] If similar tool exists, decision documented (extend vs. new)

## Step 9: Output

```markdown
## Tool Created: [tool_name.py]

**Category:** [Research | Enrichment | Generation | Delivery | Utility]
**Location:** tools/[tool_name].py
**Dependencies:** [list]
**API Keys:** [list or "None"]

**What it does:**
[One sentence]

**Test result:**
[Output of __main__ test]

**Quality gates:** All passed.

**Next:** [Any follow-up — e.g., "Add FAL_API_KEY to config/.env"]
```

## Rules

1. One tool, one job. If you need multiple operations, build multiple tools.
2. Return format is non-negotiable. Always `{"success": bool, "data": any, "error": str or None}`.
3. Check for duplicates before building. Always scan `tools/` first.
4. Test before delivering. Never hand over an untested tool.
5. Log everything. New tools, fixes, and enhancements go in improvement-log.md.
6. If fixing a tool, fix the specific issue. Don't rewrite the whole thing unless necessary.

## Self-Improvement

After each run:
- If a tool pattern is reused across multiple tools, extract to utils.py
- If an API's endpoints change, update the hardcoded reference in tool-stack.md
- If test data patterns repeat, create a shared test fixtures file
- If a tool consistently needs the same fix, address the root cause in the template
- Log improvements in `knowledge/learnings/`
