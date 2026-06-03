import argparse
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from functions.call_function import available_functions, call_function
from functions.prompts import system_prompt


def main() -> None:
    # print("Hello from ai-agent!")
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    # Now we can access `args.user_prompt`
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    messages: list[types.Content] = [
        types.Content(role="user", parts=[types.Part(text=args.user_prompt)])
    ]
    if api_key == None:
        raise RuntimeError("no API KEY found")
    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt
        ),
    )
    # if response.usage_metadata:
    #     print(f"Response: {response.text}")
    function_results = []
    if response.function_calls is not None:
        for function_call in response.function_calls:
            # print(f"Calling function: {function_call.name}({function_call.args})")
            function_call_result = call_function(function_call, verbose=args.verbose)
            if not function_call_result.parts:
                raise RuntimeError("parts list is empty")
            if function_call_result.parts[0].function_response is None:
                raise RuntimeError("function response is None")
            if function_call_result.parts[0].function_response.response is None:
                raise RuntimeError("No valid response found")
            function_results.append(function_call_result.parts[0])
            if args.verbose:
                print(f"-> {function_call_result.parts[0].function_response.response}")

    else:
        print(f"Response: {response.text}")
        # else:
        # raise RuntimeError("No valid response found")
    # print(f"User prompt: {args.user_prompt}")
    # print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
    # print(
    #     f"Response tokens: {response.usage_metadata.candidates_token_count}"
    # )


if __name__ == "__main__":
    main()
