import re
import json
import pandas as pd
import spacy
import streamlit as st
from collections import Counter
from pathlib import Path

# -------------------- SETUP --------------------

# Safe spaCy loader (never crashes demo)
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    nlp = spacy.blank("en")

Path("output").mkdir(exist_ok=True)

# -------------------- UTILITIES --------------------

def is_character_name(line):
    return line.isupper() and len(line.split()) <= 3

def extract_tag(lines, tag_name):
    value = None
    clean_lines = []
    pattern = re.compile(rf"\[{tag_name}:\s*(.*?)\]", re.IGNORECASE)

    for line in lines:
        match = pattern.search(line)
        if match:
            value = match.group(1).strip()
        else:
            clean_lines.append(line)

    return value, clean_lines

def normalize_camera_angle(text):
    t = text.lower()
    if "close" in t:
        return "CLOSE_UP"
    if "medium" in t:
        return "MEDIUM_SHOT"
    if "wide" in t or "long" in t:
        return "WIDE_SHOT"
    return text.upper().replace(" ", "_")

def auto_format_screenplay(text):
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    formatted = []

    location = "ROOM"
    time = "DAY"
    joined = " ".join(lines).lower()

    if "night" in joined:
        time = "NIGHT"
    if "street" in joined or "road" in joined:
        location = "STREET"

    formatted.append(f"INT. {location} – {time}")
    formatted.append("")

    for line in lines:
        lower = line.lower()

        if any(k in lower for k in ["close up", "close-up", "medium shot", "wide shot", "long shot"]):
            formatted.append(f"[CAMERA: {line.upper()}]")
            continue

        if any(k in lower for k in ["move", "moves", "push", "pull", "pan", "tilt", "zoom"]):
            formatted.append(f"[CAMERA MOVEMENT: {line.upper()}]")
            continue

        if len(line.split()) <= 8 and any(w in lower for w in ["i", "we", "you", "can't", "don't"]):
            formatted.append("UNKNOWN")
            formatted.append(line.capitalize())
            formatted.append("")
            continue

        formatted.append(line.capitalize())

    return "\n".join(formatted)

# -------------------- SCENE ANALYSIS --------------------

def detect_mood(scene):
    tense = {"run", "gun", "kill", "shout", "chase", "slam"}
    energetic = {"crowd", "traffic", "fast", "busy"}
    dramatic = {"can't", "leave", "sorry"}

    score = Counter()

    if scene["time"] == "NIGHT":
        score["TENSE"] += 1
        score["DRAMATIC"] += 1
    else:
        score["CALM"] += 1

    for a in scene["actions"]:
        for w in a.lower().split():
            if w in tense:
                score["TENSE"] += 2
            if w in energetic:
                score["ENERGETIC"] += 2

    for d in scene["dialogue"]:
        for w in d["line"].lower().split():
            if w in dramatic:
                score["DRAMATIC"] += 2

    return score.most_common(1)[0][0] if score else "CALM"

def action_intensity(scene):
    n = len(scene["actions"])
    if n < 4:
        return "LOW"
    elif n < 8:
        return "MEDIUM"
    return "HIGH"

def scene_risk(scene):
    score = len(scene["characters"]) + len(scene["props"]) + len(scene["actions"])
    if score < 8:
        return "LOW"
    elif score < 15:
        return "MEDIUM"
    return "HIGH"

def detect_camera_conflicts(scene):
    issues = []

    angle = scene["camera_angle"]
    move = scene["camera_movement"]
    mood = scene["mood"]
    intensity = scene["action_intensity"]

    if mood == "TENSE" and angle == "CLOSE_UP":
        issues.append("Tense scenes usually benefit from wider framing")

    if intensity == "HIGH" and (move is None or "static" in move.lower()):
        issues.append("High-action scenes often use dynamic camera movement")

    if mood == "DRAMATIC" and angle == "WIDE_SHOT":
        issues.append("Emotional scenes often use close-ups")

    return issues

# -------------------- CORE PARSER --------------------

