# LIST의 "사용 구간"만 유튜브에서 받아 clips/<클래스>/ 에 저장한다.
# 사용법: python cut_sheet_clips.py   (이미 받은 클립은 건너뜀)
import os
import subprocess
import sys

import cv2
import imageio_ffmpeg

from cut_clip import cut, to_sec

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "clips")
YTDLP = os.path.join(os.path.dirname(sys.executable), "yt-dlp.exe")

# 클래스 | 짧은 이름 | 사용 구간 | 영상 id
# 기준(2026-12-16): 한 사람만, 전신이 보이고, 5초 안에 차는 동작이 딱 한 번
LIST = """
shoot|faletto|3:05.0~3:09.5|DOsbXTR-XBE
shoot|mattbrooks|0:00.6~0:04.3|0utAEpjrryA
longkick|rcperformance|2:47.0~2:51.5|09T73oLUsQk
shoot|ayso|0:07.0~0:11.7|GpnG4LgY7FQ
shoot|progressive|5:47.0~5:50.5|TYiv1DQ4zKM
shoot|forumsport|1:52.6~1:57.0|1IlKK8UKmhQ
shoot|goale|2:17.6~2:22.6|cRM7MVt6GS8
shoot|soccerfactorytv|1:16.0~1:20.5, 2:09.6~2:14.6|YJ3CAA8HRB4
shoot|9kang|3:14.0~3:18.4|M85pCq-Dqfg
shoot|nextmotivation|6:09.5~6:14.3|3P8ZMIPl_Pc
shoot|marinos|1:45.9~1:50.9|1bpjWSZjgoE
shoot|7mlc|0:56.4~1:00.6, 3:37.7~3:41.7, 4:11.4~4:15.8|KMr2jpxmH2s
pass|primecoaching|0:34~0:39, 0:42~0:47|yk5Gku_Ojas
longkick|passguide|6:20.6~6:23.3|PLG7nG1EWZM
pass|pespecialist|1:56.4~1:58.0|W1I0iPicJKM
pass|noemie|0:13.0~0:17.4|PhqqxoGMXEU
pass|yeongin|1:28.9~1:30.5|3Pi7y7jzTy4
pass|soccertutorial|0:24.0~0:28.5|rEMiTOahAZ4
pass|chukjeongwon|4:36.5~4:41.5|f7dS32p2pWQ
pass|jerseymikes|0:56.2~1:01.3|XIWAudNVooI
pass|glosemeyer85|0:12.5~0:18.0|DIA-TUeV09E
pass|lmfussball|0:05.0~0:06.6, 0:09.9~0:11.5, 0:32.4~0:33.9|UM1FUuiXkp0
pass|saitv|3:22.3~3:23.9, 3:57.4~3:58.8|afikX87fiKY
longkick|becomeelite|3:12~3:17, 4:01~4:06|E3sjcv0m1z4
longkick|cooket5|0:37.9~0:42.95|5G3hZCT2q54
longkick|op1gk|1:22.85~1:26.2|bm1JiUfCuaw
longkick|acceleratefootball|2:42.5~2:46.8, 2:52.0~2:57.0|BZYfEinNYcc
longkick|lvgk|3:24.5~3:29.1|zUoc2kgKxuo
longkick|alexramos|0:54.5~0:59.8, 1:31.0~1:36.5|Sq4AoX9SRqg
longkick|conorokeefe|2:40.5~2:46.0, 5:01.3~5:06.8|-ZhP77I3ftk
longkick|hlumelogk|1:56.9~2:01.0|vCTZhnhZ97k
longkick|kitlab|0:05.0~0:10.0|AnzvxJWy2FA
longkick|unisport|0:51.0~0:56.0|avnktTwvp3g
longkick|vinnythegk|2:07.0~2:12.3|p65SNA07tZI
"""


def clips():
    for line in LIST.strip().splitlines():
        cls, name, spans, vid = line.split("|")
        for span in spans.split(", "):
            s, e = span.split("~")
            tag = f"{s.replace(':', ''):0>4}_{e.replace(':', ''):0>4}"  # 2:08~2:26 → 0208_0226
            yield cls, name, s, e, vid, os.path.join(OUT, cls, f"{name}_{tag}.mp4")


def fetch(s, e, vid, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if vid.endswith(".mp4"):
        return cut(os.path.join(HERE, vid), s, e, dst)
    base = [YTDLP, "-q", "--no-warnings", "-f", "bv*[height<=720][ext=mp4]/bv*[height<=720]",
            "--js-runtimes", "node", "--ffmpeg-location", imageio_ffmpeg.get_ffmpeg_exe(), "--remux-video", "mp4"]
    url = f"https://www.youtube.com/watch?v={vid}"
    try:
        # --force-keyframes-at-cuts: 키프레임이 아니라 정확한 시간에서 자르도록 재인코딩
        subprocess.run(base + ["--download-sections", f"*{s}-{e}", "--force-keyframes-at-cuts", "-o", dst, url], check=True)
    except subprocess.CalledProcessError:
        # 일부 영상은 구간 받기에서 ffmpeg가 죽음 → 전체를 받아 로컬에서 자름
        full = os.path.join(HERE, "_full", f"{vid}.mp4")
        if not os.path.exists(full):
            subprocess.run(base + ["-o", full, url], check=True)
        return cut(full, s, e, dst)
    cap = cv2.VideoCapture(dst)
    fps, n = cap.get(cv2.CAP_PROP_FPS), cap.get(cv2.CAP_PROP_FRAME_COUNT)
    cap.release()
    want = to_sec(e) - to_sec(s)
    ok = fps > 0 and abs(n / fps - want) < 1.0
    print(f"{'ok ' if ok else 'LEN?'} {os.path.relpath(dst, OUT)}  fps={fps:.0f}  sec={n / max(fps, 1):.1f}/{want:.0f}", flush=True)


if __name__ == "__main__":
    for cls, name, s, e, vid, dst in clips():
        if os.path.exists(dst):
            continue
        try:
            fetch(s, e, vid, dst)
        except Exception as ex:  # 한 영상이 실패해도 나머지는 계속 받음
            print(f"FAIL {os.path.relpath(dst, OUT)}: {ex}", flush=True)
