"""Fail the run unless the MP4 is really playable and matches the spec."""
import json, subprocess, sys
path, dur = sys.argv[1], float(sys.argv[2])
info = json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",path]))
v = next(s for s in info["streams"] if s["codec_type"]=="video"); a = next(s for s in info["streams"] if s["codec_type"]=="audio")
assert v["codec_name"]=="h264" and (v["width"],v["height"])==(1080,1920), v
assert a["codec_name"]=="aac"
assert abs(float(info["format"]["duration"])-dur) < 0.5, info["format"]["duration"]
subprocess.run(["ffmpeg","-v","error","-xerror","-i",path,"-f","null","-"], check=True)
print("OK", path, info["format"]["duration"], "s")
