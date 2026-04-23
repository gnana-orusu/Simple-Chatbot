### AutoStream AI Agent ###

### OVERVIEW

AutoStream AI Agent is a conversational AI system designed to convert user interactions into qualified business leads.
The agent can understand user intent, answer product-related queries using a knowledge base, and capture lead information when high intent is detected.

###  FEATURES

-Intent Detection (Greeting, Pricing, High Intent, Other)
-RAG-based Knowledge Retrieval (from local JSON file)
-Multi-turn Conversation Handling (stateful)
-Lead Capture Workflow (Name, Email, Platform)
-Tool Execution using mock API
-Clean and modular LangGraph architecture


## TECH STACK

* Python 3.9 +
* LangGraph
* LangChain
* JSON (for knowledge base)
* Flask  (for interaction)


### HOW TO RUN THE PROJECT ###

### 1. Clone the repository
git clone https://github.com/gnana-orusu/AI-Agent.git
cd AI-Agent

### 2. Install dependencies
pip install -r requirements.txt

### 3. Run the application
python app.py


##  Project Structure

AutoStream-Agent/
│── app.py
│── graph.py
│── tools.py
│── knowledge_base.json
│── requirements.txt
│── README.md


##  ARCHITECTURE
This project uses LangGraph to implement a structured and stateful conversational AI agent. LangGraph is chosen because it allows defining workflows as graphs, where each node represents a specific task such as intent detection, response generation, or tool execution.

The agent begins by identifying user intent using rule-based logic. Based on the intent, the workflow routes to different nodes like greeting, RAG-based knowledge retrieval, or lead capture.

State management is handled using a shared dictionary that persists across multiple conversation turns. A `stage` variable is used to track the progress of the conversation, ensuring proper handling of multi-step interactions such as collecting user details.

The RAG pipeline retrieves relevant information from a local JSON knowledge base containing pricing and policies. When a user shows high intent, the agent collects necessary details and triggers a mock lead capture function, ensuring the tool is only executed after all required inputs are collected.


## WhatsApp Integration (Using Webhooks)

To integrate this agent with WhatsApp, we can use the WhatsApp Business API or services like Twilio.

A webhook endpoint (built using Flask) receives incoming messages from users. The message is passed to the LangGraph agent, which processes the input, determines intent, and generates a response.

The response is then sent back to the user via the WhatsApp API. To maintain conversation continuity, each user session can be tracked using a unique identifier (such as a phone number), and the state can be stored in a database or memory store.

## DEMO
https://drive.google.com/file/d/1-B3YwOHZKitfwhyBUOmblIiVesrVwFqU/view?usp=sharing
The demo video demonstrates:
** Answering pricing queries
** Detecting high-intent users
** Collecting user details
** Successful lead capture using the mock tool


##  CONCLUSION ##

This project showcases a real-world conversational AI workflow with structured reasoning, stateful interactions, and controlled tool execution, making it suitable for production-level applications.
