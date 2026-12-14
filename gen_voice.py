r"""產生徒手健身頁的預錄語音檔。
用法：pip install edge-tts，然後在 C:\cowork\徒手健身 執行 python gen_voice.py
輸出到同資料夾下的 audio\，共 52 個 MP3。
需要 ffmpeg 才會修掉頭尾空白（沒有也能用，只是節拍會慢一點點）。
"""
import asyncio, os, shutil, subprocess, sys
import edge_tts

VOICE = "zh-TW-HsiaoChenNeural"
RATE = "+8%"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "audio")
TEXTS = {
"n_push0": "跪姿伏地挺身", "n_push1": "標準伏地挺身", "n_push2": "窄距伏地挺身",
"n_squat0": "椅子深蹲", "n_squat1": "徒手深蹲", "n_squat2": "跳躍深蹲",
"n_bridge0": "雙腳臀橋", "n_bridge1": "單腳臀橋", "n_bridge2": "單腳臀橋，頂端停兩秒",
"n_plank0": "跪姿平板", "n_plank1": "平板支撐", "n_plank2": "高平板交替點肩",
"n_lunge0": "扶牆後跨弓箭步", "n_lunge1": "後跨弓箭步", "n_lunge2": "交替跳換弓箭步",
"n_bug0": "死蟲式，只動腳", "n_bug1": "死蟲式，手腳對側", "n_bug2": "空心撐",
"n_jack0": "開合踏步", "n_jack1": "開合跳", "n_jack2": "登山者",
"n_wm0": "暖身開始，原地踏步", "n_wm1": "手臂繞環", "n_wm2": "髖關節繞環",
"n_wm3": "徒手早安式", "n_wm4": "慢速深蹲，三秒蹲下，一秒站起",
"n_cd0": "站姿大腿前側伸展", "n_cd1": "坐姿大腿後側伸展", "n_cd2": "門框胸部伸展", "n_cd3": "嬰兒式",
"go": "開始！", "last_go": "最後一個了，開始！",
"half0": "一半了", "half1": "一半了，保持節奏", "half2": "過一半了，很好",
"last10_0": "最後十秒，撐住", "last10_1": "最後十秒，加油", "last10_2": "最後十秒，你可以的",
"hold30": "還有三十秒，記得呼吸",
"rest_next": "休息，下一個是", "round1": "第一輪完成，喝口水。下一個是",
"main_done": "主訓練完成！休息一下，接著收操伸展", "finish": "完成！今天的二十分鐘達標",
"side": "換邊", "dir": "換方向",
"b_squat": "蹲", "b_2": "二", "b_3": "三", "b_up": "起",
"b_push": "推", "b_hold": "停", "b_down": "放"
}
FF = shutil.which("ffmpeg")
TRIM = ("silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
        "silenceremove=start_periods=1:start_threshold=-45dB,areverse")

async def one(key, text):
    raw = os.path.join(OUT, key + ".raw.mp3")
    dst = os.path.join(OUT, key + ".mp3")
    await edge_tts.Communicate(text, VOICE, rate=RATE).save(raw)
    if FF:
        subprocess.run([FF, "-loglevel", "error", "-y", "-i", raw, "-af", TRIM,
                        "-ac", "1", "-ar", "24000", "-b:a", "48k", dst], check=True)
        os.remove(raw)
    else:
        os.replace(raw, dst)
    print("ok", key)

async def main():
    os.makedirs(OUT, exist_ok=True)
    for k, t in TEXTS.items():
        for n in range(3):
            try:
                await one(k, t); break
            except Exception as e:
                print("retry", k, e)
    print(len(os.listdir(OUT)), "files in", OUT)

asyncio.run(main())
