import argparse
import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types

from call_function import available_functions, call_function
from functions.prompts import system_prompt


def main() -> None:
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    # Now we can access `args.user_prompt`
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("no API KEY found")

    client = genai.Client(api_key=api_key)
    messages: list[types.Content] = [
        types.Content(role="user", parts=[types.Part(text=args.user_prompt)])
    ]
    if args.verbose:
        print(f"User prompt: {args.user_prompt}\n")
    iterations = 20
    for call in range(iterations):
        result = generate_content(client, messages, args.verbose)
        if result:
            break
        if call == iterations - 1:
            sys.exit(1)


def generate_content(
    client: genai.Client, messages: list[types.Content], verbose: bool
) -> None:
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt
        ),
    )
    if response.candidates:
        for candidate in response.candidates:
            messages.append(candidate.content)
    if not response.usage_metadata:
        raise RuntimeError("Gemini API response appears to be malformed")

    if verbose:
        print("Prompt tokens:", response.usage_metadata.prompt_token_count)
        print("Response tokens:", response.usage_metadata.candidates_token_count)

    if not response.function_calls:
        print("Response:")
        print(response.text)
        return response.text
    function_results: list[types.Part] = []

    for function_call in response.function_calls:
        function_call_result = call_function(function_call, verbose=verbose)
        if not function_call_result.parts:
            raise RuntimeError("parts list is empty")
        if function_call_result.parts[0].function_response is None:
            raise RuntimeError("function response is None")
        if function_call_result.parts[0].function_response.response is None:
            raise RuntimeError("No valid response found")

        if verbose:
            print(f"-> {function_call_result.parts[0].function_response.response}")
        function_results.append(function_call_result.parts[0])
    messages.append(types.Content(role="user", parts=function_results))


if __name__ == "__main__":
    main()
