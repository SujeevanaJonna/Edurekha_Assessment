# TechGear Chatbot - Example Interactions

## Interactive Terminal Mode

```
$ python3 test_chatbot.py

======================================================================
🤖 TechGear RAG Chatbot - Terminal Test
======================================================================

📦 Loading modules...
✓ All modules loaded

⚙️  Initializing chatbot...
  • Generating 260 products...
  • Building knowledge base...
  • Splitting into chunks...
    → Created 45 chunks
  • Creating documents...
  • Initializing ChromaDB...
  • Building RAG responder...
  • Building LangGraph workflow...

✓ Chatbot initialized successfully!

======================================================================
💬 Interactive Chat Mode (type 'quit' or 'exit' to stop)
======================================================================

Example queries:
  • 'Hello'
  • 'Tell me about smartwatches'
  • 'What is your return policy?'
  • 'How much does a power bank cost?'
  • 'Help'
  • 'Bye'

----------------------------------------------------------------------
```

## Example Conversations

### Conversation 1: Greeting & Product Query

```
You: Hello!

Bot: Hello! 👋 I'm TechGear support. How can I help you today? You can 
ask about products, prices, features, warranty, or our return policy.

----------------------------------------------------------------------

You: Tell me about smartwatches

Bot: Based on the knowledge base:
Product: TechGear SmartWatch X 224
Price: ₹18246 | Features: Water resistant 50m, Heart rate, GPS, Sleep tracking
Warranty: 1 year standard

Product: Zenith SmartWatch Neo 550
Price: ₹11179 | Features: Heart rate, Water resistant 50m, Sleep tracking
Warranty: 1 year standard

Product: NovaTek SmartWatch Ultra 655
Price: ₹43815 | Features: Heart rate, NFC, 7-day battery
Warranty: 1 year standard

(If this doesn't answer your question, please contact support@techgear.com)

----------------------------------------------------------------------
```

### Conversation 2: Return Policy Question

```
You: What's your return policy?

Bot: Based on the knowledge base:
RETURN POLICY:
TechGear offers a 7-day no-questions-asked return policy.
If you're not satisfied with your purchase, you can return it within 7 
days for a full refund. Refunds are processed and credited back to your 
original payment method within 5-7 business days.

All returned items must be in original condition with original packaging.

(If this doesn't answer your question, please contact support@techgear.com)

----------------------------------------------------------------------
```

### Conversation 3: Help & Farewell

```
You: Can you help me?

Bot: 📚 **How can I help?**

I can assist with:
• Product information (features, specs, price)
• Warranty details
• Return & refund policy (7-day no-questions-asked)
• Support hours (Mon-Sat, 9AM-6PM IST)

Try asking: 'Tell me about TechGear SmartWatch' or 'What's the return policy?'

----------------------------------------------------------------------

You: Goodbye!

Bot: 👋 Thank you for choosing TechGear! We appreciate your business. 
Feel free to reach out anytime at support@techgear.com. Have a great day!

----------------------------------------------------------------------
```

## REST API Examples

### Start Server

```bash
$ uvicorn app:app --host 127.0.0.1 --port 8000

INFO:     Started server process [12345]
INFO:     Waiting for application startup.
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

### Test Health Endpoint

```bash
$ curl http://127.0.0.1:8000/health

{
  "status": "ok",
  "graph_ready": true,
  "rag_ready": true
}
```

### Test Chat Endpoint (Greeting)

```bash
$ curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"query":"Hello!"}'

{
  "response": "Hello! 👋 I'm TechGear support. How can I help you today? 
You can ask about products, prices, features, warranty, or our return policy."
}
```

### Test Chat Endpoint (Product Query)

```bash
$ curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"query":"What power banks do you have?"}'

{
  "response": "Based on the knowledge base:\nProduct: TechGear Power Bank 
Plus 870\nPrice: ₹3888 | Features: USB-C & USB-A, Fast charging 22.5W\n
Warranty: 1 year standard\n\n..."
}
```

### Test Chat Endpoint (Help)

```bash
$ curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"query":"Can you help?"}'

{
  "response": "📚 **How can I help?**\n\nI can assist with:\n• Product 
information (features, specs, price)\n• Warranty details\n• Return & 
refund policy (7-day no-questions-asked)\n• Support hours (Mon-Sat, 
9AM-6PM IST)\n\nTry asking: 'Tell me about TechGear SmartWatch' or 
'What's the return policy?'"
}
```

### Test Chat Endpoint (Farewell)

```bash
$ curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"query":"Goodbye!"}'

{
  "response": "👋 Thank you for choosing TechGear! We appreciate your 
business. Feel free to reach out anytime at support@techgear.com. 
Have a great day!"
}
```

### Test Chat Endpoint (Invalid Query - Empty)

```bash
$ curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"query":""}'

{
  "detail": "Query must be a non-empty string"
}
```

## Swagger API Documentation

Visit: http://127.0.0.1:8000/docs

You'll see:
- **GET /** - Root endpoint info
- **GET /health** - Health check
- **POST /chat** - Main chat endpoint with request/response schemas
- **TRY IT OUT** button to test queries directly in browser

## Query Type Examples

### GREETING Queries (Match "hello", "hi", "hey", "greetings")
```
"Hello"
"Hi there!"
"Good morning"
"Hey, can you help?"
```

### FAREWELL Queries (Match "bye", "goodbye", "thanks", "farewell")
```
"Goodbye!"
"See you later"
"Thanks!"
"Bye"
"Signing off"
```

### HELP Queries (Match "help", "how to", "assist", "support")
```
"Help"
"Can you help me?"
"How to use this?"
"I need assistance"
```

### PRODUCT Queries (Match "price", "features", "specs", "smartwatch", "earbuds", etc.)
```
"Tell me about smartwatches"
"What are the features?"
"How much do earbuds cost?"
"Show me power banks"
"What specs does this have?"
```

### RETURNS Queries (Match "return", "refund", "warranty", "exchange")
```
"What's your return policy?"
"How long is the warranty?"
"Can I return this?"
"What's the refund process?"
"Do you offer extended warranty?"
```

### UNKNOWN Queries (Don't match any category)
```
"What's the weather?"
"Tell me a joke"
"How old are you?"
```
→ Routed to Escalation Agent

## Direct Python Testing

```python
import sys
sys.path.insert(0, '/home/labuser/Assessment')

from products import generate_products, build_knowledge_base
from embeddings import split_text_into_chunks, create_documents, init_chroma_collection
from rag_chain import create_rag_responder
from workflow import build_workflow

# Initialize
products = generate_products(n=260)
kb = build_knowledge_base(products)
chunks = split_text_into_chunks(kb)
docs = create_documents(chunks)
collection = init_chroma_collection(docs)
rag_fn = create_rag_responder(collection)
graph = build_workflow(rag_fn)

# Test query
result = graph.run("classifier", {"query": "Tell me about smartwatches"})
print(result["response"])
```

## Performance Notes

### First Run (Initialization)
- Product generation: ~1 second
- Knowledge base creation: ~0.5 seconds
- Chunk splitting: ~0.5 seconds
- ChromaDB initialization: ~2 seconds
- Total: ~4-5 seconds

### Subsequent Queries
- Classification: ~10-50 ms
- Embedding lookup: ~50-100 ms
- Response generation: ~500-2000 ms (depends on LLM)
- Total: ~600-2100 ms

### Database Size
- 260 products → ~45 chunks
- ChromaDB storage: ~600 KB
- In-memory footprint: ~50 MB
