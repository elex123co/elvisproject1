"""Embed outputs/model_output.json and the dataset CSV into ui/ui_template.html -> ui/index.html"""
import json, sys
csv = sys.argv[1] if len(sys.argv) > 1 else "data/curated/plga_real_robles2018.csv"
d = json.load(open("outputs/model_output.json")); c = open(csv).read()
t = open("ui/ui_template.html").read().replace("__DATA__", json.dumps(d)).replace("__CSV__", json.dumps(c))
open("ui/index.html", "w").write(t)
print("Wrote ui/index.html", len(t), "bytes")
