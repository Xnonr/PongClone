# Spec Delta

## REMOVED Requirements

### Requirement: CI publish
**Reason**: Travis CI no longer runs for this repo, and GitHub Actions (`.github/workflows/ci.yml`) replaces it. Actions doesn't publish the image.
**Migration**: Build the image by hand with `docker build -t <namespace>/pongclone .` and push it. A future change can add an Actions publish job.
