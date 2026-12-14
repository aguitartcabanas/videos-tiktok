Mr. Chakra render kit (scripts + Inter Display fonts, OFL). Usage on a Mac:
  cp fonts/*.otf ~/Library/Fonts/
  python3 -m venv ~/chakra-venv && ~/chakra-venv/bin/pip install skia-python numpy scipy imageio-ffmpeg
  mkdir -p ~/chakra-bin && ln -sf "$(~/chakra-venv/bin/python -c 'import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())')" ~/chakra-bin/ffmpeg
  export PATH=~/chakra-bin:$PATH OUTDIR=~/Applications/gta6-voice/chakra-out
  ~/chakra-venv/bin/python src/v1.py ~/Applications/gta6-voice/chakra
