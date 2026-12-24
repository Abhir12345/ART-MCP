import asyncio
import os
from pathlib import Path
from anthropic import AsyncAnthropic
from fastmcp import Client
from dotenv import load_dotenv
load_dotenv()

MODEL = os.getenv("OPENROUTER_MODEL", "nvidia/nemotron-3.5-lightning:free")
SERVER = Path(__file__).with_name("server.py")
SYSTEM = "You create landscape art using the provided tools. Tell the user where the files were saved."

llm = AsyncAnthropic(
    base_url="https://openrouter.ai/api",
    auth_token=os.environ["OPENROUTER_API_KEY"],
)

async def answer(mcp: Client, tools: list, messages: list) -> None:
    """Run the LLM <-> tool loop for one user request."""
    for _ in range(10):
        response = await llm.messages.create(
            model=MODEL, max_tokens=2048, system=SYSTEM,
            tools=tools, messages=messages,
        )
        # Preserve the conversation state. 
        messages.append({"role": "assistant", "content": response.content})

        # Print the LLM response, if it is not tool calls. 
        for block in response.content:
            if block.type == "text":
                print(block.text)

        # Tool calls. 
        calls = [b for b in response.content if b.type == "tool_use"]
        if not calls:
            return

        results = []
        for call in calls:
            print(f"-> {call.name}({call.input})")
            result = await mcp.call_tool(call.name, call.input, raise_on_error=False)
            text = "\n".join(c.text for c in result.content if c.type == "text")
            results.append({
                "type": "tool_result",
                "tool_use_id": call.id,
                "content": text,
                "is_error": result.is_error,
            })
        messages.append({"role": "user", "content": results})

    print("Stopped: too many tool calls.")


async def main():
    async with Client(SERVER) as mcp:
        tools = [
            {"name": t.name, "description": t.description or "", "input_schema": t.input_schema}
            for t in await mcp.list_tools()
        ]
        messages = []
        while True:
            prompt = input("\nYou (or 'quit'): ").strip()
            if prompt.lower() in {"quit", "exit"}:
                break
            if prompt:
                messages.append({"role": "user", "content": prompt})
                await answer(mcp, tools, messages)


if __name__ == "__main__":
    asyncio.run(main())