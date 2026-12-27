import argparse
import os
import subprocess
import sys
from PIL import Image


def trim_logo(logo_file):
    original = Image.open(logo_file).convert("RGBA")
    alpha = original.getchannel("A")
    bounds = alpha.getbbox()

    print("=== LOGO DIAGNOSTICS ===")
    print(f"Original image size: {original.width}x{original.height}")
    print(f"Original image ratio: {original.width / original.height:.4f}")
    print(f"Alpha bounding box: {bounds}")

    if not bounds:
        raise ValueError("Logo has no visible pixels.")

    image = original.crop(bounds)

    print(f"Visible artwork size: {image.width}x{image.height}")
    print(f"Visible artwork ratio: {image.width / image.height:.4f}")
    print(f"Transparent pixels: {sum(1 for a in alpha.getdata() if a == 0)}")
    print("========================")

    trimmed_file = "dhebaworld_logo_trimmed.png"
    image.save(trimmed_file)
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
            "[1:v][0:v]"
            "scale2ref=w='min(240,max(60,main_w*0.08))':h=-1"
            "[logo][base];"
            "[base][logo]"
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
