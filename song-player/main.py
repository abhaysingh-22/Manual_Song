"""Simple terminal karaoke player with an optional lyric-syncing helper.

VS Code quick start:
1. Open the terminal in the project root (one level above `song-player`).
2. (Optional) Create/activate a virtual env: `python3 -m venv .venv && source .venv/bin/activate`.
3. Install deps: `pip install -r song-player/requirements.txt` (ships `pygame-ce`).
4. `cd song-player` and:
    - Run `python main.py sync` once to tap timestamps for `lyrics.txt` while audio plays.
    - Then run `python main.py play` (or just `python main.py`) for perfectly synced playback.
"""

import argparse
import os
import sys
import time
from typing import List, Sequence, Tuple

import pygame  # provided by pygame-ce for reliable mixer support


AUDIO_FILE = "audio.mp3"
RAW_LYRICS_FILE = "lyrics.txt"
SYNCED_LYRICS_FILE = "lyrics_synced.txt"


def parse_timestamp(ts: str) -> float:
    """Convert "MM:SS" or "MM:SS.mmm" into seconds as a float."""
    ts = ts.strip()
    if not ts:
        raise ValueError("Empty timestamp")

    parts = ts.split(":", 1)
    if len(parts) != 2:
        raise ValueError(f"Invalid timestamp format: {ts}")

    minutes_str, seconds_str = parts
    try:
        minutes = int(minutes_str)
    except ValueError as exc:
        raise ValueError(f"Invalid minutes value in timestamp: {ts}") from exc

    try:
        seconds = float(seconds_str)
    except ValueError as exc:
        raise ValueError(f"Invalid seconds value in timestamp: {ts}") from exc

    if minutes < 0 or seconds < 0:
        raise ValueError(f"Negative timestamp not allowed: {ts}")

    return minutes * 60 + seconds


