import json

with open("sora_tool/output/sora_tool.log", "r", encoding="utf-8") as f:
    text = f.read()
    if "{'debugDump':" in text:
        idx = text.rfind("{'debugDump':")
        print(text[idx:idx+2000])

