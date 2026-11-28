# Local setup on Windows (VS Code + Claude Code + build123d-mcp)

Goal: the agent can build geometry, **see** it (renders), measure it and export it on your machine,
and you can rotate the model in VS Code. Nothing here needs CAD knowledge. Steps marked (once) are
done one time per machine.

> Not verified on a Windows machine by the author of this file. If a step fails, paste the error
> to the agent; the project rules tell it to fix the environment rather than work around it.

## 1. Tools (once)
1. **Git for Windows** — https://git-scm.com (also provides Git Bash, which the Spec Kit scripts use).
2. **VS Code** — https://code.visualstudio.com
3. **uv** (Python manager) — in PowerShell:
   `winget install astral-sh.uv`  (or see https://docs.astral.sh/uv/ for the installer command)
4. **Claude Code** — install per the official instructions at https://docs.claude.com (CLI and the
   "Claude Code" VS Code extension). Sign in.
5. VS Code extensions: **Claude Code**, **Python**, **OCP CAD Viewer** (3D viewer for build123d).

## 2. Project (once)
In PowerShell:
```powershell
git clone https://github.com/sukinull/trv_scan
cd trv_scan
git checkout 002-rig-v2-metrology-frame
uv venv --python 3.12
.venv\Scripts\activate
uv pip install -r requirements.txt -r requirements-design.txt
python tools/run.py test
```
Expected: the tests pass (feature-001 validator and the engineering estimates).

## 3. Connect the CAD tool server
The repository already contains `.mcp.json`, which tells Claude Code to start `build123d-mcp`
through uv. Open the folder in VS Code, open Claude Code, and approve the `build123d-mcp` server
when asked. Check with:
```
/mcp
```
It should list `build123d-mcp` as connected.

## 4. Smoke test (paste into Claude Code)
```
Use the build123d-mcp tools. Make a 40 x 20 x 5 mm plate with two 5 mm through holes 30 mm apart,
render it, measure it, run validate, and export STEP to hardware/out_v2/smoke/. Show me the render
and tell me the measured bounding box.
```
You should get a picture and the numbers 40 x 20 x 5. If you do, the loop works.

## 5. Optional: install the server's modelling guidance for agents
```
Call install_skill(target="agents-md", skill="modeling") from build123d-mcp, show me the diff it
proposes for AGENTS.md, and wait for my OK before writing.
```

## 6. Start the real work
Follow `docs/prompts/stage_prompts.md`, beginning with S1–S2. The agent stops at each ★ and shows
you pictures to choose from.

## Alternative: WSL (Ubuntu)
If you prefer Linux tooling (needed later for ROS 2): install WSL + Ubuntu 24.04, open the folder
with VS Code's WSL extension, then `make setup && make test` and the same steps 3–6.
