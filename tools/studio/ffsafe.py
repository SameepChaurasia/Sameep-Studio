"""ffmpeg with the GPU path first and a safe retry: an encoder/decoder error ("Function not implemented",
"Could not open encoder") is retried once without -hwaccel cuda, and if h264_nvenc still fails, with libx264 -preset
medium -crf 19. Raises CalledProcessError when every path fails, like subprocess.run(check=True)."""
import subprocess
import sys


def without_hwaccel(cmd):
    out, skip = [], False
    for i, x in enumerate(cmd):
        if skip:
            skip = False
        elif x == '-hwaccel' and i + 1 < len(cmd):
            skip = True
        else:
            out.append(x)
    return out


def with_x264(cmd):
    out, i = [], 0
    while i < len(cmd):
        x = cmd[i]
        if x == 'h264_nvenc':
            out.append('libx264')
        elif x == '-preset' and i + 1 < len(cmd) and cmd[i + 1].startswith('p'):
            out += ['-preset', 'medium']
            i += 1
        elif x == '-cq' and i + 1 < len(cmd):
            out += ['-crf', '19']
            i += 1
        else:
            out.append(x)
        i += 1
    return out


def run(cmd):
    tries = [cmd]
    for nxt in (without_hwaccel(tries[-1]), with_x264(without_hwaccel(cmd))):
        if nxt != tries[-1]:
            tries.append(nxt)
    for k, c in enumerate(tries):
        r = subprocess.run(c, capture_output=True, text=True, errors='replace')
        if r.returncode == 0:
            if k:
                print(f'  ffsafe: succeeded on retry {k} ({"libx264" if "libx264" in c else "no -hwaccel"})', flush=True)
            return r
        print(f'  ffsafe: try {k + 1}/{len(tries)} failed: {r.stderr.strip()[-300:]}', file=sys.stderr, flush=True)
    raise subprocess.CalledProcessError(r.returncode, tries[-1], r.stdout, r.stderr)


if __name__ == '__main__':   # self-check of the argument rewrites
    c = ['ffmpeg', '-y', '-hwaccel', 'cuda', '-i', 'a.mp4', '-c:v', 'h264_nvenc', '-preset', 'p5', '-cq', '20', 'b.mp4']
    assert without_hwaccel(c) == ['ffmpeg', '-y', '-i', 'a.mp4', '-c:v', 'h264_nvenc', '-preset', 'p5', '-cq', '20', 'b.mp4']
    assert with_x264(without_hwaccel(c)) == ['ffmpeg', '-y', '-i', 'a.mp4', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', 'b.mp4']
    print('ffsafe ok')
