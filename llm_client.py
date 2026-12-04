"""Unified async LLM client supporting Ollama, OpenAI-compatible servers, and Demo Mode."""

import json
import time
from typing import Any, AsyncGenerator, Dict, List, Optional
import httpx

from config import DEFAULT_OLLAMA_URL, DEFAULT_OPENAI_COMPAT_URL
from skills import execute_tool, get_tools_for_skills


async def check_ollama_status(base_url: str = DEFAULT_OLLAMA_URL) -> Dict[str, Any]:
    """Check if Ollama is running and list pulled models."""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(f"{base_url.rstrip('/')}/api/tags")
            resp.raise_for_status()
            data = resp.json()
            models = []
            models_info = []
            for m in data.get("models", []):
                name = m.get("name")
                if name:
                    models.append(name)
                    size_bytes = m.get("size") or 0
                    models_info.append({
                        "name": name,
                        "size_gb": round(size_bytes / (1024 ** 3), 2) if size_bytes else None,
                    })
            return {"running": True, "backend": "ollama", "url": base_url, "models": models, "models_info": models_info}
    except Exception as exc:
        return {"running": False, "backend": "ollama", "url": base_url, "models": [], "models_info": [], "error": str(exc)}


async def check_openai_compat_status(base_url: str = DEFAULT_OPENAI_COMPAT_URL) -> Dict[str, Any]:
    """Check if an OpenAI-compatible server (LM Studio, llama-server, vLLM) is running."""
    try:
        async with httpx.AsyncClient(timeout=2.5) as client:
            resp = await client.get(f"{base_url.rstrip('/')}/models")
            resp.raise_for_status()
            data = resp.json()
            models = [m.get("id") for m in data.get("data", []) if m.get("id")]
            return {"running": True, "backend": "openai_compat", "url": base_url, "models": models}
    except Exception as exc:
        return {"running": False, "backend": "openai_compat", "url": base_url, "models": [], "error": str(exc)}


