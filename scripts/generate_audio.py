#!/usr/bin/env python3
"""
Synthesizes authentic Uzbek voiceover for Economics Unlocked Episode 2
using native Uzbek RHVoice (Islom voice) + broadcast EQ, warmth, and ambient background score.
"""
import os
import json
import wave
import subprocess
import numpy as np
from scipy import signal

SCENES = [
    {
        "id": "s01_title",
        "section": "0. KANAL KIRISHI",
        "pause_after": 0.55,
        "text_display": "ECONOMICS UNLOCKED — Iqtisodiyot sirlarini sodda va tushunarli tarzda ochamiz.",
        "tts_text": "Ekonomiks Anlokd. Iqtisodiyot sirlarini sodda va tushunarli tarzda ochamiz. Bugungi mavzu: Inflyatsiya nima va nega narxlar oshib boradi?",
    },
    {
        "id": "s02_intro_hook",
        "section": "1. INTRO — KIRISH",
        "pause_after": 0.45,
        "text_display": "Tasavvur qiling: kecha 10 000 so‘mga sotib olgan mahsulotingizni bugun 12 000 so‘mga sotib olyapsiz.",
        "tts_text": "Tasavvur qiling: kecha o'n ming so'mga sotib olgan mahsulotingizni, bugun o'n ikki ming so'mga sotib olyapsiz.",
    },
    {
        "id": "s03_intro_question",
        "section": "1. INTRO — KIRISH",
        "pause_after": 0.50,
        "text_display": "Mahsulot o‘zgarmadi. Lekin uning narxi oshdi. Nima sababdan? Bu hodisa iqtisodiyotda inflyatsiya deb ataladi.",
        "tts_text": "Mahsulot o'zgarmadi. Lekin uning narxi oshdi. Nima sababdan? Bu hodisa iqtisodiyotda inflyatsiya deb ataladi.",
    },
    {
        "id": "s04_intro_roadmap",
        "section": "1. INTRO — KIRISH",
        "pause_after": 0.65,
        "text_display": "Bugun biz inflyatsiya nima ekanini, uning sabablari va kundalik hayotimizga qanday ta’sir qilishini tushunib olamiz.",
        "tts_text": "Bugun biz inflyatsiya nima ekanini, uning sabablari, va kundalik hayotimizga qanday ta'sir qilishini tushunib olamiz.",
    },
    {
        "id": "s05_def_core",
        "section": "2. INFLYATSIYA NIMA?",
        "pause_after": 0.45,
        "text_display": "Inflyatsiya — iqtisodiyotda tovarlar va xizmatlar umumiy narx darajasining vaqt davomida oshishidir. Boshqacha aytganda, pulning xarid qobiliyati pasayadi.",
        "tts_text": "Xo'sh, inflyatsiya nima? Inflyatsiya, bu iqtisodiyotda tovarlar va xizmatlar umumiy narx darajasining vaqt davomida oshishidir. Boshqacha aytganda, pulning xarid qobiliyati pasayadi.",
    },
    {
        "id": "s06_def_example",
        "section": "2. INFLYATSIYA NIMA?",
        "pause_after": 0.65,
        "text_display": "Masalan, avval 100 000 so‘mga bir nechta mahsulot sotib olish mumkin edi. Vaqt o‘tishi bilan aynan shu mahsulotlar uchun ko‘proq pul kerak bo‘ladi.",
        "tts_text": "Masalan, avval yuz ming so'mga bir nechta mahsulot sotib olish mumkin edi. Vaqt o'tishi bilan, aynan shu mahsulotlar uchun ko'proq pul kerak bo'lishi mumkin. Demak, pul miqdori o'zgarmasa ham, uning xarid qobiliyati kamayishi mumkin.",
    },
    {
        "id": "s07_cause1_demand",
        "section": "3. ASOSIY SABABLAR",
        "pause_after": 0.50,
        "text_display": "1-sabab: Talabning oshishi. Odamlar mahsulotlarni ko‘proq sotib olishni xohlasa, lekin bozorda mahsulot yetarli bo‘lmasa, narxlar ko‘tariladi.",
        "tts_text": "Inflyatsiyaning asosiy sabablari nimalardan iborat? Birinchisi: talabning oshishi. Agar odamlar mahsulotlarni ko'proq sotib olishni xohlasa, lekin bozorda mahsulot yetarli bo'lmasa, narxlar ko'tarilishi mumkin.",
    },
    {
        "id": "s08_cause2_cost",
        "section": "3. ASOSIY SABABLAR",
        "pause_after": 0.50,
        "text_display": "2-sabab: Ishlab chiqarish xarajatlari. Elektr energiyasi, transport, xomashyo va ishchi kuchi xarajatlari oshsa, mahsulot narxi ham oshadi.",
        "tts_text": "Ikkinchisi: ishlab chiqarish xarajatlarining oshishi. Masalan, elektr energiyasi, transport, xomashyo va ishchi kuchi xarajatlari oshsa, korxonalar mahsulot narxini ham oshirishi mumkin.",
    },
    {
        "id": "s09_cause3_money",
        "section": "3. ASOSIY SABABLAR",
        "pause_after": 0.65,
        "text_display": "3-sabab: Pul massasining tez o‘sishi. Pul miqdori mahsulot va xizmatlarga nisbatan tezroq oshsa, inflyatsion bosim kuchayadi.",
        "tts_text": "Uchinchisi: pul massasining tez o'sishi. Iqtisodiyotdagi pul miqdori, ishlab chiqarilayotgan mahsulot va xizmatlarga nisbatan tezroq oshsa, bu ham inflyatsion bosimni kuchaytirishi mumkin.",
    },
    {
        "id": "s10_impact_daily",
        "section": "4. KUNDALIK HAYOTGA TA’SIRI",
        "pause_after": 0.45,
        "text_display": "Inflyatsiya har bir insonning kundalik hayotiga ta’sir ko‘rsatadi: oziq-ovqat, kiyim-kechak, transport va xizmatlar narxi oshadi.",
        "tts_text": "Inflyatsiya oddiy odamlarga qanday ta'sir qiladi? Inflyatsiya har bir insonning kundalik hayotiga ta'sir ko'rsatadi. Oziq-ovqat, kiyim-kechak, transport va boshqa xizmatlar narxi oshishi mumkin.",
    },
    {
        "id": "s11_impact_income",
        "section": "4. KUNDALIK HAYOTGA TA’SIRI",
        "pause_after": 0.65,
        "text_display": "Agar daromad narxlar o‘sishiga mos ravishda oshmasa, xarid qobiliyati pasayadi va har bir oilaning turmush darajasiga ta’sir qiladi.",
        "tts_text": "Agar insonning daromadi narxlar o'sishiga mos ravishda oshmasa, uning xarid qobiliyati pasayadi. Shuning uchun inflyatsiya nafaqat iqtisodiy ko'rsatkich, balki har bir oilaning turmush darajasiga ta'sir qiluvchi muhim omildir.",
    },
    {
        "id": "s12_control_cb",
        "section": "5. QANDAY NAZORAT QILINADI?",
        "pause_after": 0.45,
        "text_display": "Markaziy banklar foiz stavkalarini o‘zgartirish va pul-kredit siyosati orqali talab va narxlar barqarorligiga ta’sir ko‘rsatadi.",
        "tts_text": "Inflyatsiyani qanday nazorat qilish mumkin? Markaziy banklar inflyatsiyani nazorat qilishda muhim rol o'ynaydi. Ular foiz stavkalarini o'zgartirish, va pul-kredit siyosatining boshqa vositalaridan foydalanish orqali, iqtisodiyotdagi talab va narxlar barqarorligiga ta'sir ko'rsatadi.",
    },
    {
        "id": "s13_control_supply",
        "section": "5. QANDAY NAZORAT QILINADI?",
        "pause_after": 0.65,
        "text_display": "Ishlab chiqarishni rivojlantirish, raqobatni kuchaytirish va mahsulot taklifini oshirish ham muhim ahamiyatga ega.",
        "tts_text": "Bundan tashqari, ishlab chiqarishni rivojlantirish, raqobatni kuchaytirish va mahsulot taklifini oshirish ham muhim ahamiyatga ega.",
    },
    {
        "id": "s14_summary",
        "section": "6. XULOSA",
        "pause_after": 0.50,
        "text_display": "Xulosa: Inflyatsiya — narxlarning umumiy oshishi va pulning xarid qobiliyati pasayishi bo‘lib, moliyaviy qarorlarimizga ta’sir qiladi.",
        "tts_text": "Xulosa qilib aytganda, inflyatsiya, bu narxlarning umumiy oshishi va pulning xarid qobiliyati pasayishidir. Uni tushunish har bir inson uchun muhim, chunki inflyatsiya bizning daromadimiz, xarajatlarimiz va kelajakdagi moliyaviy qarorlarimizga ta'sir qiladi.",
    },
    {
        "id": "s15_outro",
        "section": "6. XULOSA",
        "pause_after": 1.20,
        "text_display": "ECONOMICS UNLOCKED — Iqtisodiyot sirlarini ochamiz! Kanalimizni kuzatib boring.",
        "tts_text": "Ekonomiks Anlokd kanalida biz iqtisodiyotning eng muhim tushunchalarini sodda va tushunarli tarzda o'rganishda davom etamiz. Agar siz ham iqtisodiyotni chuqurroq tushunishni istasangiz, kanalimizni kuzatib boring. Ekonomiks Anlokd: iqtisodiyot sirlarini ochamiz!",
    },
]

