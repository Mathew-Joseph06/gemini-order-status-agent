# Order Status AI Agent

A Python-based AI agent built using **Google Gemini API Function Calling**. The application understands natural-language order-status queries, decides when to call a Python function, retrieves information from a simulated order database, and generates a natural-language response using Gemini.

## Project Overview

This project demonstrates how an AI model can interact with external Python functions instead of relying entirely on its own generated knowledge.

When a user asks about an order, Gemini identifies the appropriate function and extracts the required order ID. Python executes the function and retrieves the corresponding order information. The result is then sent back to Gemini to generate the final response.

## Features

- Natural-language order-status queries.
- Gemini function calling using a declared JSON schema.
- Python-based tool execution.
- Simulated order database containing six sample orders.
- Handles unknown order IDs without inventing information.
- Displays raw Gemini responses for inspection.
- Supports multiple function calls.
- Handles API and application errors.
- Interactive terminal interface with `exit` and `quit` commands.
- API key stored securely using environment variables.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application logic and tool execution |
| Google Gemini API | Natural-language understanding and response generation |
| Google Gen AI SDK | Gemini API integration |
| python-dotenv | Environment variable management |
| JSON Schema | Function declaration and argument validation |

**Model:** `gemini-3.5-flash-lite`

## Project Structure

```text
SkillMeInternship-AI-Engineering/
│
├── main.py
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## How It Works

The application follows a manual function-calling workflow.

1. **User Input:** The user enters an order-status question.
2. **Model Request:** The application sends the question and available function declaration to Gemini.
3. **Function Selection:** Gemini decides whether to call `lookup_order_status` and provides the required arguments.
4. **Tool Execution:** Python executes the requested function using the simulated order database.
5. **Function Response:** The application sends the original model response and Python function result back to Gemini.
6. **Final Response:** Gemini generates a natural-language answer based on the returned data.

### Architecture

```text
          User Query
               |
               v
       Google Gemini API
               |
               v
       Function Call Request
               |
               v
      Python Tool Execution
               |
               v
       Fake Order Database
               |
               v
        Function Result
               |
               v
       Google Gemini API
               |
               v
       Final AI Response
               |
               v
              User
```

## Sample Order Database

The application uses six predefined sample orders.

| Order ID | Status | Location |
|---|---|---|
| A123 | Shipped | Kochi |
| A124 | Processing | Alappuzha |
| A125 | Delivered | Thiruvananthapuram |
| A126 | Cancelled | Kollam |
| A127 | Out for delivery | Kottayam |
| A128 | Dispatched | Ernakulam |

This is a simulated database. It does not connect to a real order-management or shipping service.

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd SkillMeInternship-AI-Engineering
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Gemini API key

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

Obtain an API key through [Google AI Studio](https://aistudio.google.com/).

**Important:** Never upload your actual `.env` file or expose your API key in GitHub.

### 5. Run the application

```bash
python main.py
```

## Example Execution

### Example 1: Existing order

**User:**

```text
What's the status of A123?
```

**Python tool result:**

```json
{
  "found": true,
  "order_id": "A123",
  "status": "Shipped",
  "location": "Kochi"
}
```

**Gemini response:**

```text
Order A123 has been shipped and is currently located in Kochi.
```

### Example 2: Unknown order

**User:**

```text
What's the status of A999?
```

**Python tool result:**

```json
{
  "found": false,
  "order_id": "A999",
  "message": "Order not found"
}
```

**Gemini response:**

```text
I'm sorry, but I couldn't find an order with the ID "A999".
Please double-check your order number and try again.
```

## Security

- API keys are loaded through environment variables.
- The `.env` file should be excluded from version control.
- A `.env.example` file is provided as a configuration template.
- The application uses simulated order data and does not expose real customer information.

## Learning Outcomes

Through this project, I explored:

- Integrating an LLM API with a Python application.
- Understanding function calling and tool-based AI workflows.
- Defining functions using JSON schemas.
- Inspecting raw model responses.
- Executing model-requested Python functions manually.
- Sending tool execution results back to an LLM.
- Handling unknown records and API errors.
- Building a basic tool-using AI agent.

## Future Improvements

- Connect the application to a real database.
- Add a second tool, such as order tracking or estimated delivery lookup.
- Introduce automated tests for tool execution.
- Add a web-based user interface.
- Support additional order-management operations.

## Acknowledgements

Developed as part of the **SkillMe AI Engineering Internship – Week 1 Assignment**.

**Author:** Mathew Joseph

**GitHub:** https://github.com/Mathew-Joseph06/gemini-order-status-agent