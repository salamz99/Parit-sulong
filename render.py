import os, subprocess, textwrap, time, urllib.request
from gtts import gTTS
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
CLIPS = [
 "https://videos.pexels.com/video-files/9908019/9908019-uhd_1440_2560_30fps.mp4",
 "https://videos.pexels.com/video-files/10395606/10395606-hd_1080_1920_24fps.mp4",
 "https://videos.pexels.com/video-files/12476172/12476172-hd_1080_1920_24fps.mp4",
 "https://videos.pexels.com/video-files/20302274/20302274-hd_1080_1920_30fps.mp4",
]

def font(size):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    return ImageFont.truetype(p, size) if os.path.exists(p) else ImageFont.load_default()

os.makedirs("out", exist_ok=True)
for i, url in enumerate(CLIPS):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    open(f"out/clip{i}.mp4", "wb").write(urllib.request.urlopen(req).read())

lines = [l.strip() for l in open("script.txt", encoding="utf-8") if l.strip()]
parts = []
for i, line in enumerate(lines):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 110))
    d = ImageDraw.Draw(img)
    wrapped = "\n".join(textwrap.wrap(line, 22))
    d.multiline_text((W//2, H//2), wrapped, font=font(64), fill="white",
                     anchor="mm", align="center", spacing=18,
                     stroke_width=3, stroke_fill="black")
    d.text((W//2, 140), "PARIT SULONG", font=font(44), fill=(255, 200, 80),
           anchor="mm", stroke_width=2, stroke_fill="black")
    img.save(f"out/{i}.png")
    gTTS(line, lang="ms").save(f"out/{i}.mp3")
    time.sleep(1)
    clip = f"out/clip{i % len(CLIPS)}.mp4"
    vf = (f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,"
          f"crop={W}:{H},fps=30[bg];[bg][1:v]overlay=0:0[v]")
    subprocess.run(["ffmpeg","-y","-stream_loop","-1","-i",clip,
                    "-loop","1","-i",f"out/{i}.png","-i",f"out/{i}.mp3",
                    "-filter_complex",vf,"-map","[v]","-map","2:a",
                    "-c:v","libx264","-preset","veryfast","-c:a","aac",
                    "-b:a","192k","-pix_fmt","yuv420p","-shortest",
                    f"out/{i}.mp4"], check=True)
    parts.append(f"file '{i}.mp4'")

open("out/list.txt","w").write("\n".join(parts))
subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i","out/list.txt",
                "-c","copy","video.mp4"], check=True)
print("Siap: video.mp4")
