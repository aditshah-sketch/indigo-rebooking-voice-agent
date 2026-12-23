#!/usr/bin/env python3
"""Create or update the Bolna agent from agent/ and tools/. Secrets come from .env."""
import json, pathlib, urllib.request, urllib.error
root = pathlib.Path(__file__).resolve().parent.parent
env = {k: v.strip() for k, v in (l.split("=", 1) for l in (root / ".env").read_text().splitlines()
       if "=" in l and not l.startswith("#"))}
cfg = json.loads((root / "agent/config.json").read_text())
prompts = {l: (root / f"agent/prompt.{l}.md").read_text() for l in ("en", "hi")}

tools, params = [], {}
for f in sorted((root / "tools").glob("*.json")):
    t = json.loads(f.read_text().replace("${MESA_API_KEY}", env["MESA_API_KEY"]))
    v = t.pop("value")
    tools.append(t)
    params[t["name"]] = v
number = env.get("TRANSFER_PHONE_NUMBER")
if number:
    tools.append({"name": "transfer_call", "key": "transfer_call",
        "description": "Use this to hand the call to a human: the passenger insists on a person, verification failed twice, or an emergency.",
        "parameters": {"type": "object", "properties": {"call_sid": {"type": "string", "description": "unique call id"}}, "required": ["call_sid"]}})
    params["transfer_call"] = {"method": "POST", "url": None, "api_token": None,
        "param": json.dumps({"call_transfer_number": number, "call_sid": "%(call_sid)s"})}

def voice(lang, v):
    return {"provider": "sarvam", "stream": True, "buffer_size": 100,
            "provider_config": {**v, "language": lang + "-IN"},
            "fallbacks": [{"provider": "elevenlabs", "provider_config": cfg["fallback_voice"]}]}
def ears(lang):
    return {"provider": "deepgram", "model": "nova-3", "language": lang, "stream": True,
            "encoding": "linear16", "sampling_rate": 16000, "endpointing": 250, "keywords": cfg["keywords"],
            "fallbacks": [{"provider": "sarvam", "model": "saaras:v3"}]}

tools_config = {
    "input": {"provider": "vobiz", "format": "wav"}, "output": {"provider": "vobiz", "format": "wav"},
    "llm_agent": {"agent_type": "simple_llm_agent", "agent_flow_type": "streaming",
                  "llm_config": {**cfg["llm"], "agent_flow_type": "streaming", "request_json": False}},
    "transcriber": ears("en"), "synthesizer": voice("en", cfg["voice"]),
    "api_tools": {"tools": tools, "tools_params": params},
    "multilingual_config": {"enabled": True, "active_language": "en",
        "language_switch_trigger": "requested_or_auto_detected",
        "languages": {l: {"transcriber": ears(l), "synthesizer": voice(l, cfg["voice"]),
                          "system_prompt": prompts[l], "welcome_message": cfg["welcome_" + l],
                          "handoff_message": {"en": "Sure, let us continue in English.", "hi": "ठीक है, हिंदी में बात करते हैं।"}[l]}
                      for l in ("en", "hi")}},
}
body = {"agent_config": {"agent_name": cfg["agent_name"], "agent_welcome_message": cfg["welcome_en"],
    "tasks": [{"task_type": "conversation", "tools_config": tools_config,
        "toolchain": {"execution": "parallel", "pipelines": [["transcriber", "llm", "synthesizer"]]},
        "task_config": {"call_terminate": 420, "hangup_after_silence": 20, "number_of_words_for_interruption": 2,
                        "check_if_user_online": True, "trigger_user_online_message_after": 9}}]},
    "agent_prompts": {"task_1": {"system_prompt": prompts["en"]}}}

idfile = root / "agent/agent_id.txt"
agent_id = idfile.read_text().strip() if idfile.exists() else ""
req = urllib.request.Request("https://api.bolna.ai/v2/agent" + ("/" + agent_id if agent_id else ""),
    data=json.dumps(body).encode(), method="PUT" if agent_id else "POST",
    headers={"Authorization": "Bearer " + env["BOLNA_API_KEY"], "Content-Type": "application/json", "User-Agent": "agent-setup/1.0"})
try:
    with urllib.request.urlopen(req, timeout=60) as r:
        out = json.load(r)
except urllib.error.HTTPError as e:
    raise SystemExit(f"HTTP {e.code}: {e.read().decode()[:1500]}")
if not agent_id:
    idfile.write_text(out["agent_id"])
print(out.get("status"), "agent", agent_id or out["agent_id"], "| transfer tool:", "on" if number else "OFF (no number in .env)")
