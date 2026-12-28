
import argparse
import os
import subprocess
import sys
from PIL import Image


def trim_logo(logo_file):
    original = Image.open(logo_file).convert("RGBA")
    bounds = original.getchannel("A").getbbox()

    if not bounds:
        raise ValueError("Logo has no visible artwork.")

    logo = original.crop(bounds)
    print(f"Visible logo size: {logo.width}x{logo.height}")
    print(f"Logo ratio: {logo.width / logo.height:.4f}")

    trimmed_file = "dhebaworld_logo_trimmed.png"
    logo.save(trimmed_file)
    return trimmed_file


def process_video(input_video, logo_file, output_video):
    for path in (input_video, logo_file):
        if not os.path.isfile(path):
            raise FileNotFoundError(path)

    trimmed_logo = trim_logo(logo_file)

    command = [
        "ffmpeg", "-y",
        "-i", input_video,
        "-loop", "1",
        "-i", trimmed_logo,
        "-filter_complex",
        (
            "[1:v]setsar=1[logo_input];"
            "[logo_input][0:v]"
            "scale2ref=w='min(240,max(60,min(main_w,main_h)*0.08))':h='ow*536/640'"
            "[logo][base];"
            "[logo]setsar=1[logo_fixed];"
            "[base][logo_fixed]"
            "overlay=x=W-w-24:y=24:eof_action=repeat[out]"
        ),
        "-map", "[out]",
        "-map", "0:a?",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "20",
        "-c:a", "copy",
        "-shortest",
        "-movflags", "+faststart",
        output_video
    ]

    subprocess.run(command, check=True)
    print(f"SUCCESS: {output_video}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--logo", required=True)
    parser.add_argument("--output", required=True)

    args = parser.parse_args()

    try:
        process_video(args.input, args.logo, args.output)
    except Exception as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)
