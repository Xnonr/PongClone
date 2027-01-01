# Spec Delta

## ADDED Requirements

### Requirement: Shipped script generated from notebook
`src/Pong_Clone.py` SHALL be the unedited script export of `src/Pong_Clone.ipynb`, made with a pinned nbconvert version. CI SHALL fail when the committed script differs from a fresh export.

#### Scenario: Notebook edited without re-export
- **WHEN** a commit changes `src/Pong_Clone.ipynb` but not `src/Pong_Clone.py`
- **THEN** the CI sync check fails and shows the diff

#### Scenario: Script in sync
- **WHEN** the committed script matches a fresh export of the notebook
- **THEN** the CI sync check passes

#### Scenario: Image runs current game
- **WHEN** the Docker image built from a commit that passes the sync check is started
- **THEN** the game shows the blue tennis court with borders at ±650 × ±300, and pressing O or L changes paddle B's swing strength
