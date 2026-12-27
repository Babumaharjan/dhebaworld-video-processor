
name: DhebaWorld Video Processor

on:
  workflow_dispatch:

permissions:
  contents: read

jobs:
  process-video:
    runs-on: ubuntu-latest
    timeout-minutes: 30

    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Install FFmpeg
        run: |
          sudo apt-get update
          sudo apt-get install -y ffmpeg

      - name: Check Python
        run: python3 --version

      - name: Check FFmpeg
        run: ffmpeg -version

      - name: Check video processor
        run: python3 video_processor.py --help
