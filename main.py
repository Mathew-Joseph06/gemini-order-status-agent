
import os
import json

from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai import errors


# ----------------------------------
# 1. Configuration
# ----------------------------------

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError(
        "GEMINI_API_KEY is missing. Please add it to your .env file."
    )

MODEL = "gemini-3.5-flash-lite"

client = genai.Client(api_key=API_KEY)


# ----------------------------------
# 2. Fake order database
# ----------------------------------

ORDERS = {
    "A123": {"status": "Shipped", "location": "Kochi"},
    "A124": {"status": "Processing", "location": "Alappuzha"},
    "A125": {"status": "Delivered", "location": "Thiruvananthapuram"},
    "A126": {"status": "Cancelled", "location": "Kollam"},
    "A127": {"status": "Out for delivery", "location": "Kottayam"},
    "A128": {"status": "Dispatched", "location": "Ernakulam"},
}


# ----------------------------------
# 3. Python tool function
# ----------------------------------

def lookup_order_status(order_id: str) -> dict:
    """Look up the shipping status of an order by its ID."""

    if not isinstance(order_id, str) or not order_id.strip():
        return {
            "found": False,
            "message": "A valid order ID must be provided."
        }

    order_id = order_id.strip().upper()
    order = ORDERS.get(order_id)

    if order is None:
        return {
            "found": False,
            "order_id": order_id,
            "message": "Order not found"
        }

    return {
        "found": True,
        "order_id": order_id,
        "status": order["status"],
        "location": order["location"],
    }


# ----------------------------------
# 4. Define function schema
# ----------------------------------

order_function = types.FunctionDeclaration(
    name="lookup_order_status",
    description="Look up the current shipping status of an order by its ID.",
    parameters_json_schema={
        "type": "object",
        "properties": {
            "order_id": {
                "type": "string",
                "description": "The order ID, for example A123",
            }
        },
        "required": ["order_id"],
        "additionalProperties": False,
    },
)

order_tool = types.Tool(
    function_declarations=[order_function]
)


# ----------------------------------
# 5. Execute requested function safely
# ----------------------------------

def execute_tool(function_call) -> dict:
    """Validate and execute a requested tool call."""

    tool_name = function_call.name
    arguments = function_call.args or {}

    print("\n===== TOOL CALL =====")
    print("Function:", tool_name)
    print("Arguments:", arguments)

    if tool_name != "lookup_order_status":
        result = {
            "error": f"Unknown tool: {tool_name}"
        }

    elif not isinstance(arguments, dict):
        result = {
            "error": "Tool arguments must be a JSON object."
        }

    elif set(arguments) != {"order_id"}:
        result = {
            "error": "Invalid arguments. Expected only 'order_id'."
        }

    else:
        result = lookup_order_status(arguments["order_id"])

    print("\n===== TOOL RESULT =====")
    print(json.dumps(result, indent=2))

    return result


# ----------------------------------
# 6. Main application
# ----------------------------------

def main():

    print("\n===== ORDER STATUS AI AGENT =====")
    print("Enter 'exit' or 'quit' to close the application.")

    while True:

        try:
            user_message = input("\nYou: ").strip()

        except (EOFError, KeyboardInterrupt):
            print("\n\nExiting Order Status AI Agent.")
            break

        if not user_message:
            print("Please enter a message.")
            continue

        if user_message.lower() in {"exit", "quit"}:
            print("Goodbye!")
            break

        try:

            # ----------------------------------
            # STEP 1: Send user query to Gemini
            # ----------------------------------

            user_content = types.Content(
                role="user",
                parts=[types.Part.from_text(text=user_message)]
            )

            response = client.models.generate_content(
                model=MODEL,
                contents=[user_content],
                config=types.GenerateContentConfig(
                    tools=[order_tool]
                ),
            )

            # ----------------------------------
            # STEP 2: Inspect raw model response
            # ----------------------------------

            print("\n===== RAW MODEL RESPONSE =====")
            print(response.model_dump_json(indent=2))

            function_calls = response.function_calls

            # If Gemini does not request a tool
            if not function_calls:
                print("\n===== FINAL ANSWER =====")
                print(response.text or "No response from the model.")
                continue

            # Preserve the original model response
            model_content = response.candidates[0].content

            # ----------------------------------
            # STEP 3: Execute all requested tools
            # ----------------------------------

            function_response_parts = []

            for function_call in function_calls:

                result = execute_tool(function_call)

                function_response_parts.append(
                    types.Part.from_function_response(
                        name=function_call.name,
                        response={"result": result},
                        id=function_call.id,
                    )
                )

            # ----------------------------------
            # STEP 4: Send tool results to Gemini
            # ----------------------------------

            # The function response is sent as user content.
            # Omitting role preserves the working SDK behavior.

            tool_response_content = types.Content(
                parts=function_response_parts
            )

            print("\n===== SENDING TOOL RESULT TO GEMINI =====")

            final_response = client.models.generate_content(
                model=MODEL,
                contents=[
                    user_content,
                    model_content,
                    tool_response_content
                ],
                config=types.GenerateContentConfig(
                    tools=[order_tool]
                ),
            )

            # ----------------------------------
            # STEP 5: Display final answer
            # ----------------------------------

            print("\n===== FINAL ANSWER =====")
            print(
                final_response.text
                or "The model did not generate a final text response."
            )

        except errors.APIError as error:
            print("\n===== GEMINI API ERROR =====")
            print("The Gemini API request failed.")
            print("Details:", error)

        except (TypeError, ValueError, KeyError, AttributeError) as error:
            print("\n===== APPLICATION ERROR =====")
            print("Something went wrong while processing the request.")
            print("Details:", error)

        except Exception as error:
            print("\n===== UNEXPECTED ERROR =====")
            print("An unexpected error occurred.")
            print("Details:", error)


# ----------------------------------
# 7. Application entry point
# ----------------------------------

if __name__ == "__main__":
    main()
