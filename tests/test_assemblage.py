#!/usr/bin/env python3
"""ANIMOT assemblage.py unit tests — pure logic, no network."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from assemblage import licence_ok, plan_assemblage, credit_line, SCENES_EN, SCENES_FR

n = 0
def ok(cond, msg):
    global n
    assert cond, msg
    n += 1

for lic in ["CC0", "Public domain", "CC BY 4.0", "CC BY 2.0", "CC BY 3.0"]:
    ok(licence_ok(lic), f"{lic} allowed")
for lic in ["CC BY-SA 4.0", "CC BY-NC 4.0", "CC BY-ND 4.0", "GFDL 1.2", "", None, "All rights reserved"]:
    ok(not licence_ok(lic), f"{lic} refused")

images = [{"titre": f"img{i}.jpg", "auteur": "Ana", "licence": "CC BY 4.0",
           "page": "https://commons.wikimedia.org/x"} for i in range(12)]
for minutes in (1, 2, 3):
    plan = plan_assemblage(images, minutes)
    ok(sum(p["secondes"] for p in plan) == minutes * 60, f"{minutes} min exact")
    ok([p["ordre"] for p in plan] == list(range(1, 13)), "order kept")
    ok(plan[0]["zoom"] == "avant" and plan[1]["zoom"] == "arriere", "zoom alternates")
    ok(all(p["credit"].count("·") == 3 for p in plan), "credits complete")
ok(sum(p["secondes"] for p in plan_assemblage(images, 9)) == 180, "clamped 3 min")
ok(credit_line(images[0]).startswith("img0.jpg · Ana · CC BY 4.0"), "credit line")
ok(len(SCENES_EN) == len(SCENES_FR) == 12, "12 scenes EN/FR")
ok(all(q and phrase for q, phrase in SCENES_EN + SCENES_FR), "scenes complete")
print("assemblage.py:", n, "verifications OK")
