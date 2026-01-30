"""
LangGraph workflow module.
Implements nodes (Classifier, RAG Responder, Greeting, Help, Escalation) and routing logic.
"""

from typing import Dict, Any, Callable

try:
    import langgraph
except ImportError:
    langgraph = None


class SimpleLangGraph:
    """Minimal LangGraph-style workflow runner (fallback implementation).

    Nodes are functions mapping inputs -> output dicts with routing keys.
    Conditional edges route based on classifier output category.
    """

    def __init__(self):
        self.nodes: Dict[str, Callable] = {}
        self.cond_edges: list = []  # (from_node, condition_val, to_node)

    def add_node(self, name: str, fn: Callable) -> None:
        """Add a node to the workflow.

        Args:
            name: Node identifier
            fn: Function that processes input dict -> output dict
        """
        self.nodes[name] = fn

    def add_conditional_edge(self, from_node: str, condition_val: str, to_node: str) -> None:
        """Add a conditional edge between nodes.

        Args:
            from_node: Source node name
            condition_val: Value to match in output["category"]
            to_node: Target node name
        """
        self.cond_edges.append((from_node, condition_val, to_node))

    def run(self, start_node: str, input_data: dict) -> dict:
        """Execute the workflow starting from a node.

        Args:
            start_node: Name of starting node
            input_data: Input dictionary with "query" key

        Returns:
            Final output dictionary with "response" and agent tracking
        """
        node_fn = self.nodes.get(start_node)
        if node_fn is None:
            raise ValueError(f"Node {start_node} not found")

        out = node_fn(input_data)
        
        # Store the classification
        classification = out.get("category", "UNKNOWN")
        triggered_agent = start_node  # Default to starting node

        # Route based on classifier output category
        cat = out.get("category")
        for frm, cond, to in self.cond_edges:
            if frm == start_node and cond == cat:
                next_fn = self.nodes.get(to)
                if next_fn:
                    out = next_fn(out)
                    triggered_agent = to  # Track which agent was triggered
                break

        # Add agent tracking info to output
        out["classification"] = classification
        out["agent"] = triggered_agent
        return out


# Node functions
def classifier_node(input_data: dict) -> dict:
    """Classify user query into category.

    Categories: GREETING, FAREWELL, HELP, PRODUCT, RETURNS, UNKNOWN

    Args:
        input_data: Dict with "query" key

    Returns:
        Dict with "category" and "query" keys
    """
    query = input_data.get("query", "").lower().strip()

    greetings = ["hello", "hi", "hey", "good morning", "good evening", "greetings", "howdy", "wassup"]
    farewells = ["bye", "goodbye", "see you", "thanks", "thank you", "farewell", "signing off", "catch you"]
    help_words = ["help", "how to", "how do i", "assist", "support", "guide", "can you help"]
    
    # Return/warranty related
    return_words = ["return", "refund", "exchange", "return policy"]
    warranty_words = ["warranty", "how long", "extended", "coverage", "defect"]
    
    # Product category names (strict)
    product_categories = [
        "power bank", "earbuds", "smartwatch", "speaker", "charger", "cable",
        "headphone", "tablet", "smartphone", "watch", "earbud"
    ]
    
    # Product-related keywords
    product_keywords = [
        "price", "features", "spec", "specs", "battery", "anc", "gps", "heart rate", "cost",
        "wireless", "bluetooth", "display", "camera", "ram", "storage", "processor"
    ]
    
    # Generic product inquiry patterns (only with product categories)
    product_patterns = [
        "what smartwatch", "what earbuds", "what speaker", "what charger",
        "about smartwatch", "about earbuds", "about speaker",
        "do you have smartwatch", "do you have earbuds", "do you have speaker",
        "show me smartwatch", "show me earbuds", "show me speaker",
        "recommend smartwatch", "recommend earbuds", "recommend speaker"
    ]

    category = "UNKNOWN"

    # Check farewell FIRST (before checking for "thanks" in help)
    if any(w in query for w in farewells):
        category = "FAREWELL"
    # Check greetings - but only if it's a simple greeting
    elif any(query.startswith(g) or query == g for g in greetings):
        if len(query.split()) <= 3:
            category = "GREETING"
    
    # Check returns first
    if category == "UNKNOWN" and any(w in query for w in return_words):
        category = "RETURNS"
    # Then warranty
    elif category == "UNKNOWN" and any(w in query for w in warranty_words):
        category = "RETURNS"
    # Then help
    elif category == "UNKNOWN" and any(w in query for w in help_words):
        category = "HELP"
    # Finally products - check specific patterns and categories
    elif category == "UNKNOWN":
        # Check if it has product-specific patterns
        if any(p in query for p in product_patterns):
            category = "PRODUCT"
        # Check if it mentions a product category
        elif any(p in query for p in product_categories):
            category = "PRODUCT"
        # Check if it has product keywords AND product patterns
        elif any(k in query for k in product_keywords) and any(w in query for w in ["price", "cost", "features", "spec"]):
            category = "PRODUCT"

    return {"category": category, "query": input_data.get("query")}


