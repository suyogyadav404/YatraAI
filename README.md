# YatraAI Travel Planner

A multi-agent AI travel planner built for travelers departing from India. Powered by **LangGraph**, **FastAPI**, and **Groq**, YatraAI generates personalized domestic and international itineraries with INR cost breakdowns, stay recommendations, dietary filters, and weather-aware logistics.

## Features

- **Multi-Agent Workflow (LangGraph):** Coordinates specialized nodes for destination scouting, weather checks, cultural highlights, budget stays, and final itinerary compilation.
- **Tailored for India:** Supports Indian origin cities, INR (`₹`) budget planning, travel styles (Solo/Backpacker, Friends Group, Couple, Family), and dietary preferences (Vegetarian, Jain, Non-Vegetarian, Eggetarian).
- **Resilient LLM Execution:** Built-in retry/backoff helpers and compact context formatting to handle Groq free-tier rate and token limits gracefully.
- **Clean Dark UI:** Responsive HTML/CSS/JavaScript frontend with Markdown rendering (`Marked.js`), agent execution badges, one-click Markdown copy, and print-ready styling.
- **Health Monitoring:** Includes `/api/health` to verify service availability and API key configuration.

## Tech Stack

- **Backend:** Python 3.12+, FastAPI, Uvicorn, Pydantic
- **Agent Orchestration:** LangGraph, LangChain
- **LLM Provider:** Groq (`openai/gpt-oss-120b`)
- **Frontend:** Vanilla HTML5, CSS3, JavaScript, Marked.js

## Project Structure

```text
├── app/                 # LangGraph state, nodes, schemas, prompts, and resilience utilities
├── public/              # Static frontend (index.html, styles.css, app.js)
├── main.py              # FastAPI entrypoint, API routes, and static file mount
├── requirements.txt     # Python dependencies
├── .env.example         # Environment variable template
├── .gitignore           # Git ignore rules
└── README.md            # Project documentation
```

## Prerequisites

- **Python 3.12** or higher installed
- A free **Groq API Key** from [console.groq.com](https://console.groq.com)

## Step-by-Step Guide to Run Locally

### 1. Clone the Repository
```bash
git clone [https://github.com/suyogyadav404/YatraAI.git](https://github.com/suyogyadav404/YatraAI.git)
cd YatraAI
```

### 2. Create & Activate a Virtual Environment
```bash
python -m venv .venv
```

- **Windows (PowerShell):**
  ```powershell
  .venv\Scripts\Activate.ps1
  ```
- **Windows (Command Prompt):**
  ```cmd
  .venv\Scripts\activate.bat
  ```
- **macOS / Linux:**
  ```bash
  source .venv/bin/activate
  ```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create a `.env` file in the project root by copying `.env.example`:

- **Windows (PowerShell):**
  ```powershell
  Copy-Item .env.example .env
  ```
- **macOS / Linux:**
  ```bash
  cp .env.example .env
  ```

Open `.env` and add your Groq API key:
```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=openai/gpt-oss-120b
```

### 5. Start the Application
```bash
uvicorn main:app --reload --port 8000
```

### 6. Verify & Use the App
1. **Verify Backend Health:** Open [http://localhost:8000/api/health](http://localhost:8000/api/health) in your browser. You should see:
   ```json
   {
     "status": "healthy",
     "groq_key_configured": true
   }
   ```
2. **Open the Planner UI:** Visit [http://localhost:8000](http://localhost:8000).
3. **Generate an Itinerary:** Enter your starting city in India, destination, number of days, total INR budget, travel style, food preference, and interests, then click **Generate**.
4. **Copy or Print:** Use the **Copy** button to copy the raw Markdown itinerary, or press `Ctrl + P` (`Cmd + P` on macOS) to save a clean PDF.

## Troubleshooting

- **`groq_key_configured: false` on `/api/health`:** Make sure your `.env` file is in the same root directory as `main.py` and contains a valid `GROQ_API_KEY` without extra quotes or spaces.
- **Port `8000` already in use:** Run Uvicorn on another port, e.g., `uvicorn main:app --reload --port 8080`.
- **Rate limit (`429`) or token limit (`413`) on Groq free tier:** Wait a few seconds and retry—the backend automatically retries transient errors with backoff.

## API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Returns service health status and whether `GROQ_API_KEY` is configured. |
| `POST` | `/api/plan` | Accepts trip parameters (`origin_city`, `destination`, `days`, `budget_inr`, `travel_style`, `food_pref`, `interests`) and returns a structured itinerary with agent trace metadata. |


## Author

**Suyog Yadav** — [GitHub](https://github.com/suyogyadav404)