# Proposal

## Why

Development happens in `src/Pong_Clone.ipynb`, but the Docker image runs `src/Pong_Clone.py`. That file is an older export: 800×600 white-on-black field, no strength bars, no border constants. So everyone who runs the published image gets a different game from the one in the specs. That older game also has a real bug: player 2's O and L keys change **paddle A's** swing strength. Nothing currently notices when the two files drift apart.

## What Changes

- Regenerate `src/Pong_Clone.py` from the notebook, so the shipped game matches `openspec/specs/`. As a result, the Docker image gets the tennis-court layout, and O and L control paddle B.
- Treat the notebook as the single source. The `.py` is a generated file and must not be edited by hand.
- Add a CI check that fails when the committed `.py` doesn't match a fresh export of the notebook.
- Clean up the notebook: the second `paddleAPowerSwingReady = 10` is meant for paddle B and should be renamed `paddleBPowerSwingReady`. It isn't used yet, so gameplay doesn't change.

## Capabilities

### New Capabilities

_None._

### Modified Capabilities

- `distribution`: adds a requirement that the shipped script is generated from the notebook and checked in CI.

## Impact

- `src/Pong_Clone.py`: fully regenerated. **BREAKING** for anyone relying on the old 800×600 layout in the image.
- `src/Pong_Clone.ipynb`: one variable renamed.
- `.github/workflows/ci.yml`: a new `notebook-sync` job that installs `nbconvert`.
- `README.md`: says the `.py` is generated and how to regenerate it. Also fixes the `--priveleged` typo in the Docker command.
