#!/usr/bin/env python3
"""
Natural Human Uzbek Voiceover Generator for Economics Unlocked (Episode 2)
Powered by Gapiring v2 Neural TTS (Flow-LM + Mimi 24 kHz Neural Codec, CC BY 4.0)
with live human intonation, breath/pause cues, Literary Uzbek text normalization,
warm podcast mastering, and subtle documentary underscore.
"""
import os
import json
import wave
import shutil
import subprocess
from pathlib import Path
import numpy as np
from scipy import signal
from gapiring import Gapiring

SR = 24000
MODEL_CACHE = Path("/tmp/gapiring_v2_models")

SCENES = [
    {
        "id": "s01_title",
        "section": "0. KANAL KIRISHI",
        "role": "assistant",
        "manner": "warm",
        "pause_after": 0.55,
        "text_display": "ECONOMICS UNLOCKED — Iqtisodiyot sirlarini sodda va tushunarli tarzda ochamiz.",
        "tts_text": "Economics Unlocked — iqtisodiyot sirlarini sodda va tushunarli tarzda ochamiz. [pause] Bugungi mavzu: Inflyatsiya nima va nega narxlar oshib boradi?",
    },
    {
        "id": "s02_intro_hook",
        "section": "1. INTRO — KIRISH",
        "role": "assistant",
        "manner": "warm",
        "pause_after": 0.45,
        "text_display": "Tasavvur qiling: kecha 10 000 so‘mga sotib olgan mahsulotingizni bugun 12 000 so‘mga sotib olyapsiz.",
        "tts_text": "Tasavvur qiling: kecha 10 000 so‘mga sotib olgan mahsulotingizni bugun 12 000 so‘mga sotib olyapsiz.",
    },
    {
        "id": "s03_intro_question",
        "section": "1. INTRO — KIRISH",
        "role": "assistant",
        "manner": "warm",
        "pause_after": 0.50,
        "text_display": "Mahsulot o‘zgarmadi. Lekin uning narxi oshdi. Nima sababdan? Bu hodisa iqtisodiyotda inflyatsiya deb ataladi.",
        "tts_text": "Mahsulot o‘zgarmadi. Lekin uning narxi oshdi. [pause] Nima sababdan? Bu hodisa iqtisodiyotda inflyatsiya deb ataladi.",
    },
    {
        "id": "s04_intro_roadmap",
        "section": "1. INTRO — KIRISH",
        "role": "assistant",
        "manner": "calm",
        "pause_after": 0.65,
        "text_display": "Bugun biz inflyatsiya nima ekanini, uning sabablari va kundalik hayotimizga qanday ta’sir qilishini tushunib olamiz.",
        "tts_text": "Bugun biz inflyatsiya nima ekanini, uning sabablari va kundalik hayotimizga qanday ta’sir qilishini tushunib olamiz.",
    },
    {
        "id": "s05_def_core",
        "section": "2. INFLYATSIYA NIMA?",
        "role": "narrator",
        "manner": "article",
        "pause_after": 0.45,
        "text_display": "Inflyatsiya — iqtisodiyotda tovarlar va xizmatlar umumiy narx darajasining vaqt davomida oshishidir. Boshqacha aytganda, pulning xarid qobiliyati pasayadi.",
        "tts_text": "Xo‘sh, inflyatsiya nima? [pause] Inflyatsiya — iqtisodiyotda tovarlar va xizmatlar umumiy narx darajasining vaqt davomida oshishidir. Boshqacha aytganda, pulning xarid qobiliyati pasayadi.",
    },
    {
        "id": "s06_def_example",
        "section": "2. INFLYATSIYA NIMA?",
        "role": "narrator",
        "manner": "article",
        "pause_after": 0.65,
        "text_display": "Masalan, avval 100 000 so‘mga bir nechta mahsulot sotib olish mumkin edi. Vaqt o‘tishi bilan aynan shu mahsulotlar uchun ko‘proq pul kerak bo‘ladi.",
        "tts_text": "Masalan, avval 100 000 so‘mga bir nechta mahsulot sotib olish mumkin edi. Vaqt o‘tishi bilan aynan shu mahsulotlar uchun ko‘proq pul kerak bo‘lishi mumkin. Demak, pul miqdori o‘zgarmasa ham, uning xarid qobiliyati kamayishi mumkin.",
    },
    {
        "id": "s07_cause1_demand",
        "section": "3. ASOSIY SABABLAR",
        "role": "narrator",
        "manner": "article",
        "pause_after": 0.50,
        "text_display": "1-sabab: Talabning oshishi. Odamlar mahsulotlarni ko‘proq sotib olishni xohlasa, lekin bozorda mahsulot yetarli bo‘lmasa, narxlar ko‘tariladi.",
        "tts_text": "Inflyatsiyaning asosiy sabablari nimalardan iborat? [pause] Birinchisi — talabning oshishi. Agar odamlar mahsulotlarni ko‘proq sotib olishni xohlasa, lekin bozorda mahsulot yetarli bo‘lmasa, narxlar ko‘tarilishi mumkin.",
    },
    {
        "id": "s08_cause2_cost",
        "section": "3. ASOSIY SABABLAR",
        "role": "narrator",
        "manner": "article",
        "pause_after": 0.50,
        "text_display": "2-sabab: Ishlab chiqarish xarajatlari. Elektr energiyasi, transport, xomashyo va ishchi kuchi xarajatlari oshsa, mahsulot narxi ham oshadi.",
        "tts_text": "Ikkinchisi — ishlab chiqarish xarajatlarining oshishi. Masalan, elektr energiyasi, transport, xomashyo va ishchi kuchi xarajatlari oshsa, korxonalar mahsulot narxini ham oshirishi mumkin.",
    },
    {
        "id": "s09_cause3_money",
        "section": "3. ASOSIY SABABLAR",
        "role": "narrator",
        "manner": "article",
        "pause_after": 0.65,
        "text_display": "3-sabab: Pul massasining tez o‘sishi. Pul miqdori mahsulot va xizmatlarga nisbatan tezroq oshsa, inflyatsion bosim kuchayadi.",
        "tts_text": "Uchinchisi — pul massasining tez o‘sishi. Iqtisodiyotdagi pul miqdori ishlab chiqarilayotgan mahsulot va xizmatlarga nisbatan tezroq oshsa, bu ham inflyatsion bosimni kuchaytirishi mumkin.",
    },
    {
        "id": "s10_impact_daily",
        "section": "4. KUNDALIK HAYOTGA TA’SIRI",
        "role": "assistant",
        "manner": "warm",
        "pause_after": 0.45,
        "text_display": "Inflyatsiya har bir insonning kundalik hayotiga ta’sir ko‘rsatadi: oziq-ovqat, kiyim-kechak, transport va xizmatlar narxi oshadi.",
        "tts_text": "Inflyatsiya oddiy odamlarga qanday ta’sir qiladi? [pause] Inflyatsiya har bir insonning kundalik hayotiga ta’sir ko‘rsatadi. Oziq-ovqat, kiyim-kechak, transport va boshqa xizmatlar narxi oshishi mumkin.",
    },
    {
        "id": "s11_impact_income",
        "section": "4. KUNDALIK HAYOTGA TA’SIRI",
        "role": "assistant",
        "manner": "calm",
        "pause_after": 0.65,
        "text_display": "Agar daromad narxlar o‘sishiga mos ravishda oshmasa, xarid qobiliyati pasayadi va har bir oilaning turmush darajasiga ta’sir qiladi.",
        "tts_text": "Agar insonning daromadi narxlar o‘sishiga mos ravishda oshmasa, uning xarid qobiliyati pasayadi. Shuning uchun inflyatsiya nafaqat iqtisodiy ko‘rsatkich, balki har bir oilaning turmush darajasiga ta’sir qiluvchi muhim omildir.",
    },
    {
        "id": "s12_control_cb",
        "section": "5. QANDAY NAZORAT QILINADI?",
        "role": "narrator",
        "manner": "article",
        "pause_after": 0.45,
        "text_display": "Markaziy banklar foiz stavkalarini o‘zgartirish va pul-kredit siyosati orqali talab va narxlar barqarorligiga ta’sir ko‘rsatadi.",
        "tts_text": "Inflyatsiyani qanday nazorat qilish mumkin? [pause] Markaziy banklar inflyatsiyani nazorat qilishda muhim rol o‘ynaydi. Ular foiz stavkalarini o‘zgartirish va pul-kredit siyosatining boshqa vositalaridan foydalanish orqali iqtisodiyotdagi talab va narxlar barqarorligiga ta’sir ko‘rsatadi.",
    },
    {
        "id": "s13_control_supply",
        "section": "5. QANDAY NAZORAT QILINADI?",
        "role": "narrator",
        "manner": "article",
        "pause_after": 0.65,
        "text_display": "Ishlab chiqarishni rivojlantirish, raqobatni kuchaytirish va mahsulot taklifini oshirish ham muhim ahamiyatga ega.",
        "tts_text": "Bundan tashqari, ishlab chiqarishni rivojlantirish, raqobatni kuchaytirish va mahsulot taklifini oshirish ham muhim ahamiyatga ega.",
    },
    {
        "id": "s14_summary",
        "section": "6. XULOSA",
        "role": "assistant",
        "manner": "calm",
        "pause_after": 0.50,
        "text_display": "Xulosa: Inflyatsiya — narxlarning umumiy oshishi va pulning xarid qobiliyati pasayishi bo‘lib, moliyaviy qarorlarimizga ta’sir qiladi.",
        "tts_text": "Xulosa qilib aytganda, inflyatsiya — narxlarning umumiy oshishi va pulning xarid qobiliyati pasayishidir. Uni tushunish har bir inson uchun muhim, chunki inflyatsiya bizning daromadimiz, xarajatlarimiz va kelajakdagi moliyaviy qarorlarimizga ta’sir qiladi.",
    },
    {
        "id": "s15_outro",
        "section": "6. XULOSA",
        "role": "assistant",
        "manner": "warm",
        "pause_after": 1.20,
        "text_display": "ECONOMICS UNLOCKED — Iqtisodiyot sirlarini ochamiz! Kanalimizni kuzatib boring.",
        "tts_text": "Economics Unlocked kanalida biz iqtisodiyotning eng muhim tushunchalarini sodda va tushunarli tarzda o‘rganishda davom etamiz. Agar siz ham iqtisodiyotni chuqurroq tushunishni istasangiz, kanalimizni kuzatib boring. [pause] Economics Unlocked — iqtisodiyot sirlarini ochamiz!",
    },
]


