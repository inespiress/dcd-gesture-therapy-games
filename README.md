# Gesture-recognition therapy games for Developmental Coordination Disorder

A set of webcam games that use real-time hand tracking to support motor therapy for children with Developmental Coordination Disorder (DCD). Course project (Human-Machine Interaction) for the MSc in Biomedical Engineering at ISEP (2024/25).

## What it does

- **Three games, two levels each**, controlled only with the hands in front of a webcam:
  - *Catch the ball*: move your hand to a target that keeps changing position (eye-hand coordination and reaction time).
  - *Alternate arms*: the screen is split in two and the target switches sides, so the player has to alternate arms; in level 2 the target changes size (coordination between both arms).
  - *Colours game*: drag a white ball from the bottom of the screen to the colour shown (controlled movement combined with attention).
- **User accounts**, so each player's sessions are kept separately.
- **Progress tracking**: scores and the path travelled by the hand are saved for every session, with history and statistics charts that show how the player improves over time.

## How it works

Each webcam frame is captured with OpenCV and passed to MediaPipe Hands, which returns 21 landmarks per hand in real time. The game logic uses those landmarks to check hits, the interface is built with Tkinter and Pygame, and the statistics are plotted with Matplotlib.

## Running it

1. `pip install -r requirements.txt`
2. Add two short sound files, `blimp.wav` (hit) and `error.wav` (miss), to the project folder.
3. Run `python menu_principal.py`, create a user and choose a game.

## Tech

Python · MediaPipe Hands · OpenCV · Pygame · Tkinter · Matplotlib

## Authors

Inês Pires, José Sousa and Pedro Duarte
