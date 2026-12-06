# Minimal MCP stdio client for audio-studio-mcp (https://github.com/kanaworksai-hue/audio-studio-mcp).
# Runs a list of tool calls from a JSON file in ONE server session and records results (resumable: finished keys are skipped).
# usage: uv run --with mcp python mcpcall.py jobs.json results.json
import asyncio, json, os, sys, time
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
async def main(jobs_path, out_path):
    jobs = json.load(open(jobs_path))
    env = dict(os.environ)
    params = StdioServerParameters(command="uvx", args=["--python", "3.11", "audio-studio-mcp"], env=env)
    results = json.load(open(out_path)) if os.path.exists(out_path) else {}
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            tools = [t.name for t in (await s.list_tools()).tools]; print("tools:", tools, flush=True)
            for job in jobs:
                key = job["key"]
                if key in results and not job.get("force"): print("skip", key, flush=True); continue
                t0 = time.time()
                try:
                    res = await s.call_tool(job["tool"], job["args"], read_timeout_seconds=None)
                    txt = "\n".join(c.text for c in res.content if getattr(c, "type", "") == "text")
                    sc = getattr(res, "structured_content", None) or getattr(res, "structuredContent", None)
                    results[key] = {"ok": not getattr(res, "is_error", getattr(res, "isError", False)), "text": txt, "structured": sc, "sec": round(time.time() - t0, 1)}
                except Exception as e:
                    results[key] = {"ok": False, "text": repr(e), "sec": round(time.time() - t0, 1)}
                print(key, results[key]["ok"], results[key]["sec"], "s", results[key]["text"][:300].replace("\n", " | "), flush=True)
                json.dump(results, open(out_path, "w"), indent=1, ensure_ascii=False)
asyncio.run(main(sys.argv[1], sys.argv[2]))
