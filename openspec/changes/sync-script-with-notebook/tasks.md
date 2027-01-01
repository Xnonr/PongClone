# Tasks

## 1. Notebook cleanup

- [ ] 1.1 In `src/Pong_Clone.ipynb`, rename the second `paddleAPowerSwingReady = 10` (under "Right Paddle B") to `paddleBPowerSwingReady`. Check that `grep -c "paddleAPowerSwingReady = 10"` counts 1 and `paddleBPowerSwingReady` appears once.

## 2. Regenerate the script

- [ ] 2.1 Install a pinned nbconvert (for example `pip install "nbconvert==7.*"`, and write down the exact version). Run `jupyter nbconvert --to script src/Pong_Clone.ipynb --output-dir src`. Check that the new `src/Pong_Clone.py` contains `court = genObject(0, 'square', 30, 65, 'blue', 0, 0)` and `onkeypress(strongerPaddleBSwing, 'o')`.
- [ ] 2.2 Run `cd src && python3 Pong_Clone.py`. Play a 2-player Advanced match and check that O and L change paddle B's bar. Also build the Docker image, run it with the README command and check the court appears.

## 3. CI drift check

- [ ] 3.1 In `.travis.yml`, add a `sync check` stage before the build stage that installs the pinned nbconvert, exports the notebook to stdout and runs `diff -u` against `src/Pong_Clone.py`. Check it by pushing a branch where only the notebook is edited and watching the stage fail, then re-export and watch it pass.
- [ ] 3.2 Bump `VERSION` in `.travis.yml` from 0.3 to 0.4. Check that both stages use the new tag.

## 4. Documentation

- [ ] 4.1 In `README.md`, say that `Pong_Clone.py` is generated and must not be edited by hand, give the exact regenerate command with the pinned version, and fix `--priveleged` to `--privileged`. Check that the README's Docker command starts the container.

## Workflow follow-up

- Archive with `openspec archive sync-script-with-notebook` after review. This merges the new requirement into `openspec/specs/distribution/spec.md`.
