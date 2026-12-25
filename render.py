import asyncio, os, subprocess, textwrap
import edge_tts
from PIL import Image, ImageDraw, ImageFont

VOICE = "ms-MY-YasminNeural"
W, H = 1080, 1920

def font(size):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

async def tts(text, out):
    await edge_tts.Communicate(text, VOICE).save(out)

lines = [l.strip() for l in open("script.txt", encoding="utf-8") if l.strip()]
os.makedirs("out", exist_ok=True)
parts = []

for i, line in enumerate(lines):
    img = Image.new("RGB", (W, H), (18, 24, 38))
    d = ImageDraw.Draw(img)
    wrapped = "\n".join(textwrap.wrap(line, 22))
    d.multiline_text((W//2, H//2), wrapped, font=font(64),
                     fill="white", anchor="mm", align="center", spacing=18)
    d.text((W//2, 140), "PARIT SULONG", font=font(44),
           fill=(255, 200, 80), anchor="mm")
    img.save(f"out/{i}.png")
    asyncio.run(tts(line, f"out/{i}.mp3"))
    subprocess.run(["ffmpeg","-y","-loop","1","-i",f"out/{i}.png",
                    "-i",f"out/{i}.mp3","-c:v","libx264","-tune","stillimage",
                    "-c:a","aac","-b:a","192k","-pix_fmt","yuv420p",
                    "-shortest",f"out/{i}.mp4"], check=True)
    parts.append(f"file '{i}.mp4'")

open("out/list.txt","w").write("\n".join(parts))
subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i","out/list.txt",
                "-c","copy","video.mp4"], check=True)
print("Siap: video.mp4")