def parse_screenplay(text):
    scene_blocks = re.split(r'\n(?=INT\.|EXT\.)', text)
    scenes = []

    for idx, block in enumerate(scene_blocks, start=1):
        lines = [l.strip() for l in block.split("\n") if l.strip()]
        if not lines:
            continue

        header = lines[0]
        match = re.match(r'(INT\.|EXT\.)\s*(.*?)\s*[–-]\s*(DAY|NIGHT)', header)
        if not match:
            continue

        location = match.group(2).upper()
        time = match.group(3)

        camera_angle, lines = extract_tag(lines, "CAMERA")
        camera_movement, lines = extract_tag(lines, "CAMERA MOVEMENT")

        if camera_angle:
            camera_angle = normalize_camera_angle(camera_angle)

        dialogue, actions, characters, props = [], [], set(), set()

        i = 1
        while i < len(lines):
            if is_character_name(lines[i]):
                speaker = lines[i]
                i += 1
                if i < len(lines):
                    dialogue.append({"speaker": speaker, "line": lines[i]})
                    characters.add(speaker.title())
            else:
                actions.append(lines[i])
            i += 1

        doc = nlp(" ".join(actions))
        for t in doc:
            if t.pos_ == "NOUN" and t.text.isalpha():
                props.add(t.text.lower())

        scene = {
            "scene_id": idx,
            "location": location,
            "time": time,
            "characters": sorted(characters),
            "props": sorted(props),
            "actions": actions,
            "dialogue": dialogue,
            "camera_angle": camera_angle,
            "camera_movement": camera_movement
        }

        scene["mood"] = detect_mood(scene)
        scene["action_intensity"] = action_intensity(scene)
        scene["risk"] = scene_risk(scene)
        scene["camera_conflicts"] = detect_camera_conflicts(scene)

        scenes.append(scene)

    return scenes

# -------------------- UNITY JSON EXPORT --------------------

def export_scenes_to_json(scenes, filename="output/scenes.json"):
    export = []

    for s in scenes:
        export.append({
            "scene_id": s["scene_id"],
            "location": s["location"],
            "time_of_day": s["time"],
            "mood": s["mood"],
            "action_intensity": s["action_intensity"],
            "risk": s["risk"],
            "camera": {
                "angle": s["camera_angle"] or "AUTO",
                "movement": s["camera_movement"] or "STATIC"
            },
            "characters": s["characters"],
            "props": s["props"]
        })

    with open(filename, "w") as f:
        json.dump(export, f, indent=4)

# -------------------- STREAMLIT UI --------------------

st.set_page_config(page_title="AI Previsualizer", layout="wide")
st.title("🎬 Cinematic Previsualization Dashboard")

mode = st.radio("Input Mode", ["Upload Screenplay", "Manual Input"])
text = None

if mode == "Upload Screenplay":
    f = st.file_uploader("Upload .txt screenplay", type="txt")
    if f:
        text = f.read().decode("utf-8")
else:
    auto = st.checkbox("🧹 Auto-format messy text")
    text = st.text_area("Paste screenplay text", height=300)
    if text and auto:
        text = auto_format_screenplay(text)

if text:
    scenes = parse_screenplay(text)
    export_scenes_to_json(scenes)

    st.success("✅ Scene data exported to output/scenes.json")

    st.subheader("🎥 Scene Planning Overview")

    df = pd.DataFrame([{
        "Scene": s["scene_id"],
        "Location": s["location"],
        "Time": s["time"],
        "Mood": s["mood"],
        "Risk": s["risk"],
        "Action Intensity": s["action_intensity"],
        "Camera Angle": s["camera_angle"] or "Auto",
        "Camera Move": s["camera_movement"] or "Auto",
        "Camera Status": "❌ Conflict" if s["camera_conflicts"] else "✅ Consistent"
    } for s in scenes])

    st.dataframe(df, use_container_width=True)

    st.subheader("🎯 Scene Diagnostics")
    sid = st.selectbox("Select Scene", [s["scene_id"] for s in scenes])
    scene = next(s for s in scenes if s["scene_id"] == sid)

    if scene["camera_conflicts"]:
        st.error("Camera conflicts detected:")
        for c in scene["camera_conflicts"]:
            st.write("•", c)
    else:
        st.success("Camera language is consistent with scene intent")
