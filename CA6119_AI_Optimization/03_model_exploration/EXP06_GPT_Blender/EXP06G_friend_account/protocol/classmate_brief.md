# EXP06G · Friend-account GPT re-run

Do **not** overwrite EXP06E/F sealed `task.txt`. This folder is the friend-account trial with the shortened prompt.

## What you send her

1. `input/input.png` only (same shared experiment image)
2. Exactly this prompt (also in `task.txt`):

```text
Generate a 3D model from the attached image using Blender Python.
```

## Rules for her session

- Use **her** GPT account, **new empty chat**
- Attach **only** `input.png` + the one-line prompt above
- No project name, dimensions, part list, reports, prior scripts, or screenshots of other models
- No tools / browsing / reading other files if the UI allows disabling them
- Accept the **first** complete Python script; no preview feedback, no “make it better” rounds

## What she must return (minimum for Step 3)

| # | Item | Why |
| --- | --- | --- |
| 1 | Full first-reply Python script (`.py` or pasted text, unmodified) | Authoring artifact |
| 2 | Chat screenshot or export showing: new chat, attached image only, exact prompt, first answer | Protocol evidence |
| 3 | Model / UI label (e.g. GPT-4o / GPT-5 / Codex) and approximate authoring time | Experiment log fields |
| 4 | Confirmation: no other files pasted; no follow-up edits | Fairness note |

## What you still do locally (after receiving the script)

Run her script once in empty Blender 4.5.17, then seal and compare like E/F:

- `raw_export/` · original `.blend` + `.obj` + `.mtl` (before any scale fix)
- Uniform scale to 200 mm height → `comparison/`
- Screenshots: front / oblique / back / right / top / interior / solid / preview
- `notes/`: metrics (bbox, tris), settings, timings, one-line findings
- One row in `03_model_exploration/experiment_log.csv`

If Blender fails on first run, keep the failed script and log the error; only minimal syntax fixes may be disclosed if you choose to repair—do not restyle geometry from feedback.

## Input hash (must match)

`988cb5937a4af1640bb9c0a6a47d272e96b7a8bad624c3a3549a9a5910edd4a0`
