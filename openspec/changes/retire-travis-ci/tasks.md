# Tasks

## 1. Retire Travis

- [x] 1.1 Delete `.travis.yml`, and check that `git ls-files .travis.yml` prints nothing.
- [x] 1.2 Trim `ci.yml` to PongClone's stacks (detect, lint, type-check, test, secret-scan), and check that the file parses as YAML.
- [ ] 1.3 Push the branch and check that the Actions `CI` workflow runs on the PR.
