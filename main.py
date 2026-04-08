import os
import argparse

from dotenv import load_dotenv
from google import genai
from google.genai import types

from prompts import system_prompt
from call_function import available_functions, call_function


parser = argparse.ArgumentParser(description="Chatbot")
_ = parser.add_argument("user_prompt", type=str, help="User prompt")
_ = parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()

_ = load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

client = genai.Client(api_key=api_key)

for _ in range(20):
    response = client.models.generate_content( 
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            tools=[available_functions],
            temperature=0
        )
    )

    if response.usage_metadata is None:
        raise RuntimeError


    if args.verbose:
        print(f"User prompt: {args.user_prompt}")
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

    functions_result = []

    if response.function_calls:
        for function_call in response.function_calls:
            print(f"Calling function: {function_call.name}({function_call.args})")
            function_call_result = call_function(function_call, args.verbose)
            if not function_call_result.parts:
                raise Exception("function_call_result.parts is None")
            if not function_call_result.parts[0].function_response:
                raise Exception("function_call_result.parts[i].function_response is None")
            if not function_call_result.parts[0].function_response.response:
                raise Exception("function_call_result.parts[i].function_response.response is None")

            functions_result.append(function_call_result.parts[0])
            if args.verbose:
                print(f"-> {function_call_result.parts[0].function_response.response}")

    else: 
        print(f"Final response: {response.text}")
        exit(0)

    if response.candidates:
        messages.extend([res.content for res in response.candidates if res.content is not None])

    if functions_result:
        messages.append(types.Content(role="user", parts = functions_result))

print("Agent did not finish within the maximum number of iterations.")
exit(1)