def ensure_gapiring_model() -> Path:
    """Ensures Gapiring v2 neural Uzbek model bundle is unpacked and ready."""
    edge_dir = MODEL_CACHE / "edge"
    if (edge_dir / "flow_lm_main_int8.onnx").is_file() and (edge_dir / "voices" / "m1.npy").is_file():
        return MODEL_CACHE

    ios_repo = Path("/tmp/gapiring-ios")
    if not ios_repo.is_dir():
        subprocess.run(
            ["git", "clone", "--depth=1", "https://github.com/Islomov49/gapiring-ios.git", str(ios_repo)],
            check=True,
        )
    src = ios_repo / "Sources" / "Gapiring" / "Model"
    (edge_dir / "voices").mkdir(parents=True, exist_ok=True)
    meta = json.loads((src / "bundle.json").read_text())
    for fname in [
        "bundle.json",
        "tokenizer.json",
        "text_conditioner_int8.onnx",
        "flow_lm_main_int8.onnx",
        "flow_lm_flow_int8.onnx",
        "mimi_decoder_int8.onnx",
    ]:
        shutil.copy2(src / fname, edge_dir / fname)
    for v_name, shape in meta["voice_shapes"].items():
        arr = np.fromfile(src / "voices" / f"{v_name}.bin", dtype="<f4").reshape(shape)
        np.save(edge_dir / "voices" / f"{v_name}.npy", arr)
    return MODEL_CACHE


