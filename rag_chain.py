"""
RAG (Retrieval Augmented Generation) chain module.
Handles retrieval from ChromaDB and answer generation using Gemini.
"""

from typing import List, Optional
import google.generativeai as genai

from config import RETRIEVAL_TOP_K, API_KEY

# Configure the Generative AI API
if API_KEY:
    genai.configure(api_key=API_KEY)


def create_retriever(collection):
    """Create a retriever function from a Chroma collection.

    Args:
        collection: ChromaDB collection object

    Returns:
        Function that retrieves documents matching a query
    """

    def retrieve(query: str, n_results: int = RETRIEVAL_TOP_K) -> List[str]:
        if collection is None:
            return []
        try:
            res = collection.query(query_texts=[query], n_results=n_results)
            docs = res.get("documents", [[]])[0]
            return docs
        except Exception as e:
            print(f"✗ Chroma retrieval failed: {e}")
            return []

    return retrieve


def create_rag_responder(collection):
    """Create a RAG responder function that retrieves context and generates answers.

    Args:
        collection: ChromaDB collection object

    Returns:
        Function that accepts a query and returns an answer
    """
    retriever = create_retriever(collection)

    def rag_answer(query: str) -> str:
        """Generate answer to a query using RAG with LLM filtering.

        Args:
            query: User query

        Returns:
            Generated answer string
        """
        query_lower = query.lower()
        
        # Keywords-based routing for common policy queries (these don't need LLM)
        if any(w in query_lower for w in ["return", "refund", "return policy"]):
            return (
                "**Return Policy:**\n\n"
                "TechGear offers a 7-day no-questions-asked return policy. "
                "If you're not satisfied with your purchase, you can return it within 7 days for a full refund. "
                "Refunds are processed and credited back to your original payment method within 5-7 business days. "
                "All returned items must be in original condition with original packaging.\n\n"
                "For any questions, contact: support@techgear.com"
            )
        
        if any(w in query_lower for w in ["warranty", "how long", "extended"]):
            return (
                "**Warranty Information:**\n\n"
                "All TechGear products come with at least 1 year standard warranty covering manufacturing defects. "
                "Extended warranty options (2 years) are available for ₹1,999 on selected products. "
                "Warranty covers hardware defects but excludes accidental damage, liquid damage, or misuse. "
                "To claim warranty, contact support@techgear.com with proof of purchase and photos of the issue."
            )
        
        if any(w in query_lower for w in ["support", "contact", "hours", "available"]):
            return (
                "**Customer Support:**\n\n"
                "TechGear support is available Monday to Saturday, 9AM to 6PM IST. "
                "You can reach us at: support@techgear.com\n\n"
                "All inquiries are answered within 24 business hours."
            )
        
        # For product queries, retrieve chunks and let LLM filter/understand them
        ctx = retriever(query, n_results=RETRIEVAL_TOP_K)
        if not ctx:
            return "I couldn't find specific information. Please contact support at support@techgear.com or provide more details."

        # Combine all retrieved chunks into context
        context_text = "\n---\n".join(ctx)

        # Try using Google Generative AI directly
        if API_KEY:
            try:
                # Use gemini-2.0-flash which is stable and available
                model = genai.GenerativeModel('gemini-2.0-flash')
                prompt = (
                    f"You are TechGear support assistant. Use the following product information to answer the user's query.\n\n"
                    f"PRODUCT INFORMATION:\n{context_text}\n\n"
                    f"USER QUERY: {query}\n\n"
                    f"INSTRUCTIONS:\n"
                    f"1. Extract only the products that are DIRECTLY RELEVANT to the user's query\n"
                    f"2. Ignore products that don't match what the user asked for\n"
                    f"3. Format the response with product names, prices, features, and warranty\n"
                    f"4. Be concise but informative\n"
                    f"5. If no relevant products found, say so clearly"
                )
                response = model.generate_content(prompt)
                if response and response.text:
                    return response.text
                else:
                    print("⚠ Empty response from LLM")
            except Exception as e:
                print(f"⚠ LLM generation failed: {e}")

        # Fallback: return context snippets if LLM not available
        snippet = context_text[:1500]
        return f"Based on our product catalog:\n{snippet}\n\n(For more details, contact support@techgear.com)"

    return rag_answer
