"""Verify a fresh background reviewer without sending a model prompt."""

import argparse
import asyncio
from contextlib import asynccontextmanager
import json
from pathlib import Path


MODEL = "gpt-6.2-sol"
PROFILE = "pilot-review"


def reviewer_settings(room):
    """Use the same thread settings for preflight, selection and verdict."""
    return {
        "cwd": str(room),
        "runtimeWorkspaceRoots": [str(room)],
        "model": MODEL,
        "allowProviderModelFallback": False,
        "config": {"model_reasoning_effort": "medium"},
        "permissions": PROFILE,
        "approvalPolicy": "never",
        "ephemeral": True,
        "environments": [],
        "dynamicTools": [],
        "selectedCapabilityRoots": [],
    }


class AppServer:
    def __init__(self, process):
        self.process = process

    async def send(self, message):
        self.process.stdin.write((json.dumps(message) + "\n").encode())
        await self.process.stdin.drain()

    async def receive(self):
        line = await self.process.stdout.readline()
        if not line:
            raise EOFError("App Server connection closed")
        return json.loads(line)

    async def request(self, number, method, params):
        await self.send({"id": number, "method": method, "params": params})
        while True:
            message = await self.receive()
            if "id" in message and "method" in message:
                raise RuntimeError(f"Unexpected server request: {message['method']}")
            if message.get("id") == number:
                if "error" in message:
                    raise RuntimeError(f"{method}: {message['error']['message']}")
                return message["result"]
            if message.get("method", "").startswith(("turn/", "item/", "hook/", "model/rerouted")):
                raise RuntimeError(f"Unexpected activity before submission: {message['method']}")


@asynccontextmanager
async def connect(runtime, room):
    process = await asyncio.create_subprocess_exec(
        runtime, "app-server", "--strict-config", "--stdio", cwd=room,
        stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
        limit=4 * 1024 * 1024,
    )
    try:
        yield AppServer(process)
    finally:
        if process.returncode is None:
            try:
                process.kill()
            except ProcessLookupError:
                pass
        await process.wait()


async def verify(server, room):
    await server.request(1, "initialize", {
        "clientInfo": {"name": "reviewer_preflight", "version": "1"},
        "capabilities": {"experimentalApi": True},
    })
    await server.send({"method": "initialized", "params": {}})
    config = (await server.request(2, "config/read", {"cwd": str(room)}))["config"]
    session = await server.request(3, "thread/start", reviewer_settings(room))
    thread = session["thread"]
    servers = await server.request(4, "mcpServerStatus/list", {"threadId": thread["id"]})
    catalog = await server.request(5, "model/list", {"limit": 100})
    model = next((entry for entry in catalog["data"] if entry["model"] == MODEL), {})
    efforts = [option["reasoningEffort"] for option in model.get("supportedReasoningEfforts", [])]
    flags = config.get("features", {})
    checks = {
        "model": session["model"] == MODEL and session["modelProvider"] == "openai",
        "effort": session["reasoningEffort"] == "medium",
        "listed_model_and_effort": bool(model.get("displayName")) and "medium" in efforts,
        "room_only": (session["cwd"] == str(room)
                      and set(session["runtimeWorkspaceRoots"]).issubset({str(room)})),
        "profile": (session.get("activePermissionProfile") or {}).get("id") == PROFILE,
        "approvals_off": session["approvalPolicy"] == "never",
        "fresh": (thread["ephemeral"] and thread["id"] == thread["sessionId"]
                  and thread["forkedFromId"] is None and thread["parentThreadId"] is None
                  and thread["turns"] == [] and thread["preview"] == ""),
        "no_environment": thread.get("environments") == [],
        "memory_off": (flags.get("memories") is False
                       and all(config.get("memories", {}).get(key) is False
                               for key in ("use_memories", "generate_memories"))),
        "external_tools_off": (config.get("web_search") == "disabled"
                               and config.get("agents", {}).get("enabled") is False
                               and all(flags.get(key) is False for key in (
                                   "apps", "plugins", "computer_use", "browser_use",
                                   "browser_use_external", "browser_use_full_cdp_access",
                                   "view_image", "shell_tool", "multi_agent_v2"))),
        "no_active_mcp": (servers["nextCursor"] is None and all(
            s.get("runtimeStatus") == "disabled" and not s["tools"]
            and not s["resources"] and not s["resourceTemplates"] for s in servers["data"])),
        "no_custom_instructions": (session["instructionSources"] == []
                                   and not config.get("developer_instructions")
                                   and not config.get("instructions")),
    }
    return {
        "thread_id": thread["id"], "instruction_sources": session["instructionSources"],
        "runtime_version": thread["cliVersion"], "provider": session["modelProvider"],
        "model": session["model"], "reasoning_effort": session["reasoningEffort"],
        "catalog_display_name": model.get("displayName"), "catalog_efforts": efforts,
        "permission_profile": session["activePermissionProfile"],
        "cwd": session["cwd"], "workspace_roots": session["runtimeWorkspaceRoots"],
        "mcp_inventory": [
            {"name": s["name"], "state": s.get("runtimeStatus"), "tools": len(s["tools"]),
             "resources": len(s["resources"]), "templates": len(s["resourceTemplates"])}
            for s in servers["data"]
        ],
        "checks": checks,
        "turns_started": 0,
    }


async def preflight(runtime, room):
    async with connect(runtime, room) as server:
        return await verify(server, room)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--room", type=Path, required=True)
    parser.add_argument("--runtime", default="codex", help="Bundled Codex executable")
    args = parser.parse_args()
    result = asyncio.run(asyncio.wait_for(preflight(args.runtime, args.room.resolve()), 45))
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if all(result["checks"].values()) else 1)