def format_timestamp(total_seconds: float) -> str:
    """Format a float to MM:SS.mmm (millisecond precision)."""
    total_seconds = max(total_seconds, 0.0)
    minutes = int(total_seconds // 60)
    seconds = total_seconds - minutes * 60
    return f"{minutes:02d}:{seconds:06.3f}"


def extract_lyric_lines(path: str) -> List[str]:
    """Return non-empty lyric lines from a raw text file."""
    if not os.path.exists(path):
        print(f"Error: lyrics file '{path}' not found.")
        sys.exit(1)

    lines: List[str] = []
    with open(path, "r", encoding="utf-8") as handle:
        for raw in handle:
            stripped = raw.strip()
            if not stripped:
                continue
            lines.append(stripped)
    return lines


def load_synced_lyrics(path: str) -> List[Tuple[float, str]]:
    """Read a synced lyric file (MM:SS text) and return sorted entries."""
    if not os.path.exists(path):
        print(
            f"Error: synced lyrics file '{path}' not found.\n"
            "Run 'python main.py sync' first to create it."
        )
        sys.exit(1)

    entries: List[Tuple[float, str]] = []
    with open(path, "r", encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, start=1):
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            parts = stripped.split(" ", 1)
            if len(parts) < 2:
                print(f"Warning: invalid line {line_no} in {path}: {line!r}")
                continue
            ts_str, text = parts
            try:
                ts_seconds = parse_timestamp(ts_str)
            except ValueError as exc:
                print(f"Warning: {exc} (line {line_no}: {line!r})")
                continue
            entries.append((ts_seconds, text))

    entries.sort(key=lambda item: item[0])
    return entries


def play_audio(path: str) -> float:
    """Initialize pygame, start playback, and return the start timestamp."""
    if not os.path.exists(path):
        print(f"Error: audio file '{path}' not found.")
        sys.exit(1)

    pygame.mixer.init()
    try:
        pygame.mixer.music.load(path)
    except pygame.error as e:
        print(f"Error loading audio file: {e}")
        sys.exit(1)

    pygame.mixer.music.play()
    start_time = time.monotonic()

    # Tiny sleep helps ensure audio hardware kicks in before we schedule lyrics.
    time.sleep(0.02)
    return start_time


def run_karaoke(audio_path: str, synced_lyrics_path: str, *, offset: float = 0.0):
    lyrics = load_synced_lyrics(synced_lyrics_path)
    if not lyrics:
        print("No valid lyrics entries found. Exiting.")
        return

    print(f"Loaded {len(lyrics)} lyric entries.")
    print("Starting playback...\n")

    start_time = play_audio(audio_path)

    # Main loop: for each lyric entry, wait until it's time and then print
    for ts, text in lyrics:
        ts += offset
        while True:
            elapsed = time.monotonic() - start_time
            remaining = ts - elapsed

            if remaining <= 0:
                # Time to print this lyric/word
                print(text)
                sys.stdout.flush()
                break

            # Sleep in small chunks to avoid busy-waiting
            # Larger than ~0.01 can be enough; adjust if needed
            sleep_time = min(0.02, remaining)
            time.sleep(max(0, sleep_time))

    # Wait until the music finishes (optional)
    while pygame.mixer.music.get_busy():
        time.sleep(0.1)

    print("\nPlayback finished.")
    pygame.mixer.music.stop()
    pygame.mixer.quit()


def capture_sync_session(
    audio_path: str,
    raw_lyrics_path: str,
    output_path: str,
):
    """Interactively capture timestamps by tapping Enter for each lyric line."""
    lines = extract_lyric_lines(raw_lyrics_path)
    if not lines:
        print("No lyric lines found to sync. Edit the lyrics file and try again.")
        return

    print(
        "Sync mode instructions:\n"
        "- Playback will start immediately.\n"
        "- Press Enter *exactly when* you want the displayed line to appear.\n"
        "- Type 'undo' + Enter to redo the previous line, or 'quit' to abort.\n"
    )

    timed_entries: List[Tuple[float, str]] = []
    start_time = play_audio(audio_path)

    try:
        idx = 0
        while idx < len(lines):
            line = lines[idx]
            prompt = f"[{idx + 1}/{len(lines)}] {line}\nPress Enter on cue (or type command): "
            user_input = input(prompt)
            timestamp = time.monotonic() - start_time
            command = user_input.strip().lower()

            if command == "undo":
                if timed_entries:
                    removed_line = timed_entries.pop()
                    idx = max(idx - 1, 0)
                    print(
                        f"Undo: removed timestamp {format_timestamp(removed_line[0])}"
                    )
                else:
                    print("Nothing to undo yet.")
                continue

            if command == "quit":
                print("Sync cancelled. No file written.")
                return

            timed_entries.append((timestamp, line))
            idx += 1
    finally:
        pygame.mixer.music.stop()
        pygame.mixer.quit()

    timed_entries.sort(key=lambda item: item[0])
    with open(output_path, "w", encoding="utf-8") as handle:
        for ts, line in timed_entries:
            handle.write(f"{format_timestamp(ts)} {line}\n")

    print(
        f"Saved {len(timed_entries)} timestamps to '{output_path}'.\n"
        "Run 'python main.py play' to test the sync."
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Local karaoke helper")
    parser.add_argument(
        "command",
        choices=("play", "sync"),
        nargs="?",
        default="play",
        help="play synced lyrics (default) or record new timestamps",
    )
    parser.add_argument(
        "--audio",
        default=AUDIO_FILE,
        help="Path to the audio file to play",
    )
    parser.add_argument(
        "--lyrics",
        default=RAW_LYRICS_FILE,
        help="Raw lyrics file used when running in sync mode",
    )
    parser.add_argument(
        "--synced",
        default=SYNCED_LYRICS_FILE,
        help="Timestamped lyrics file used for playback",
    )
    parser.add_argument(
        "--offset",
        type=float,
        default=0.0,
        help="Shift every lyric by N seconds during playback (fine-tuning)",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "sync":
            capture_sync_session(args.audio, args.lyrics, args.synced)
        else:
            run_karaoke(args.audio, args.synced, offset=args.offset)
    except KeyboardInterrupt:
        print("\nInterrupted by user.")
        pygame.mixer.music.stop()
        pygame.mixer.quit()


if __name__ == "__main__":  # pragma: no cover
    main()