def master_human_voice(audio: np.ndarray, sr: int = SR) -> np.ndarray:
    """
    Transparent studio podcast vocal chain:
    Preserves natural human breath, consonant crispness, and warm chest resonance
    while ensuring consistent broadcast loudness across all 15 scenes.
    """
    x = audio.astype(np.float32)
    # Trim leading/trailing digital silence gently
    idx = np.where(np.abs(x) > 0.003)[0]
    if len(idx) > 0:
        s0 = max(0, idx[0] - int(0.05 * sr))
        s1 = min(len(x), idx[-1] + int(0.10 * sr))
        x = x[s0:s1]

    # Clean sub-bass rumble below 65 Hz
    sos_hp = signal.butter(2, 65.0 / (sr / 2), btype="highpass", output="sos")
    x = signal.sosfilt(sos_hp, x)

    # Gentle studio mic warmth (+1.2 dB around 160 Hz) & presence (+1.0 dB around 3.6 kHz)
    b_w, a_w = signal.iirpeak(160.0 / (sr / 2), Q=1.1)
    b_p, a_p = signal.iirpeak(3600.0 / (sr / 2), Q=1.4)
    x = x + 0.12 * signal.lfilter(b_w, a_w, x) + 0.09 * signal.lfilter(b_p, a_p, x)

    # RMS-consistent loudness normalization + soft peak limiter
    rms = np.sqrt(np.mean(x ** 2)) + 1e-8
    target_rms = 0.125
    x = x * (target_rms / rms)
    x = np.tanh(x * 1.08) / np.tanh(1.08) * 0.88
    return x