async def _run_demo_stream(
    messages: List[Dict[str, Any]],
    enabled_skills: List[str],
) -> AsyncGenerator[Dict[str, Any], None]:
    """Interactive Demo Mode when no local model server is running yet."""
    import asyncio

    user_msg = ""
    for m in reversed(messages):
        if m.get("role") == "user":
            user_msg = m.get("content", "")
            break

    start = time.perf_counter()
    await asyncio.sleep(0.12)
    ttft_ms = round((time.perf_counter() - start) * 1000, 1)

    lower = user_msg.lower()
    if "telemetry" in enabled_skills and any(k in lower for k in ["gpu", "vram", "spec", "laptop", "hardware", "ram"]):
        call_id = "demo_call_1"
        yield {
            "type": "tool_call",
            "name": "get_gpu_vram_status",
            "arguments": {},
            "id": call_id,
        }
        result = execute_tool("get_gpu_vram_status", {})
        yield {"type": "tool_result", "name": "get_gpu_vram_status", "result": result, "id": call_id}
        reply = (
            "### Demo Mode (No Local LLM Server Connected Yet)\n\n"
            "I just ran the **live `get_gpu_vram_status` skill** on your machine! "
            "Check the tool output card above for your exact RTX 3060 6 GB VRAM & 64 GB RAM numbers.\n\n"
            "**Next step to run real local models at 30–60+ tok/s:**\n"
            "```powershell\nwinget install Ollama.Ollama\nollama pull qwen3:8b\n```\n"
            "Then switch the backend dropdown from **Demo Mode** to **Ollama**."
        )
    elif "sandbox" in enabled_skills and any(k in lower for k in ["python", "code", "fib", "test", "calc", "run"]):
        snippet = "primes = [n for n in range(2, 50) if all(n % d != 0 for d in range(2, int(n**0.5)+1))]\nprint('Primes < 50:', primes)"
        call_id = "demo_call_2"
        yield {
            "type": "tool_call",
            "name": "run_python_snippet",
            "arguments": {"code": snippet},
            "id": call_id,
        }
        result = execute_tool("run_python_snippet", {"code": snippet})
        yield {"type": "tool_result", "name": "run_python_snippet", "result": result, "id": call_id}
        reply = (
            "### Demo Mode — Live Python Skill Executed!\n\n"
            "Even without a local LLM server running yet, the **Python Code Runner** skill executed real Python 3.10 code in a sandboxed subprocess.\n\n"
            "Install Ollama (`winget install Ollama.Ollama`) and pull `qwen3:8b`, `gemma3:4b`, or `phi4-mini` to let the local model write and run its own code!"
        )
    else:
        reply = (
            "### SAIL Local AI Lab — Demo Mode\n\n"
            "No local inference server (Ollama or LM Studio) was detected on `localhost`, so I'm running in **Demo Mode**.\n\n"
            "Try asking me:\n"
            "- *\"Check my GPU VRAM and laptop hardware\"* (triggers live `nvidia-smi` skill)\n"
            "- *\"Run a Python code test\"* (triggers live Python sandbox skill)\n\n"
            "To enable real 30–60+ tok/s local inference on your **RTX 3060 6 GB**:\n"
            "1. Install Ollama: `winget install Ollama.Ollama`\n"
            "2. Pull a 6 GB-friendly model: `ollama pull qwen3:8b` or `ollama pull gemma3:4b` or `ollama pull phi4-mini`\n"
            "3. Select **Ollama** in the top bar!"
        )

    words = reply.split(" ")
    token_count = 0
    for i, w in enumerate(words):
        chunk = w + (" " if i < len(words) - 1 else "")
        token_count += 1
        yield {"type": "token", "content": chunk}
        await asyncio.sleep(0.015)

    elapsed = max(time.perf_counter() - start, 0.001)
    yield {
        "type": "metrics",
        "ttft_ms": ttft_ms,
        "tokens": token_count,
        "elapsed_s": round(elapsed, 2),
        "tok_s": round(token_count / elapsed, 1),
        "backend": "demo",
    }


async def stream_chat(
    backend: str,
    model: str,
    messages: List[Dict[str, Any]],
    enabled_skills: List[str],
    base_url: Optional[str] = None,
    temperature: float = 0.6,
    max_tool_rounds: int = 4,
    think: bool = True,
) -> AsyncGenerator[Dict[str, Any], None]:
    """Stream chat responses and automatically execute skill tool calls."""
    if backend == "demo":
        async for ev in _run_demo_stream(messages, enabled_skills):
            yield ev
        return

    tools = get_tools_for_skills(enabled_skills)
    convo = list(messages)

    if backend == "ollama":
        url = (base_url or DEFAULT_OLLAMA_URL).rstrip("/") + "/api/chat"
        async for ev in _stream_ollama_loop(url, model, convo, tools, temperature, max_tool_rounds, think=think):
            yield ev
    elif backend == "openai_compat":
        url = (base_url or DEFAULT_OPENAI_COMPAT_URL).rstrip("/") + "/chat/completions"
        async for ev in _stream_openai_loop(url, model, convo, tools, temperature, max_tool_rounds):
            yield ev
    else:
        yield {"type": "error", "error": f"Unknown backend: {backend}"}


