# 🧞 Twiggy Genie

### Your AI-Powered Food Ordering Assistant

Twiggy Genie is an intelligent conversational food-ordering agent that helps users discover restaurants, explore menus, customize food choices, and place orders through natural language.

Powered by **Google Gemini and the Model Context Protocol (MCP)**, Twiggy Genie combines conversational AI with structured tools, order validation, dietary safety checks, and persistent food preferences.

---

## ✨ Key Features

- **Conversational Food Ordering:** Interact with an AI assistant using natural language.
- **Restaurant Discovery:** Search for restaurants and explore available menus.
- **Smart Cart Management:** Add dishes, review cart contents, and preview orders.
- **Dietary & Allergen Safety:** Apply dietary preferences and allergen-related checks.
- **Budget Validation:** Validate orders against budget constraints.
- **Order Confirmation:** Require explicit confirmation before placing an order.
- **High-Value Order Protection:** Orders above ₹2,000 require an additional confirmation.
- **Order Tracking:** Track placed orders and check their status.
- **Order Cancellation:** Cancel eligible orders.
- **Persistent Food Preferences:** Learn cuisine and dish preferences from successfully placed orders.

---

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| AI Model | Google Gemini |
| Agent Integration | Model Context Protocol (MCP) |
| Database | SQLite |
| ORM | SQLAlchemy |
| Frontend | HTML, CSS, JavaScript |
| API Documentation | FastAPI / Swagger UI |

---

## 🏗️ Architecture Overview

Twiggy Genie follows a tool-based AI agent architecture.

1. **User Interface:** Users communicate with Genie through the web interface.
2. **AI Agent:** Google Gemini interprets user requests and determines the appropriate action.
3. **MCP Tools:** The agent uses structured tools to search restaurants, retrieve menus, manage carts, and handle orders.
4. **Business Logic:** Validates dietary requirements, allergens, budgets, and order confirmations.
5. **Database:** Stores restaurant information, dishes, users, orders, and learned food preferences.
6. **Response:** The agent communicates the result back to the user.

---

## 🔧 MCP Tools

Twiggy Genie exposes the following tools to support its food-ordering workflow:

| Tool | Purpose |
|---|---|
| `get_food_preferences` | Retrieve learned food preferences |
| `search_restaurants` | Find restaurants |
| `get_menu` | Retrieve restaurant menus |
| `add_to_cart` | Add dishes to the cart |
| `view_cart` | View cart contents |
| `preview_order` | Review an order before placing it |
| `place_order` | Place an order after confirmation |
| `track_order` | Track order status |
| `cancel_order` | Cancel an eligible order |

---

## 🧠 Persistent Food Preference Memory

Twiggy Genie includes a preference-memory feature that learns from successfully placed orders.

It can remember:

- Frequently ordered dishes
- Preferred cuisines
- Food-ordering patterns

The system updates preferences only after a successful order placement, helping the assistant make more relevant recommendations in future conversations.

---

## 🚀 Getting Started

### Prerequisites

- Python 3.13
- Google Gemini API key
- Git

### 1. Clone the repository

```bash
git clone https://github.com/shrutiojha741/twiggy-genie.git
```

### 2. Navigate to the project directory

```bash
cd twiggy-genie
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows:**
```bash
.venv\Scripts\activate
```

**Linux / macOS:**
```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_gemini_model_name
```

Replace the placeholder values with your own configuration.

**Important:** Never commit your `.env` file or expose your API key.

### 6. Run the application

```bash
python -m uvicorn app.main:app --reload
```

### 7. Open the application

- **Web Application:** http://127.0.0.1:8000
- **API Documentation:** http://127.0.0.1:8000/docs
- **Health Check:** http://127.0.0.1:8000/health

---

## 🧪 Testing

Run the following commands from the project root:

```bash
python -m compileall app
python -m tests.smoke
python -m tests.agent_smoke
```

These checks cover Python compilation, application/MCP functionality, and agent smoke tests.

---

## 📁 Project Structure

```text
twiggy-genie/
│
├── app/
│   ├── main.py
│   ├── agent.py
│   ├── genie.py
│   │
│   ├── models/
│   │   ├── restaurant.py
│   │   ├── dish.py
│   │   ├── order.py
│   │   └── cart.py
│   │
│   ├── routes/
│   │
│   └── web/
│       └── index.html
│
├── data/
├── tests/
│   ├── smoke.py
│   └── agent_smoke.py
│
├── chat.py
├── requirements.txt
└── README.md
```

---

## 🔮 Future Improvements

- Improve personalized food recommendations.
- Expand conversational ordering capabilities.
- Enhance the user experience and accessibility.
- Explore additional integrations for food discovery and ordering.

---

## 👩‍💻 Author

**Shruti Ojha**

GitHub: [@shrutiojha741](https://github.com/shrutiojha741)

---

⭐ If you find Twiggy Genie interesting, consider starring the repository!

**Twiggy Genie — Making food ordering smarter, safer, and more conversational.**