SR = 24000
RHVOICE_BIN = "/tmp/rhv_install/bin/RHVoice-test"
ENV = os.environ.copy()
ENV["LD_LIBRARY_PATH"] = "/tmp/rhv_install/lib:" + ENV.get("LD_LIBRARY_PATH", "")


def enhance_voice(samples: np.ndarray, sr: int = SR) -> np.ndarray:
    """Broadcast podcast chain: high-pass 75Hz, warm low-mid boost, smooth top-end, soft limiter."""
    x = samples.astype(np.float32) / 32768.0
    # Trim leading/trailing near-silence gently
    abs_x = np.abs(x)
    idx = np.where(abs_x > 0.004)[0]
    if len(idx) > 0:
        start = max(0, idx[0] - int(0.06 * sr))
        end = min(len(x), idx[-1] + int(0.10 * sr))
        x = x[start:end]

    # High-pass filter at 75 Hz
    sos_hp = signal.butter(2, 75.0 / (sr / 2), btype="highpass", output="sos")
    x = signal.sosfilt(sos_hp, x)

    # Subtle warmth boost around 180 Hz
    b_warm, a_warm = signal.iirpeak(185.0 / (sr / 2), Q=1.2)
    x = x + 0.18 * signal.lfilter(b_warm, a_warm, x)

    # Gentle low-pass at 9.5 kHz to smooth any metallic edge
    sos_lp = signal.butter(2, 9500.0 / (sr / 2), btype="lowpass", output="sos")
    x = signal.sosfilt(sos_lp, x)

    # Tiny room ambience (early reflections 18ms + 33ms)
    out = x.copy()
    d1, d2 = int(0.018 * sr), int(0.033 * sr)
    if len(out) > d2:
        out[d1:] += 0.045 * x[:-d1]
        out[d2:] += 0.025 * x[:-d2]

    # Soft knee compression / normalization
    peak = np.max(np.abs(out)) + 1e-8
    out = out / peak * 0.88
    out = np.tanh(out * 1.15) / np.tanh(1.15) * 0.86
    return out


