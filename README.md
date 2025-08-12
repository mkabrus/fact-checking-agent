# AI Fact-Checking Assistant

This is a simple, command-line AI assistant built with LangChain and LangGraph. It can hold a conversation, remember previous interactions, and decide when to use a custom "fact-checking" tool to verify information.

This project was created as part of my journey learning to build AI agents and demonstrates a basic, but complete, agentic workflow.

## Features
- **Conversational Memory:** The agent remembers previous turns in the conversation using LangGraph's checkpointer system.
- **Tool Use:** It is equipped with a `fact_check_tool` and can decide when to call it based on the user's request.
- **Agentic Logic:** Uses a conditional graph (a router) to create a "reason-act" loop, allowing it to call a tool and then reason about the tool's output.

## How to Run

1.  **Clone the repository:**
    ```bash
    git clone <your-repo-url>
    cd fact-checking-agent
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    python -m venv .venv
    source .venv/bin/activate  # On Windows, use: .\.venv\Scripts\activate
    ```

3.  **Install the required packages:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Create a `.env` file:**
    Create a file named `.env` in the project root and add your OpenAI API key like this:
    ```
    OPENAI_API_KEY="sk-..."
    ```

5.  **Run the assistant:**
    ```bash
    python assistant.py
    ```

## Example Usage

```text
AI Fact-Checker Assistant is online. Type 'quit' to exit.
You: What is the capital of France?
AI: 
================================ Human Message =================================

What is the capital of France?
AI: 
================================== AI Message ==================================

The capital of France is Paris.
You: can you fact check that for me?
AI: 
================================ Human Message =================================

can you fact check that for me?
AI: 
================================== AI Message ==================================
Tool Calls:
  fact_check_tool (call_abc123)
 - topic: 'Capital of France'
---TOOL CALLED: Fact-checking 'Capital of France'---
AI: 
================================= Tool Message =================================
Name: fact_check_tool
Content: According to my sources, the information about 'Capital of France' is confirmed to be accurate.
AI: 
================================== AI Message ==================================

Yes, I have fact-checked it, and it is confirmed that the capital of France is indeed Paris.
You: quit
Assistant signing off. Goodbye!
