"""Packs the finished shapes and light into the files the page loads. Run it after the other scripts."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); site = os.path.join(H, "..", "assets")
t = json.load(open(os.path.join(H, "out/toys.json"))); f = json.load(open(os.path.join(H, "out/friends.json")))
open(os.path.join(site, "js/models.js"), "w").write("/* The 3D shapes, saved as numbers. Made by the scripts in artwork-source. You don't need to edit this file. */\nconst MODELS = " + json.dumps(dict(toys=t, **f), separators=(",", ":")) + ";\n")
if os.path.exists(os.path.join(H, "out/light-12.npy")): exec(open(os.path.join(H, "pack_house.py")).read())
