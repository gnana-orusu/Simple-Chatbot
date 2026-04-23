import json
from typing import TypedDict, Optional
from langgraph.graph import StateGraph, END
from tools import mock_lead_capture

# ---------------- STATE ----------------
class AgentState(TypedDict):
    user_input: str
    intent: str
    name: Optional[str]
    email: Optional[str]
    platform: Optional[str]
    response: str
    stage: str  # start | await_name | await_email | await_platform | done

# ---------------- LOAD KB ----------------
def load_kb():
    with open("knowledge_base.json") as f:
        return json.load(f)

kb = load_kb()

# ---------------- INTENT NODE ----------------
def detect_intent(state: AgentState) -> AgentState:
    text = state["user_input"].lower()
    stage = state.get("stage", "start")

    # If mid lead-collection, route based on current stage — not keywords
    if stage == "await_name":
        state["intent"] = "save_name"
    elif stage == "await_email":
        state["intent"] = "save_email"
    elif stage == "await_platform":
        state["intent"] = "save_platform"

    # Normal keyword-based intent detection
    elif any(word in text for word in ["hi", "hello", "hey"]):
        state["intent"] = "greeting"
    elif any(word in text for word in [
        "try", "signup", "sign up", "register",
        "interested", "buy", "purchase", "get started"
    ]):
        state["intent"] = "high_intent"
    elif any(word in text for word in [
        "price", "pricing", "cost", "plan", "subscription"
    ]):
        state["intent"] = "pricing"
    else:
        state["intent"] = "other"

    return state

# ---------------- ROUTER ----------------
def route_intent(state: AgentState) -> str:
    return state["intent"]

# ---------------- RAG NODE ----------------
def rag_node(state: AgentState) -> AgentState:
    query = state["user_input"].lower()

    if any(word in query for word in ["price", "pricing", "plan", "cost"]):
        state["response"] = (
            f"Here are our plans:\n"
            f"  Basic: {kb['pricing']['basic']}\n"
            f"  Pro:   {kb['pricing']['pro']}"
        )
    elif "refund" in query:
        state["response"] = kb["policies"]["refund"]
        
    elif any(word in query for word in ["thankyou", "thank you", "thanks", "thx"]):
        state["response"] = "Welcome! Anytime for you."

    elif "done" in query or "ok" in query:
        state["response"] = "Thankyou!"
        
    else:
        state["response"] = "I can help with pricing or product info. What would you like to know?"

    return state

# ---------------- GREETING ----------------
def greeting_node(state: AgentState) -> AgentState:
    state["response"] = "Hello! Welcome to AutoStream. How can I help you today?"
    return state


# LEAD COLLECTION NODES (fixed)

def collect_name(state: AgentState) -> AgentState:
    """Triggered on high_intent — ask for name and wait."""
    state["response"] = "Great to hear you're interested! What's your name?"
    state["stage"] = "await_name"
    return state

def save_name(state: AgentState) -> AgentState:
    """User replied with their name — save it, ask for email."""
    state["name"] = state["user_input"]         
    state["response"] = f"Nice to meet you, {state['name']}! What's your email address?"
    state["stage"] = "await_email"
    return state

def save_email(state: AgentState) -> AgentState:
    """User replied with their email — save it, ask for platform."""
    state["email"] = state["user_input"]
    state["response"] = "Which platform do you create content on? (e.g. YouTube, Instagram, TikTok)"
    state["stage"] = "await_platform"
    return state

def save_platform(state: AgentState) -> AgentState:
    """User replied with platform — save it and fire the lead capture tool."""
    state["platform"] = state["user_input"]

    #  Call mock tool only after all 3 details are collected
    mock_lead_capture(state["name"], state["email"], state["platform"])

    state["response"] = (
        f" You're all set, {state['name']}! "
        f"We'll be in touch at {state['email']} soon. Welcome to AutoStream!"
    )
    state["stage"] = "done"
    return state

# ---------------- BUILD GRAPH ----------------
builder = StateGraph(AgentState)

# Register nodes
builder.add_node("intent",        detect_intent)
builder.add_node("greeting",      greeting_node)
builder.add_node("rag",           rag_node)
builder.add_node("collect_name",  collect_name)
builder.add_node("save_name",     save_name)     
builder.add_node("save_email",    save_email)    
builder.add_node("save_platform", save_platform) 

# Entry point
builder.set_entry_point("intent")

# Route after intent detection
builder.add_conditional_edges(
    "intent",
    route_intent,
    {
        "greeting":     "greeting",
        "pricing":      "rag",
        "other":        "rag",
        "high_intent":  "collect_name",  
        "save_name":    "save_name",     
        "save_email":   "save_email",    
        "save_platform":"save_platform", 
    }
)

# All terminal edges
builder.add_edge("greeting",      END)
builder.add_edge("rag",           END)
builder.add_edge("collect_name",  END)
builder.add_edge("save_name",     END)
builder.add_edge("save_email",    END)
builder.add_edge("save_platform", END)

graph = builder.compile()