def generate_ambient_score(total_samples: int, sr: int = SR) -> np.ndarray:
    """Subtle warm ambient underscore (-26 dB under voice, PsychLoop style)."""
    chords = [
        [220.0, 261.63, 329.63, 392.00],  # Am7
        [174.61, 220.0, 261.63, 329.63],  # Fmaj7
        [130.81, 196.0, 261.63, 329.63],  # Cmaj
        [196.00, 246.94, 293.66, 329.63], # G6
    ]
    bar_len = 6.0
    music = np.zeros(total_samples, dtype=np.float32)
    num_bars = int(np.ceil((total_samples / sr) / bar_len))

    for b in range(num_bars):
        i0 = int(b * bar_len * sr)
        i1 = min(total_samples, int((b + 1.35) * bar_len * sr))
        if i0 >= total_samples:
            break
        seg_len = i1 - i0
        tb = np.arange(seg_len, dtype=np.float32) / sr
        env = np.sin(np.pi * np.clip(tb / (seg_len / sr), 0, 1)) ** 1.4
        chord = chords[b % len(chords)]
        pad = np.zeros(seg_len, dtype=np.float32)
        for k, freq in enumerate(chord):
            pad += (0.5 / (k + 1.2)) * np.sin(2 * np.pi * freq * tb + k * 0.7)
            pad += (0.14 / (k + 1.2)) * np.sin(2 * np.pi * (freq * 2.0) * tb)
        music[i0:i1] += pad * env

    sos_lp = signal.butter(2, 880.0 / (sr / 2), btype="lowpass", output="sos")
    music = signal.sosfilt(sos_lp, music)
    peak = np.max(np.abs(music)) + 1e-8
    return (music / peak) * 0.045


def make_sfx_pop(sr: int = SR) -> np.ndarray:
    n = int(0.08 * sr)
    t = np.arange(n, dtype=np.float32) / sr
    freq = 300.0 + 220.0 * np.exp(-t * 48.0)
    phase = np.cumsum(2 * np.pi * freq / sr)
    return np.sin(phase) * np.exp(-t * 45.0) * 0.08


def main():
    os.makedirs("build_assets/audio", exist_ok=True)
    os.makedirs("videos", exist_ok=True)

    model_root = ensure_gapiring_model()
    print("Loading Gapiring v2 Neural Uzbek TTS (m1 human male narrator)...")
    tts = Gapiring("edge", path=model_root, threads=2, normalize="literary")

    timeline = []
    voice_chunks = []
    cur_time = 0.35
    voice_chunks.append(np.zeros(int(cur_time * SR), dtype=np.float32))

    for idx, sc in enumerate(SCENES):
        raw_audio = tts.speak(
            sc["tts_text"],
            voice="m1",
            role=sc["role"],
            manner=sc["manner"],
            seed=3,
        )
        clean_v = master_human_voice(raw_audio, SR)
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
        print(f"[{idx+1:02d}/{len(SCENES)}] {sc['id']:20s} ({sc['role']}/{sc['manner']}) | {speech_dur:5.2f}s + {pause_dur:.2f}s -> {cur_time:6.2f}s")

    voice_track = np.concatenate(voice_chunks)
    total_samples = len(voice_track)

    # Save standalone pure voiceover WAV as well so user can inspect/reuse the clean voice!
    voice_only_wav = "videos/Economics_Unlocked_2_Ovoz_Uzbek.wav"
    with wave.open(voice_only_wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(voice_track, -0.98, 0.98) * 32767.0).astype(np.int16).tobytes())

    ambient = generate_ambient_score(total_samples, SR)
    pop = make_sfx_pop(SR)
    sfx_track = np.zeros(total_samples, dtype=np.float32)
    for item in timeline:
        s_idx = max(0, int(item["start"] * SR) - int(0.03 * SR))
        if s_idx + len(pop) < total_samples:
            sfx_track[s_idx:s_idx + len(pop)] += pop

    fade_len = int(1.1 * SR)
    if total_samples > fade_len:
        ambient[-fade_len:] *= np.linspace(1.0, 0.0, fade_len)

    master = np.clip(voice_track + ambient + sfx_track, -0.98, 0.98)
    master_wav = "build_assets/audio/master_uzbek.wav"
    with wave.open(master_wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((master * 32767.0).astype(np.int16).tobytes())

    with open("build_assets/timeline.json", "w", encoding="utf-8") as f:
        json.dump({
            "sample_rate": SR,
            "total_duration": round(total_samples / SR, 3),
            "voice_engine": "Gapiring v2 Neural Uzbek TTS (m1 human voice, 24 kHz)",
            "scenes": timeline,
        }, f, ensure_ascii=False, indent=2)

    print(f"\nSaved natural Uzbek human voiceover: {master_wav} & {voice_only_wav} ({total_samples/SR:.2f}s)")


if __name__ == "__main__":
    main()
