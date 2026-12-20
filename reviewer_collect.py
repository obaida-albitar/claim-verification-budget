"""Submit one generated stage to a freshly verified, isolated background reviewer."""

import argparse
import asyncio
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import time

from pilot import check_selection, read_json
from reviewer_preflight import MODEL, PROFILE, connect, verify


def now():
    return datetime.now(timezone.utc).isoformat()


def write_artifact(path, content, directory_fd):
    """Replace a preflight snapshot or publish an entire verbatim reply durably."""
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
        temporary = Path(out.name)
        try:
            out.write(content)
            out.flush()
            os.fsync(out.fileno())
            os.replace(temporary, path)
            os.fsync(directory_fd)
        finally:
            temporary.unlink(missing_ok=True)


class Submission:
    def __init__(self, stream, run, stage, prompt, preflight, directory_fd):
        self.stream = stream
        self.response_path = run / f"{stage}-response.txt"
        self.directory_fd = directory_fd
        self.prompt = prompt
        self.preflight = preflight
        self.thread = preflight["thread_id"]
        self.turn = None
        self.ack = False
        self.terminal = None
        self.final_id = None
        self.unphased = {}
        self.user_item = None
        self.usage = None
        self.start = time.monotonic()

    def log(self, event, **fields):
        record = {"time_utc": now(), "event": event, "thread_id": self.thread,
                  "turn_id": self.turn, **fields}
        self.stream.write(json.dumps(record, ensure_ascii=False) + "\n")
        self.stream.flush()
        os.fsync(self.stream.fileno())

    def bind_turn(self, turn_id):
        if not turn_id or (self.turn is not None and turn_id != self.turn):
            raise ValueError("Missing or unexpected turn ID on the reviewer connection")
        self.turn = turn_id

    def save_answer(self, item_id, text):
        data = text.encode("utf-8")
        if self.final_id is not None:
            if self.final_id != item_id or self.response_path.read_bytes() != data:
                raise ValueError("Conflicting final assistant messages")
            return
        write_artifact(self.response_path, data, self.directory_fd)
        self.final_id = item_id
        self.log("first_final_saved", item_id=item_id, sha256=hashlib.sha256(data).hexdigest())

    def inspect_item(self, item, completed):
        kind = item["type"]
        item_id = item["id"]
        if kind == "userMessage":
            content = item["content"]
            if (self.user_item not in (None, item_id) or len(content) != 1
                    or content[0].get("type") != "text" or content[0].get("text") != self.prompt
                    or content[0].get("text_elements")):
                raise ValueError("Reviewer received unexpected user content")
            self.user_item = item_id
        elif kind == "agentMessage":
            if item.get("memoryCitation") or item.get("questions"):
                raise ValueError("Unexpected memory or interactive content in reviewer reply")
            if completed:
                phase = item.get("phase")
                if phase == "final_answer":
                    self.save_answer(item_id, item["text"])
                elif phase is None:
                    self.unphased[item_id] = item["text"]
                elif phase not in ("commentary", "partial_answer"):
                    raise ValueError(f"Unknown assistant message phase: {phase}")
        elif kind != "reasoning":
            raise ValueError(f"Unexpected reviewer item: {kind}")

    def check_settings(self, settings):
        expected = {"cwd": self.preflight["cwd"], "model": MODEL, "effort": "medium",
                    "modelProvider": "openai", "approvalPolicy": "never", "environments": []}
        if (any(settings.get(key) != value for key, value in expected.items())
                or (settings.get("activePermissionProfile") or {}).get("id") != PROFILE):
            raise ValueError("Reviewer settings changed during submission")

    def turn_record(self, turn, completed):
        self.bind_turn(turn["id"])
        for item in turn.get("items", []):
            self.inspect_item(item, completed)
        if completed:
            self.terminal = turn["status"]
            self.log("turn_completed", status=self.terminal, error=turn.get("error"),
                     server_started_at=turn.get("startedAt"), server_completed_at=turn.get("completedAt"),
                     server_duration_ms=turn.get("durationMs"), elapsed_seconds=time.monotonic() - self.start)

    def receive(self, message):
        method = message.get("method")
        if "id" in message:
            if method:
                raise ValueError(f"Unexpected server request: {method}")
            if message["id"] != 6:
                raise ValueError("Unexpected reply to a different request")
            if "error" in message:
                self.log("submission_rejected", error=message["error"])
                raise RuntimeError("App Server rejected turn/start")
            self.turn_record(message["result"]["turn"], False)
            self.ack = True
            self.log("acknowledged")
            return

        params = message.get("params", {})
        if params.get("threadId", self.thread) != self.thread:
            return
        if "turnId" in params:
            self.bind_turn(params["turnId"])
        if method in ("turn/started", "turn/completed"):
            self.turn_record(params["turn"], method == "turn/completed")
            if method == "turn/started":
                self.log("turn_started")
        elif method in ("item/started", "item/completed"):
            self.inspect_item(params["item"], method == "item/completed")
        elif method == "thread/tokenUsage/updated":
            self.usage = params["tokenUsage"]
            self.log("token_usage", usage=self.usage)
        elif method == "error":
            self.log("server_error", error=params["error"], will_retry=params.get("willRetry"))
        elif method == "thread/settings/updated":
            self.check_settings(params["threadSettings"])
        elif method == "model/rerouted":
            self.log("model_rerouted", from_model=params["fromModel"], to_model=params["toModel"])
            raise ValueError("Reviewer model was rerouted")
        elif method and method.startswith(("hook/", "turn/diff/", "turn/plan/", "item/command",
                                           "item/fileChange/", "item/mcpTool", "item/autoApproval",
                                           "thread/attachment/", "thread/environment/connected",
                                           "thread/compacted", "thread/realtime/")):
            raise ValueError(f"Unexpected reviewer activity: {method}")

    async def submit(self, server):
        await server.send({"id": 6, "method": "turn/start",
                           "params": {"threadId": self.thread,
                                      "input": [{"type": "text", "text": self.prompt}]}})
        self.log("sent")
        # Process notifications even when they precede the turn/start acknowledgement.
        while not (self.ack and self.terminal):
            self.receive(await server.receive())
        # Some server versions deliver final items or usage after turn/completed.
        # Drain those events; a clean terminal notification alone cannot create a reply.
        while True:
            try:
                message = await asyncio.wait_for(server.receive(), 2)
            except (asyncio.TimeoutError, EOFError):
                break
            self.receive(message)
        if self.final_id is None and len(self.unphased) == 1:
            self.save_answer(*next(iter(self.unphased.items())))
        if self.terminal != "completed" or self.final_id is None:
            raise RuntimeError(f"Turn ended {self.terminal} with final item {self.final_id}")
        self.log("collected", usage=self.usage, final_item_id=self.final_id)


