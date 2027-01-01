# Design

## Context

The `.py` already has nbconvert's `# In[n]:` cell markers, so it was made with `jupyter nbconvert --to script` at some point and then left behind. Recent commits ("Add constants…", "blue court trouble") only touched the notebook. jupyter isn't installed on the current dev machine.

## Goals / Non-Goals

**Goals:**
- One source of truth, and a generated, committed script that the Dockerfile can keep running unchanged.
- Drift caught automatically in CI.

**Non-Goals:**
- Restructuring the game into modules or classes.
- Changing the Dockerfile's base image or Python version.
- Publishing the Docker image from CI. Travis was retired in `retire-travis-ci`; a publish job is a separate change.

## Decisions

### Notebook is the source, `.py` is generated
All recent work is in the notebook, so it should be the source.
*Alternative:* make the `.py` the source and delete the notebook. That gives cleaner diffs and no jupyter dependency, but it would lose the author's cell-based workflow. It's worth revisiting if the notebook stops being used.

### Commit the generated file instead of generating it during the Docker build
Keeping `Pong_Clone.py` committed means the image build and `python3 src/Pong_Clone.py` work without jupyter.
*Alternative:* run nbconvert in the Dockerfile. Rejected: it adds jupyter to a runtime image that only needs Tk.

### CI check by regenerating and comparing
A `notebook-sync` job in `.github/workflows/ci.yml` runs `pip install nbconvert`, then `jupyter nbconvert --to script src/Pong_Clone.ipynb --stdout > /tmp/Pong_Clone.py`, then `diff -u src/Pong_Clone.py /tmp/Pong_Clone.py`. Pin the nbconvert version so the output stays byte-stable.

## Risks / Trade-offs

- [Different nbconvert versions produce slightly different headers] → Pin the version in CI and in the README command.
- [Anyone building the image by hand gets the new layout] → Mention the change in the README; there's no automated publish to version.
- [The full-screen window (`setup(1.0, 1.0)`) may be too big when run through Docker and X11] → Check this manually in task 2.2. If it's a problem, raise it as a separate change.
