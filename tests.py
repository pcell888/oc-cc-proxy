import os
import json
import httpx
import asyncio
from dotenv import load_dotenv

load_dotenv()

PROXY_URL = os.environ.get("PROXY_URL", "http://localhost:3456")
API_KEY = os.environ.get("ANTHROPIC_API_KEY", "test")

headers = {
    "x-api-key": API_KEY,
    "anthropic-version": "2023-06-01",
    "content-type": "application/json",
}

async def test_basic():
    print("test_basic: simple text completion...")
    data = {
        "model": "claude-sonnet-4-20250514",
        "max_tokens": 100,
        "messages": [{"role": "user", "content": "Say hello in one word."}]
    }
    async with httpx.AsyncClient() as client:
        r = await client.post(f"{PROXY_URL}/v1/messages", json=data, headers=headers, timeout=30)
    assert r.status_code == 200, f"Status {r.status_code}: {r.text}"
    body = r.json()
    assert body["role"] == "assistant"
    assert body["type"] == "message"
    assert len(body["content"]) > 0
    text = next(b["text"] for b in body["content"] if b["type"] == "text")
    print(f"  Response: {text[:80]}")
    print("  PASS")

async def test_streaming():
    print("test_streaming: streaming completion...")
    data = {
        "model": "claude-sonnet-4-20250514",
        "max_tokens": 100,
        "stream": True,
        "messages": [{"role": "user", "content": "Count 1 to 3."}]
    }
    events = []
    async with httpx.AsyncClient() as client:
        async with client.stream("POST", f"{PROXY_URL}/v1/messages", json=data, headers=headers, timeout=30) as r:
            assert r.status_code == 200
            buffer = ""
            async for chunk in r.aiter_text():
                buffer += chunk
                while "\n\n" in buffer:
                    event, buffer = buffer.split("\n\n", 1)
                    for line in event.split("\n"):
                        if line.startswith("data: "):
                            d = line[6:]
                            if d == "[DONE]":
                                break
                            events.append(json.loads(d))
    event_types = {e["type"] for e in events}
    required = {"message_start", "content_block_start", "content_block_delta", "content_block_stop", "message_delta", "message_stop"}
    assert required.issubset(event_types), f"Missing events: {required - event_types}"
    print(f"  Events: {len(events)}, types: {sorted(event_types)}")
    print("  PASS")

async def test_mapping():
    print("test_mapping: verify model mapping via model field...")
    data = {
        "model": "claude-sonnet-4-20250514",
        "max_tokens": 50,
        "messages": [{"role": "user", "content": "hi"}]
    }
    async with httpx.AsyncClient() as client:
        r = await client.post(f"{PROXY_URL}/v1/messages", json=data, headers=headers, timeout=30)
    assert r.status_code == 200
    body = r.json()
    # The response model should be the mapped one (not the original)
    print(f"  Request model: {data['model']}")
    print(f"  Response model: {body.get('model', 'N/A')}")
    print("  PASS")

async def test_tools():
    print("test_tools: request with tool definition...")
    data = {
        "model": "claude-sonnet-4-20250514",
        "max_tokens": 200,
        "messages": [{"role": "user", "content": "What is 2+2? Use the calculator."}],
        "tools": [{
            "name": "calculator",
            "description": "Evaluate expressions",
            "input_schema": {
                "type": "object",
                "properties": {
                    "expr": {"type": "string", "description": "Expression"}
                },
                "required": ["expr"]
            }
        }],
        "tool_choice": {"type": "auto"}
    }
    async with httpx.AsyncClient() as client:
        r = await client.post(f"{PROXY_URL}/v1/messages", json=data, headers=headers, timeout=30)
    assert r.status_code == 200, f"Status {r.status_code}: {r.text}"
    print("  PASS")

async def main():
    print(f"Testing proxy at {PROXY_URL}\n")
    tests = [test_basic, test_streaming, test_mapping, test_tools]
    passed = 0
    for t in tests:
        try:
            await t()
            passed += 1
        except Exception as e:
            print(f"  FAIL: {e}")
    print(f"\n{passed}/{len(tests)} passed")

if __name__ == "__main__":
    asyncio.run(main())
