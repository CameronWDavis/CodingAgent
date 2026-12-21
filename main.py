import argparse
import os
import sys

from dotenv import load_dotenv
from openai import OpenAI

from call_function import available_functions, call_function
from prompts import system_prompt


MAX_ITERATIONS = 20


def main():
    parser = argparse.ArgumentParser(description="AI coding agent")
    parser.add_argument("prompt", help="The prompt to send to the agent")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    load_dotenv()
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("OPENROUTER_API_KEY not found in .env")

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": args.prompt},
    ]

    if args.verbose:
        print(f"User prompt: {args.prompt}")

    for _ in range(MAX_ITERATIONS):
        response = client.chat.completions.create(
            model="openrouter/free",
            messages=messages,
            tools=available_functions,
        )

        if args.verbose and response.usage:
            print(f"Prompt tokens: {response.usage.prompt_tokens}")
            print(f"Response tokens: {response.usage.completion_tokens}")

        # Remember what the model said
        message = response.choices[0].message
        messages.append(message)

        # No function calls means this is the final answer
        if not message.tool_calls:
            print("Final response:")
            print(message.content)
            return

        # Run each function and give the model its result
        for tool_call in message.tool_calls:
            result_message = call_function(tool_call, args.verbose)
            if not result_message["content"]:
                raise RuntimeError(f"Empty result from {tool_call.function.name}")
            if args.verbose:
                print(f"-> {result_message['content']}")
            messages.append(result_message)

    print(f"Error: no final response after {MAX_ITERATIONS} iterations")
    sys.exit(1)


if __name__ == "__main__":
    main()