def generate_ambient_score(total_samples: int, sr: int = SR) -> np.ndarray:
    """
    Minimal warm ambient documentary underscore (PsychLoop / Kurzgesagt inspired):
    Gentle evolving warm sine/triangle pad chords in A minor / F major7 / C major / G6
    at very low volume (-23 dB under voice) + subtle transition chimes.
    """
    t = np.arange(total_samples, dtype=np.float32) / sr
    chords = [
        [220.0, 261.63, 329.63, 392.00],  # Am7
        [174.61, 220.0, 261.63, 329.63],  # Fmaj7
        [130.81, 196.0, 261.63, 329.63],  # Cmaj
        [196.00, 246.94, 293.66, 329.63], # G6
    ]
    bar_len = 6.0  # seconds per chord
    music = np.zeros(total_samples, dtype=np.float32)
    num_bars = int(np.ceil((total_samples / sr) / bar_len))

    for b in range(num_bars):
        i0 = int(b * bar_len * sr)
        i1 = min(total_samples, int((b + 1.35) * bar_len * sr))
        if i0 >= total_samples:
            break
        seg_len = i1 - i0
        tb = np.arange(seg_len, dtype=np.float32) / sr
        # Smooth attack and release envelope
        env = np.sin(np.pi * np.clip(tb / (seg_len / sr), 0, 1)) ** 1.4
        chord = chords[b % len(chords)]
        pad = np.zeros(seg_len, dtype=np.float32)
        for k, freq in enumerate(chord):
            pad += (0.5 / (k + 1.2)) * np.sin(2 * np.pi * freq * tb + k * 0.7)
            pad += (0.15 / (k + 1.2)) * np.sin(2 * np.pi * (freq * 2.0) * tb)
        # Subtle warm pluck on beat 1 & beat 3
        for p_offset, note in [(0.0, chord[2] * 2), (bar_len * 0.5, chord[1] * 2)]:
            pi0 = int(p_offset * sr)
            plen = min(int(1.2 * sr), seg_len - pi0)
            if plen > 0 and pi0 < seg_len:
                tp = np.arange(plen, dtype=np.float32) / sr
                pluck = 0.16 * np.exp(-tp * 4.5) * np.sin(2 * np.pi * note * tp)
                pad[pi0:pi0 + plen] += pluck
        music[i0:i1] += pad * env

    # Warm lowpass on pad so it never clashes with speech frequencies
    sos_lp = signal.butter(2, 950.0 / (sr / 2), btype="lowpass", output="sos")
    music = signal.sosfilt(sos_lp, music)
    peak = np.max(np.abs(music)) + 1e-8
    music = (music / peak) * 0.065
    return music