async def _stream_ollama_loop(
    url: str,
    model: str,
    convo: List[Dict[str, Any]],
    tools: List[Dict[str, Any]],
    temperature: float,
    max_rounds: int,
    think: bool = True,
) -> AsyncGenerator[Dict[str, Any], None]:
    overall_start = time.perf_counter()
    first_token_time: Optional[float] = None
    total_tokens = 0
    eval_tok_s: Optional[float] = None

    async with httpx.AsyncClient(timeout=httpx.Timeout(None, connect=10.0)) as client:
        for _ in range(max_rounds):
            payload: Dict[str, Any] = {
                "model": model,
                "messages": convo,
                "stream": True,
                "options": {"temperature": temperature},
            }
            if not think:
                payload["think"] = False
            if tools:
                payload["tools"] = tools

            assistant_text = ""
            pending_tool_calls: List[Dict[str, Any]] = []

            try:
                async with client.stream("POST", url, json=payload) as resp:
                    if resp.status_code == 400 and "tools" in payload:
                        body_bytes = await resp.aread()
                        body_text = body_bytes.decode(errors="replace")
                        if "does not support tools" in body_text.lower():
                            payload.pop("tools", None)
                            tools = []
                            async with client.stream("POST", url, json=payload) as retry_resp:
                                if retry_resp.status_code >= 400:
                                    rbody = await retry_resp.aread()
                                    yield {"type": "error", "error": f"Ollama HTTP {retry_resp.status_code}: {rbody.decode(errors='replace')}"}
                                    return
                                async for line in retry_resp.aiter_lines():
                                    if not line.strip():
                                        continue
                                    data = json.loads(line)
                                    msg = data.get("message", {})
                                    if msg.get("thinking"):
                                        if first_token_time is None:
                                            first_token_time = time.perf_counter()
                                        yield {"type": "thinking", "content": msg["thinking"]}
                                    if msg.get("content"):
                                        if first_token_time is None:
                                            first_token_time = time.perf_counter()
                                        assistant_text += msg["content"]
                                        total_tokens += 1
                                        yield {"type": "token", "content": msg["content"]}
                                    if data.get("done"):
                                        eval_count = data.get("eval_count")
                                        eval_dur = data.get("eval_duration")
                                        if eval_count and eval_dur:
                                            total_tokens = eval_count
                                            eval_tok_s = round(eval_count / (eval_dur / 1e9), 1)
                            break
                        yield {"type": "error", "error": f"Ollama HTTP 400: {body_text}"}
                        return

                    if resp.status_code >= 400:
                        body = await resp.aread()
                        yield {"type": "error", "error": f"Ollama HTTP {resp.status_code}: {body.decode(errors='replace')}"}
                        return

                    async for line in resp.aiter_lines():
                        if not line.strip():
                            continue
                        data = json.loads(line)
                        msg = data.get("message", {})

                        if msg.get("thinking"):
                            if first_token_time is None:
                                first_token_time = time.perf_counter()
                            yield {"type": "thinking", "content": msg["thinking"]}

                        if msg.get("content"):
                            if first_token_time is None:
                                first_token_time = time.perf_counter()
                            assistant_text += msg["content"]
                            total_tokens += 1
                            yield {"type": "token", "content": msg["content"]}

                        if msg.get("tool_calls"):
                            pending_tool_calls.extend(msg["tool_calls"])

                        if data.get("done"):
                            eval_count = data.get("eval_count")
                            eval_dur = data.get("eval_duration")  # nanoseconds
                            if eval_count and eval_dur:
                                total_tokens = eval_count
                                eval_tok_s = round(eval_count / (eval_dur / 1e9), 1)
            except httpx.ConnectError:
                yield {"type": "error", "error": "Cannot connect to Ollama at 127.0.0.1:11434. Is Ollama running?"}
                return
            except Exception as exc:
                yield {"type": "error", "error": f"Ollama stream interrupted: {exc}"}
                return

            if not pending_tool_calls:
                break

            convo.append(
                {
                    "role": "assistant",
                    "content": assistant_text,
                    "tool_calls": pending_tool_calls,
                }
            )

            for idx, tc in enumerate(pending_tool_calls):
                fn = tc.get("function", {})
                name = fn.get("name", "")
                args = fn.get("arguments", {})
                call_id = tc.get("id") or f"call_{idx}"
                yield {"type": "tool_call", "name": name, "arguments": args, "id": call_id}
                result = execute_tool(name, args)
                yield {"type": "tool_result", "name": name, "result": result, "id": call_id}
                convo.append({"role": "tool", "content": result})

    elapsed = max(time.perf_counter() - overall_start, 0.001)
    ttft_ms = round(((first_token_time or time.perf_counter()) - overall_start) * 1000, 1)
    yield {
        "type": "metrics",
        "ttft_ms": ttft_ms,
        "tokens": total_tokens,
        "elapsed_s": round(elapsed, 2),
        "tok_s": eval_tok_s if eval_tok_s is not None else round(total_tokens / elapsed, 1),
        "backend": "ollama",
    }


