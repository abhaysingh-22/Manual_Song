# Local Karaoke Player

A minimal Python karaoke helper that plays a local `audio.mp3` file while printing timestamped lyrics from `lyrics.txt` in sync.

## Setup

```bash
cd /Users/abhaysingh22_/Developer/Manual_Song
python3 -m venv .venv          # create venv outside song-player
source .venv/bin/activate
pip install -r song-player/requirements.txt
```

## Usage

1. **Create timestamps once (tap along with the song):**

	```bash
	cd song-player
	python main.py sync
	```

	Watch the console; when the audio starts, press `Enter` exactly when each displayed line should appear. Type `undo` + Enter to redo the prior line or `quit` to abort. The session will produce `lyrics_synced.txt`.

2. **Play back with perfect sync:**

	```bash
	python main.py play
	# tweak files or apply a global offset if needed
	python main.py play --audio my.mp3 --synced custom_synced.txt --offset 0.15
	```

If you are running headless (no audio hardware), set `SDL_AUDIODRIVER=dummy` before launching to suppress audio-driver errors.

> Note: Python 3.14’s default `pygame` wheels currently omit the mixer module. The included `pygame-ce` dependency exposes the same `import pygame` API but packages a working mixer so playback succeeds without a manual SDL build.