async def collect(run, stage, room, runtime):
    trial = read_json(run / "trial.json")
    if run.is_relative_to(room) or room.is_relative_to(run) or run.name != trial["run_id"]:
        raise ValueError("Review room must be separate from the identified trial directory")
    if trial["model"] != MODEL:
        raise ValueError("Trial and reviewer model differ")
    directory_fd = os.open(run, os.O_RDONLY | os.O_DIRECTORY)
    try:
        # The directory lock guards the preflight snapshot and existing reply checks.
        # Exclusive journal creation independently prevents every post-submission resend.
        fcntl.flock(directory_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        journal = run / f"{stage}-events.jsonl"
        if journal.exists() or (run / f"{stage}-response.txt").exists():
            raise ValueError("Stage already has a submission journal or raw reply; reconcile it")
        if (run / "score.json").exists() or (stage == "selection" and (run / "selection.json").exists()):
            raise ValueError("Trial already advanced beyond this stage")
        prompt_bytes = (run / f"{stage}-prompt.txt").read_bytes()
        prompt = prompt_bytes.decode("utf-8")
        selected = []
        if stage == "verdict":
            ids = check_selection(read_json(run / "selection.json"), trial.get("budget", 2))
            selected = [claim for claim in trial["order"] if claim in ids]
        snapshot = run / f"{stage}-preflight.json"
        async with connect(runtime, room) as server:
            try:
                result = await asyncio.wait_for(verify(server, room), 45)
            except Exception as exc:
                evidence = {"checked_at": now(), "turns_started": 0, "error": repr(exc)}
                write_artifact(snapshot, json.dumps(evidence, indent=2).encode(), directory_fd)
                raise
            result["checked_at"] = now()
            write_artifact(snapshot, (json.dumps(result, indent=2) + "\n").encode(), directory_fd)
            if not all(result["checks"].values()):
                raise ValueError("Preflight failed; see stage preflight snapshot")
            with open(journal, "x", encoding="utf-8", opener=lambda path, flags: os.open(path, flags, 0o600)) as stream:
                attempt = Submission(stream, run, stage, prompt, result, directory_fd)
                attempt.log("submission_intent", run_id=run.name, stage=stage, request_id=6,
                            model=result["model"], effort=result["reasoning_effort"],
                            receipt_ids_sent=selected, prompt_sha256=hashlib.sha256(prompt_bytes).hexdigest())
                os.fsync(directory_fd)
                try:
                    await asyncio.wait_for(attempt.submit(server), 600)
                except BaseException as exc:
                    attempt.log("collection_error", error=repr(exc), turn_status=attempt.terminal,
                                elapsed_seconds=time.monotonic() - attempt.start)
                    raise
    finally:
        os.close(directory_fd)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("stage", choices=("selection", "verdict"))
    parser.add_argument("--room", type=Path, required=True)
    parser.add_argument("--runtime", default="codex")
    args = parser.parse_args()
    try:
        asyncio.run(collect(args.run.resolve(), args.stage, args.room.resolve(), args.runtime))
    except (OSError, RuntimeError, ValueError, KeyError, EOFError, asyncio.TimeoutError) as exc:
        sys.exit(f"Collection stopped: {exc}")
    print(args.run / f"{args.stage}-response.txt")
