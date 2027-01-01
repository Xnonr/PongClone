# game-setup Specification

## Purpose
Create the game window and collect the match configuration (player count, game mode, AI mode) before play begins.

## Requirements

### Requirement: Game window
The system SHALL open a single turtle window titled "Pong Clone by Maxence Brette", with a black background, sized to fill the screen, with automatic screen redraws turned off so that the main loop controls every frame.

#### Scenario: Launch
- **WHEN** the program starts
- **THEN** a full-screen window with the given title and a black background opens
- **AND** the screen redraws only when the main loop asks it to

### Requirement: Player count selection
The system SHALL ask for the number of human players with a numeric input dialog that accepts 0, 1 or 2 (default 1), while showing the on-screen prompt "How many players? Press: "0", "1" or "2"".

#### Scenario: Single player
- **WHEN** the user enters 1
- **THEN** paddle A (left) is controlled by the human and paddle B (right) by the AI

#### Scenario: Two players
- **WHEN** the user enters 2
- **THEN** both paddles are controlled by humans and no AI runs

#### Scenario: Spectator mode
- **WHEN** the user enters 0
- **THEN** the AI controls both paddles

### Requirement: Game mode selection
The system SHALL ask for the game mode with a numeric input dialog that accepts 0 (Classic) or 1 (Advanced), default 0.

#### Scenario: Classic mode
- **WHEN** the user selects 0
- **THEN** paddles can only move up and down, and swing strength controls are turned off

#### Scenario: Advanced mode
- **WHEN** the user selects 1
- **THEN** paddles can also move left and right within their half of the court, and swing strength controls and indicators are turned on

### Requirement: AI mode selection
The system SHALL ask for the AI mode with a numeric input dialog that accepts 0 (Simple) or 1 (Predictive), default 0. The dialog SHALL appear even when no AI will play.

#### Scenario: AI mode recorded
- **WHEN** the user selects an AI mode
- **THEN** every AI-controlled paddle uses that strategy for the whole match

### Requirement: Prompt cleanup
Each on-screen menu prompt SHALL be removed once its dialog is answered.

#### Scenario: Prompt removed
- **WHEN** a selection dialog closes
- **THEN** its prompt text no longer appears on screen
