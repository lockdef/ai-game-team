# Drives kritapilot's own MCP tool functions in-process (same code the MCP server exposes),
# because the stdio transport stalled on write tools in this headless setup.
import asyncio, base64, json, os
KT=os.environ.get("KT", "/workspace/krita-tools")
os.environ.update(KRITAPILOT_HOME=KT+"/kphome", KRITAPILOT_WORKSPACE=KT+"/ws")
from kritapilot import server as S
class KP:
    async def __aenter__(self): return self
    async def __aexit__(self,*a): pass
    async def t(self,_tool,/,**args):
        r=await S.TOOLS[_tool](**args)
        if hasattr(r,"data") and isinstance(getattr(r,"data"),(bytes,bytearray)): return bytes(r.data)
        if isinstance(r,list):
            for x in r:
                if hasattr(x,"data") and isinstance(x.data,(bytes,bytearray)): return bytes(x.data)
        return r
