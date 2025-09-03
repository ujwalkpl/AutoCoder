import os, re, json, subprocess, textwrap, uuid, shutil, time, pathlib
from dataclasses import dataclass
from typing import List, Dict, Any
import requests
from pydantic import BaseModel, Field, ValidationError
import typer
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("BASE_URL", "https://api.openai.com")
API_KEY  = os.getenv("API_KEY")
MODEL    = os.getenv("MODEL", "gpt-4o-mini")

assert API_KEY, "Set API_KEY in .env"
CHAT_URL = BASE_URL.rstrip("/") + "/v1/chat/completions"

def llm(messages: List[Dict[str, str]], temperature=0.2, max_tokens=2000) -> str:
    headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
    payload = {"model": MODEL, "messages": messages, "temperature": temperature, "max_tokens": max_tokens}
    r = requests.post(CHAT_URL, headers=headers, json=payload, timeout=120)
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]

# ---------------------------
# Simple patch format
# FILE:path
# <code...>
# <<END>>
# Repeat...
# ---------------------------
FILE_BLOCK_RE = re.compile(r"FILE:(?P<path>.+?)\n(?P<code>.*?)(?:\n<<END>>|$)", re.DOTALL)

def parse_file_patches(text: str) -> Dict[str, str]:
    files = {}
    for m in FILE_BLOCK_RE.finditer(text.strip()):
        path = m.group("path").strip()
        code = m.group("code")
        files[path] = code.rstrip() + "\n"
    return files

def write_files(root: pathlib.Path, files: Dict[str, str]):
    for rel, code in files.items():
        fp = root / rel
        fp.parent.mkdir(parents=True, exist_ok=True)
        fp.write_text(code, encoding="utf-8")

class Spec(BaseModel):
    package_name: str
    modules: List[str] = Field(..., description="Python module filenames inside src/<package_name>/ (e.g., utils.py)")
    summary: str

class BuildState(BaseModel):
    user_request: str
    spec: Spec | None = None
    workspace: str
    iterations: int = 0
    max_iterations: int = 5
    last_pytest_output: str = ""
    done: bool = False

# ---------------------------
# Agent system prompts
# ---------------------------
PLANNER_SYS = """You are a senior software planner.
Produce a JSON spec for a small, modular Python package that fulfills the user's request.

Return STRICT JSON with keys:
- package_name: string, pythonic, no spaces
- modules: array of STRINGS with .py filenames (e.g., ["gcd_lcm.py","prime.py"])
- summary: short string

Rules:
- modules MUST be strings, not objects; each is a filename under src/<package_name>/
- No extra keys. No comments. JSON only."""

CODER_SYS = """You are a precise Python code generator.
You will output files using the exact patch format:
FILE:relative/path.py
<code>
<<END>>
Rules:
- Create a minimal, clean Python package under src/<package_name>/ plus a README.md.
- Add docstrings and type hints.
- DO NOT include explanations—only file blocks."""

TESTER_SYS = """You write Pytest tests.
Output ONLY file patches for tests under tests/. Use the same patch format.
Aim for >90% function coverage when reasonable. Keep tests clear and deterministic."""

REVIEWER_SYS = """You are a code reviewer & fixer.
Given pytest failures (or lints), produce ONLY file patches to fix the issues.
Do not add new files unless necessary. Keep changes minimal and correct."""

# ---------------------------
# Agents
# ---------------------------
def plan_spec(state: BuildState) -> BuildState:
    messages = [
        {"role": "system", "content": PLANNER_SYS},
        {"role": "user", "content": f"User request:\n{state.user_request}\nRespond with JSON only."},
    ]
    content = llm(messages)

    def _normalize(content_str: str) -> dict:
        import json, re
        data = json.loads(content_str)

        # Ensure required keys
        pkg = data.get("package_name", "package").strip()
        pkg = re.sub(r"[^a-zA-Z0-9_]", "_", pkg)
        pkg = pkg.lower() or "package"

        modules = data.get("modules", [])
        norm_modules: list[str] = []

        for m in modules:
            if isinstance(m, str):
                fname = m.strip()
            elif isinstance(m, dict):
                # accept {"name":"prime", ...} or {"filename":"prime.py", ...}
                fname = (m.get("filename") or m.get("name") or "").strip()
            else:
                fname = ""

            if not fname:
                continue
            # enforce .py and no path parts
            fname = fname.split("/")[-1]
            if not fname.endswith(".py"):
                fname += ".py"
            norm_modules.append(fname)

        # dedupe, keep order
        seen = set()
        norm_modules = [x for x in norm_modules if not (x in seen or seen.add(x))]
        if not norm_modules:
            norm_modules = ["core.py"]

        summary = str(data.get("summary", f"{pkg} package")).strip()

        return {
            "package_name": pkg,
            "modules": norm_modules,
            "summary": summary,
        }

    try:
        normalized = _normalize(content)
    except Exception:
        # Retry once asking strictly for valid JSON with modules as strings
        content = llm(messages + [{"role": "user", "content": "Return STRICT JSON. modules must be an array of strings like [\"a.py\",\"b.py\"]."}])
        normalized = _normalize(content)

    state.spec = Spec.model_validate(normalized)
    return state

