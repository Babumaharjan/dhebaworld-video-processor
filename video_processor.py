
import argparse
import os
import subprocess
import sys


def process_video(input_video, logo_file, output_video):
    for file_path in (input_video, logo_file):
        if not os.path.isfile(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

    command = [
        "ffmpeg",
        "-y",
        "-i", input_video,
        "-loop", "1",
        "-i", logo_file,
        "-filter_complex",
        (
            "[1:v][0:v]"
            "scale2ref=w='min(240,max(60,main_w*0.08))':h=-1"
            "[logo][base];"
            "[base][logo]"
            "overlay=x=W-w-24:y=24:eof_action=repeat"
            "[out]"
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