def greeting_agent_node(input_data: dict) -> dict:
    """Handle greeting and farewell queries.

    Args:
        input_data: Input dict (may include category from classifier)

    Returns:
        Dict with response
    """
    query = input_data.get("query", "").lower()
    category = input_data.get("category", "GREETING")
    
    # Check if it's a farewell
    farewells = ["bye", "goodbye", "see you", "farewell", "thanks", "signing off"]
    is_farewell = any(w in query for w in farewells)
    
    if is_farewell or category == "FAREWELL":
        resp = "👋 Thank you for choosing TechGear! We appreciate your business. Feel free to reach out anytime at support@techgear.com. Have a great day!"
    else:
        resp = "Hello! 👋 I'm TechGear support. How can I help you today? You can ask about products, prices, features, warranty, or our return policy."
    
    return {"category": category, "response": resp}


def help_agent_node(input_data: dict) -> dict:
    """Handle help queries.

    Args:
        input_data: Input dict

    Returns:
        Dict with response
    """
    resp = (
        "📚 **How can I help?**\n\n"
        "I can assist with:\n"
        "• Product information (features, specs, price)\n"
        "• Warranty details\n"
        "• Return & refund policy (7-day no-questions-asked)\n"
        "• Support hours (Mon-Sat, 9AM-6PM IST)\n\n"
        "Try asking: 'Tell me about TechGear SmartWatch' or 'What's the return policy?'"
    )
    return {"category": "HELP", "response": resp}


def escalation_agent_node(input_data: dict) -> dict:
    """Handle unclassified queries.

    Args:
        input_data: Input dict

    Returns:
        Dict with escalation message
    """
    resp = (
        "❓ I couldn't understand your query. "
        "Please contact our support team at support@techgear.com "
        "or call during business hours (Mon-Sat, 9AM-6PM IST)."
    )
    return {"category": "ESCALATION", "response": resp}


def create_rag_agent_node(rag_fn: Callable) -> Callable:
    """Create a RAG responder node function.

    Args:
        rag_fn: RAG answer function

    Returns:
        Node function for RAG responses
    """

    def rag_agent(input_data: dict) -> dict:
        query = input_data.get("query", "")
        answer = rag_fn(query)
        return {"category": "PRODUCT/RETURNS", "response": answer}

    return rag_agent


def build_workflow(rag_fn: Callable) -> SimpleLangGraph:
    """Build and return the LangGraph workflow.

    Args:
        rag_fn: RAG answer function

    Returns:
        SimpleLangGraph workflow with all nodes and edges configured
    """
    graph = SimpleLangGraph()

    # Add nodes
    graph.add_node("classifier", classifier_node)
    graph.add_node("greeting", greeting_agent_node)
    graph.add_node("help", help_agent_node)
    graph.add_node("escalation", escalation_agent_node)
    graph.add_node("rag", create_rag_agent_node(rag_fn))

    # Add conditional edges (routing)
    graph.add_conditional_edge("classifier", "GREETING", "greeting")
    graph.add_conditional_edge("classifier", "FAREWELL", "greeting")
    graph.add_conditional_edge("classifier", "HELP", "help")
    graph.add_conditional_edge("classifier", "PRODUCT", "rag")
    graph.add_conditional_edge("classifier", "RETURNS", "rag")
    graph.add_conditional_edge("classifier", "UNKNOWN", "escalation")

    print("✓ Workflow graph built with routing edges")
    return graph
