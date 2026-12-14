#!/usr/bin/env python3
"""Check 16-bit PCM WAVs and Gemini Transcribe 1 word timestamps."""

import argparse
from array import array
from decimal import Decimal, DecimalException, InvalidOperation
import json
import math
from pathlib import Path
import random
import re
import sys
import wave


def decimal_number(value):
    try:
        number = Decimal(value)
    except InvalidOperation as exc:
        raise argparse.ArgumentTypeError("expected a finite number") from exc
    if not number.is_finite():
        raise argparse.ArgumentTypeError("expected a finite number")
    return number


def nonnegative_seconds(value):
    number = decimal_number(value)
    if number < 0:
        raise argparse.ArgumentTypeError("expected a non-negative number of seconds")
    return number


def dbfs_level(value):
    number = decimal_number(value)
    if number > 0:
        raise argparse.ArgumentTypeError("expected a dBFS level at or below 0")
    return float(number)


def check_wav(source):
    if source.getsampwidth() != 2 or source.getnchannels() not in (1, 2):
        raise ValueError("expected a 16-bit PCM WAV with one or two channels")


def zero_runs(data, frame_bytes, minimum_frames):
    minimum_bytes = frame_bytes * minimum_frames
    if minimum_bytes > len(data):
        return
    # Inspect maximal zero-byte runs once. Round both edges inward so that
    # zero bytes from neighboring nonzero samples or frames don't count.
    for match in re.finditer(rb"\x00+", data):
        if match.end() - match.start() >= minimum_bytes:
            start = (match.start() + frame_bytes - 1) // frame_bytes
            end = match.end() // frame_bytes
            if end - start >= minimum_frames:
                yield start, end


def write_noise(output, count, rms, generator):
    while count:
        size = min(count, 65536)
        samples = array("h", (
            max(-32768, min(32767, round(generator.gauss(0, rms))))
            for _ in range(size)
        ))
        output.writeframesraw(samples.tobytes())
        count -= size


def edit_wav(args, params, data, runs):
    rate = params.framerate
    frame_bytes = params.nchannels * params.sampwidth
    if args.command == "fill":
        rms = 32768 * 10 ** (args.dbfs / 20)
        generator = random.Random(args.seed)
    else:
        keep = round(min(args.keep * rate, params.nframes))
        removed = 0
        mappings = []

    # Exclusive creation protects existing files, including the input WAV.
    path = Path(args.out)
    with path.open("xb") as stream:
        try:
            with wave.open(stream, "wb") as output:
                output.setnchannels(params.nchannels)
                output.setsampwidth(params.sampwidth)
                output.setframerate(rate)
                cursor = 0
                for start, end in runs:
                    start_byte = start * frame_bytes
                    end_byte = end * frame_bytes
                    if args.command == "shorten" and end - start <= keep:
                        continue
                    output.writeframesraw(data[cursor:start_byte])
                    if args.command == "fill":
                        write_noise(output, (end - start) * params.nchannels, rms, generator)
                    else:
                        output.writeframesraw(data[start_byte:start_byte + keep * frame_bytes])
                        edited_start = start - removed
                        mappings.append((start, end, edited_start, edited_start + keep))
                        removed += end - start - keep
                    cursor = end_byte
                output.writeframesraw(data[cursor:])
        except BaseException:
            stream.close()
            path.unlink()
            raise

    if args.command == "shorten":
        print("original_start_s original_end_s edited_start_s edited_end_s "
              "original_start_frame original_end_frame edited_start_frame edited_end_frame")
        for frames in mappings:
            print(*(f"{frame / rate:.2f}" for frame in frames), *frames)
        print(f"sample_rate_hz {rate}")
        print(f"shortened_regions {len(mappings)}")
        print(f"duration_s {(params.nframes - removed) / rate:.2f}")


def last_word_end(path):
    with open(path, encoding="utf-8-sig") as file:
        answer = json.load(file)

    ends = []
    try:
        parts = answer["candidates"][0]["content"]["parts"]
        for part in parts:
            if "audioTranscription" not in part:
                continue
            for word in part["audioTranscription"]["words"]:
                offset = word["endOffset"]
                if not isinstance(offset, str) or not offset.endswith("s"):
                    raise ValueError("expected word endOffset in seconds, e.g. '18.280s'")
                end = Decimal(offset[:-1])
                if not end.is_finite() or end < 0:
                    raise ValueError("word endOffset must be finite and non-negative")
                ends.append(end)
    except (KeyError, IndexError, TypeError, InvalidOperation) as exc:
        raise ValueError("unexpected generateContent JSON structure or word endOffset") from exc
    if not ends:
        raise ValueError("no word timestamps found in candidates[0]")
    return max(ends)


def make_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, help_text in (
        ("scan", "list exact digital silence regions"),
        ("fill", "replace digital silence with Gaussian white noise"),
        ("shorten", "shorten digital silence and print a time mapping"),
    ):
        command = commands.add_parser(name, help=help_text)
        command.add_argument("wav", help="input 16-bit PCM WAV")
        if name != "scan":
            command.add_argument("out", metavar="out.wav", help="new output WAV")
        command.add_argument("--min", type=nonnegative_seconds, default="1.0",
                             help="minimum silence duration in seconds (default: 1.0)")
        if name == "fill":
            command.add_argument("--dbfs", type=dbfs_level, default="-50",
                                 help="target noise RMS in dBFS (default: -50)")
            command.add_argument("--seed", type=int, default=1213,
                                 help="random seed (default: 1213)")
        if name == "shorten":
            command.add_argument("--keep", type=nonnegative_seconds, default="0.5",
                                 help="seconds to keep per region (default: 0.5)")
    lastword = commands.add_parser("lastword", help="check the gap after the final word")
    lastword.add_argument("answer", metavar="answer.json", help="generateContent response JSON")
    lastword.add_argument("wav", help="the PCM WAV used for transcription")
    lastword.add_argument("--gap", type=nonnegative_seconds, default="10",
                          help="warn above this gap in seconds (default: 10)")
    return parser


def main():
    parser = make_parser()
    args = parser.parse_args()
    try:
        with wave.open(args.wav, "rb") as source:
            params = source.getparams()
            if args.command != "lastword":
                check_wav(source)
                data = source.readframes(params.nframes)

        rate = params.framerate
        if rate <= 0:
            raise ValueError("WAV sample rate must be positive")
        if args.command == "lastword":
            end = last_word_end(args.answer)
            duration = Decimal(params.nframes) / rate
            print(f"last_word_end_s {end:.2f}")
            print(f"duration_s {duration:.2f}")
            print(f"gap_s {duration - end:.2f}")
            if Decimal(params.nframes) > (end + args.gap) * rate:
                print("警告: 録音の終わりまで文字起こしされていないかもしれません。")
            return

        frame_bytes = params.nchannels * params.sampwidth
        if len(data) != params.nframes * frame_bytes:
            raise ValueError("WAV audio data is shorter than declared")
        minimum_frames = max(1, math.ceil(min(args.min * rate, params.nframes + 1)))
        runs = zero_runs(data, frame_bytes, minimum_frames)
        if args.command == "scan":
            print("start_s end_s duration_s")
            count = 0
            for count, (start, end) in enumerate(runs, 1):
                print(f"{start / rate:.2f} {end / rate:.2f} {(end - start) / rate:.2f}")
            print(f"regions {count}")
        else:
            edit_wav(args, params, memoryview(data), runs)
    except (OSError, EOFError, ValueError, wave.Error, DecimalException) as exc:
        parser.exit(1, f"error: {exc or 'incomplete WAV header'}\n")


if __name__ == "__main__":
    main()