async def _stream_openai_loop(
    url: str,
    model: str,
    convo: List[Dict[str, Any]],
    tools: List[Dict[str, Any]],
    temperature: float,
    max_rounds: int,
) -> AsyncGenerator[Dict[str, Any], None]:
    overall_start = time.perf_counter()
    first_token_time: Optional[float] = None
    total_tokens = 0

    async with httpx.AsyncClient(timeout=httpx.Timeout(None, connect=10.0)) as client:
        for _ in range(max_rounds):
            payload: Dict[str, Any] = {
                "model": model,
                "messages": convo,
                "stream": True,
                "temperature": temperature,
            }
            if tools:
                payload["tools"] = tools

            assistant_text = ""
            tool_acc: Dict[int, Dict[str, Any]] = {}

            try:
                async with client.stream("POST", url, json=payload) as resp:
                    if resp.status_code >= 400:
                        body = await resp.aread()
                        yield {"type": "error", "error": f"Server HTTP {resp.status_code}: {body.decode(errors='replace')}"}
                        return

                    async for line in resp.aiter_lines():
                        if not line.startswith("data: "):
                            continue
                        raw = line[6:].strip()
                        if raw == "[DONE]":
                            break
                        data = json.loads(raw)
                        choices = data.get("choices", [])
                        if not choices:
                            continue
                        delta = choices[0].get("delta", {})
                        if delta.get("content"):
                            if first_token_time is None:
                                first_token_time = time.perf_counter()
                            assistant_text += delta["content"]
                            total_tokens += 1
                            yield {"type": "token", "content": delta["content"]}

                        for tc in delta.get("tool_calls", []):
                            idx = tc.get("index", 0)
                            entry = tool_acc.setdefault(
                                idx,
                                {"id": tc.get("id") or f"call_{idx}", "type": "function", "function": {"name": "", "arguments": ""}},
                            )
                            if tc.get("id"):
                                entry["id"] = tc["id"]
                            fn = tc.get("function", {})
                            if fn.get("name"):
                                entry["function"]["name"] += fn["name"]
                            if fn.get("arguments"):
                                entry["function"]["arguments"] += fn["arguments"]
            except httpx.ConnectError:
                yield {"type": "error", "error": f"Cannot connect to OpenAI-compatible server at {url}."}
                return
            except Exception as exc:
                yield {"type": "error", "error": f"Stream interrupted: {exc}"}
                return

            if not tool_acc:
                break

            tool_calls = [tool_acc[k] for k in sorted(tool_acc)]
            convo.append({"role": "assistant", "content": assistant_text or None, "tool_calls": tool_calls})
            for tc in tool_calls:
                name = tc["function"]["name"]
                args = tc["function"]["arguments"]
                call_id = tc["id"]
                yield {"type": "tool_call", "name": name, "arguments": args, "id": call_id}
                result = execute_tool(name, args)
                yield {"type": "tool_result", "name": name, "result": result, "id": call_id}
                convo.append({"role": "tool", "tool_call_id": call_id, "content": result})

    elapsed = max(time.perf_counter() - overall_start, 0.001)
    ttft_ms = round(((first_token_time or time.perf_counter()) - overall_start) * 1000, 1)
    yield {
        "type": "metrics",
        "ttft_ms": ttft_ms,
        "tokens": total_tokens,
        "elapsed_s": round(elapsed, 2),
        "tok_s": round(total_tokens / elapsed, 1),
        "backend": "openai_compat",
    }