def make_sfx_pop(sr: int = SR) -> np.ndarray:
    """Subtle clean paper/marker pop for scene transitions."""
    n = int(0.09 * sr)
    t = np.arange(n, dtype=np.float32) / sr
    freq = 320.0 + 260.0 * np.exp(-t * 45.0)
    phase = np.cumsum(2 * np.pi * freq / sr)
    pop = np.sin(phase) * np.exp(-t * 42.0) * 0.11
    return pop


def main():
    os.makedirs("build_assets/audio", exist_ok=True)
    timeline = []
    voice_chunks = []
    cur_time = 0.35  # 350ms gentle lead-in
    voice_chunks.append(np.zeros(int(cur_time * SR), dtype=np.float32))

    for idx, sc in enumerate(SCENES):
        raw_wav = f"build_assets/audio/{sc['id']}_raw.wav"
        # Use rate 94% for calm, thoughtful PsychLoop educator pacing
        subprocess.run(
            [RHVOICE_BIN, "-p", "Islom", "-q", "max", "-r", "94", "-t", "98", "-o", raw_wav],
            input=sc["tts_text"].encode("utf-8"),
            env=ENV,
            check=True,
        )
        with wave.open(raw_wav, "rb") as w:
            raw_samples = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)

        clean_v = enhance_voice(raw_samples, SR)
        speech_dur = len(clean_v) / SR
        pause_dur = sc["pause_after"]
        scene_dur = speech_dur + pause_dur

        timeline.append({
            "index": idx,
            "id": sc["id"],
            "section": sc["section"],
            "text_display": sc["text_display"],
            "tts_text": sc["tts_text"],
            "start": round(cur_time, 3),
            "speech_end": round(cur_time + speech_dur, 3),
            "end": round(cur_time + scene_dur, 3),
            "duration": round(scene_dur, 3),
        })

        voice_chunks.append(clean_v)
        voice_chunks.append(np.zeros(int(pause_dur * SR), dtype=np.float32))
        cur_time += scene_dur
        print(f"[{idx+1:02d}/{len(SCENES)}] {sc['id']:20s} | {speech_dur:5.2f}s + {pause_dur:.2f}s -> end {cur_time:6.2f}s")

    voice_track = np.concatenate(voice_chunks)
    total_samples = len(voice_track)
    ambient = generate_ambient_score(total_samples, SR)

    # Add subtle transition pop at the start of each scene
    pop = make_sfx_pop(SR)
    sfx_track = np.zeros(total_samples, dtype=np.float32)
    for item in timeline:
        s_idx = max(0, int(item["start"] * SR) - int(0.03 * SR))
        if s_idx + len(pop) < total_samples:
            sfx_track[s_idx:s_idx + len(pop)] += pop

    #Fade out ambient at the very end
    fade_len = int(1.1 * SR)
    if total_samples > fade_len:
        ambient[-fade_len:] *= np.linspace(1.0, 0.0, fade_len)

    master = np.clip(voice_track + ambient + sfx_track, -0.98, 0.98)
    master_int16 = (master * 32767.0).astype(np.int16)

    master_wav = "build_assets/audio/master_uzbek.wav"
    with wave.open(master_wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(master_int16.tobytes())

    with open("build_assets/timeline.json", "w", encoding="utf-8") as f:
        json.dump({
            "sample_rate": SR,
            "total_duration": round(total_samples / SR, 3),
            "scenes": timeline,
        }, f, ensure_ascii=False, indent=2)

    print(f"\nMaster Uzbek audio saved: {master_wav} ({total_samples/SR:.2f} seconds)")


if __name__ == "__main__":
    main()