def generate_code(state: BuildState) -> Dict[str, str]:
    assert state.spec
    pkg = state.spec.package_name
    template = f"""
Goal:
{state.user_request}

Spec:
{state.spec.model_dump_json(indent=2)}

Create files for:
- src/{pkg}/__init__.py (export public APIs)
- src/{pkg}/(modules listed)
- README.md with usage example
- pyproject.toml configured for pytest

Remember: Output ONLY file patches.
"""
    messages = [
        {"role": "system", "content": CODER_SYS},
        {"role": "user", "content": template.strip()},
    ]
    return parse_file_patches(llm(messages, max_tokens=4000))

def generate_tests(state: BuildState) -> Dict[str, str]:
    assert state.spec
    pkg = state.spec.package_name
    hint = f"Package path is src/{pkg}. Import as `{pkg}` in tests."
    messages = [
        {"role": "system", "content": TESTER_SYS},
        {"role": "user", "content": f"Write Pytest tests to validate features. {hint}\nAim for thorough coverage."},
    ]
    return parse_file_patches(llm(messages, max_tokens=3000))

def review_and_fix(state: BuildState) -> Dict[str, str]:
    assert state.spec
    context = textwrap.dedent(f"""
    Pytest output (failures / errors / tracebacks):
    ```
    {state.last_pytest_output[:8000]}
    ```
    Provide ONLY minimal file patches to fix failing tests or runtime errors.
    """).strip()
    messages = [
        {"role": "system", "content": REVIEWER_SYS},
        {"role": "user", "content": context},
    ]
    return parse_file_patches(llm(messages, max_tokens=3000))

# ---------------------------
# Local tooling
# ---------------------------
def init_workspace(root: pathlib.Path, package_name: str):
    # Basic .gitignore and test config
    files = {
        ".gitignore": ".venv/\n__pycache__/\n.pytest_cache/\n*.pyc\n",
        "pytest.ini": "[pytest]\npythonpath = src\naddopts = -q\n",
    }
    write_files(root, files)
    (root / f"src/{package_name}").mkdir(parents=True, exist_ok=True)
    (root / "tests").mkdir(parents=True, exist_ok=True)

def run_pytest(root: pathlib.Path) -> tuple[int, str]:
    try:
        p = subprocess.run(
            ["pytest"],
            cwd=root,
            text=True,
            capture_output=True,
            timeout=120,
        )
        out = p.stdout + "\n" + p.stderr
        return p.returncode, out
    except subprocess.TimeoutExpired:
        return 99, "Timed out running pytest."
    except Exception as e:
        return 98, f"Error running pytest: {e}"

# ---------------------------
# Orchestration
# ---------------------------
def build_project(user_request: str, outdir: str | None = None, max_iterations: int = 5) -> BuildState:
    workspace = outdir or f"build_{uuid.uuid4().hex[:8]}"
    root = pathlib.Path(workspace).resolve()
    root.mkdir(parents=True, exist_ok=True)

    state = BuildState(user_request=user_request, workspace=str(root), max_iterations=max_iterations)

    # 1) Plan
    state = plan_spec(state)
    init_workspace(root, state.spec.package_name)

    # 2) Generate code & tests
    base_files = generate_code(state)
    write_files(root, base_files)

    test_files = generate_tests(state)
    write_files(root, test_files)

    # 3) Iterative test-fix loop
    for i in range(max_iterations):
        state.iterations = i + 1
        rc, out = run_pytest(root)
        state.last_pytest_output = out

        if rc == 0:
            state.done = True
            break

        fixer_patches = review_and_fix(state)
        if not fixer_patches:
            # fallback: surface pytest output
            break
        write_files(root, fixer_patches)

    return state

# ---------------------------
# CLI
# ---------------------------
app = typer.Typer(help="AutoCoder: NL → modular code + docs + pytest")

@app.command()
def new(request: str, outdir: str = typer.Option(None, help="Output directory name"),
        max_iter: int = typer.Option(5, help="Max fix iterations")):
    """
    Create a new project from a natural-language request.
    """
    state = build_project(request, outdir=outdir, max_iterations=max_iter)
    print(f"\nWorkspace: {state.workspace}")
    if state.spec:
        print(f"Package: {state.spec.package_name}")
        print(f"Modules: {state.spec.modules}")
    if state.done:
        print("\n✅ Tests passed! Project is ready.")
    else:
        print("\n⚠️ Tests not fully passing. Check pytest output below:\n")
        print(state.last_pytest_output)

if __name__ == "__main__":
    app()