# Inventory Manager with AI Assistant

A Python command-line app for managing product inventory, with an AI assistant (Claude by Anthropic) that answers stock and store-policy questions in plain English. Built as a personal project while learning Python and preparing for a Home Depot software engineering internship.

## Features

- Add products with SKU, name, quantity, and price
- Adding an existing product increases its quantity instead of creating a duplicate
- Rejects invalid input (empty names, letters in number fields, negative values)
- View the full inventory with formatted prices
- Remove products by SKU
- Saves to a CSV file after every change, so data is kept between sessions
- Update a product's quantity by SKU
- Low-stock flag (under 5 units) and total inventory value
- **AI Assistant** (menu option 5): ask questions like "What is low on stock?" or "Can a customer return a drill after 45 days?"
- AI reorder suggestions that an employee must approve (y/n) before stock changes

## How to Run

1. Install Python 3
2. Clone the repository:
```
   git clone https://github.com/MMorais0-dev/inventory_manager.git
   cd inventory_manager
```
3. Install the Anthropic library:
```
   pip install -r requirements.txt
```
4. Get an API key at https://console.anthropic.com and set it (never put it in the code or on GitHub):
```
   Windows PowerShell:  $env:ANTHROPIC_API_KEY="your-key-here"
   Mac/Linux:           export ANTHROPIC_API_KEY="your-key-here"
```
5. Run the app:
```
   python inventory.py
```
Options 1 to 4 work without a key. On the first run the app loads `sample_inventory.csv`. Delete `inventory.csv` to reset the demo.

## How the AI Assistant Works

1. **Retrieve (RAG):** the question is matched against the paragraphs in `store_docs/` (return policy, product guides), and the 3 best matches are picked.
2. **Ground:** the current inventory and those paragraphs go into the prompt with "use ONLY the information below."
3. **Ask:** Claude answers, following a system prompt that sets its role (hardware store inventory assistant), requires step-by-step math, and uses a fixed `REORDER: SKU | qty` format.
4. **Approve:** Python reads the REORDER lines and asks the employee to approve each one.

| File | Purpose |
|---|---|
| `inventory.py` | Menu, add/remove/update, CSV save/load |
| `ai_assistant.py` | Prompts, document search, Claude API call |
| `store_docs/` | Store policy and product guides the AI can search |
| `sample_inventory.csv` | Starting demo data |

Example questions:
- What is low on stock, and how many should I reorder to reach 20 units each?
- Calculate the total value of all stock. Show your work.
- How many power saws do we have? (not stocked, so the AI should say so)
- A customer bought a drill 45 days ago and has a receipt. Can they return it?
- What tools do I need to install a ceiling fan, and which ones do we have in stock?

## Why I Built This

I work in Order Fulfillment at Home Depot and see every day how much accurate inventory matters to retail operations. I built this project to practice Python by solving a problem I deal with at work.

## What I Learned

- Python functions, loops, and dictionaries
- Reading and writing CSV files
- Validating user input and handling errors
- Git and GitHub version control
- Calling an AI model through an API
- Prompt engineering: role prompting, grounding/RAG, step-by-step reasoning, structured output
- Designing AI responsibly (human approval, no guessing)

## Planned

- Move storage from CSV to SQLite
- Smarter document search with embeddings
- A Java Spring Boot version with a PostgreSQL database