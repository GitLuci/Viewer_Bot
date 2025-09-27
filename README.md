# Twitch Chat Viewer Bot

A Twitch chat interaction bot that uses AI agents to simulate human-like responses in a streamer's chat.

---

## 📖 Overview
This project is a Twitch chat viewer bot that monitors a streamer's chat and generates contextual responses using an AI agent.  
The bot simulates natural viewer interactions by analyzing chat history and stream topics to create appropriate messages.

---

## ✨ Features
- **Automated Chat Monitoring**: Uses Selenium to monitor Twitch chat in real-time  
- **AI-Powered Responses**: Generates contextual responses using CrewAI agents  
- **Natural Interaction**: Simulates human-like behavior with humor and game knowledge  
- **Easy Setup**: Automatic dependency installation and ChromeDriver configuration  
- **Headless Operation**: Can run in headless mode for server deployment  

---

## 📂 Project Structure
twitch-viewer-bot/
├── home.py # Main application file
├── agents/
│ └── agent.py # AI agent configuration
├── requirements.txt # Python dependencies
└── README.md # This file


---

## ⚙️ Requirements
- Python **3.7+**  
- Google Chrome browser  
- OpenAI API access (or compatible API)  

---

## 🛠️ Installation
1. Clone or download the project files  
2. Install Python dependencies:
   ```bash
   pip install selenium requests crewai
Set up environment variables:

```bash
export OPENAI_API_KEY="your-openai-api-key"
export OPENAI_BASE_URL_LINK="your-openai-api-base-url"  # Optional
export OPENAI_MODEL="your-preferred-model"  # Optional, defaults to gpt-3.5-turbo
```
🔧 Configuration
Edit the following variables in home.py to customize the bot:

python
Copiar código
streamer_name = "sacy"  # Change to target streamer
stream_topics = "-Valorant\n-Valorant champions\n-League of legends\n-Jogos"  # Update topics
max_messages = 10  # Chat history length for context
🚀 Usage
Run the bot with:
```bash
python home.py
```
The bot will:

Automatically check and install required dependencies

Download and configure ChromeDriver if needed

Launch a browser instance (headless by default)

Connect to the specified streamer's Twitch chat

Monitor chat messages and generate responses using the AI agent

⚙️ How It Works
🔍 Chat Monitoring
Uses Selenium WebDriver to access Twitch chat

Monitors messages in real-time

Maintains a rolling chat history (last 10 messages by default)

🤖 AI Response Generation
Uses CrewAI framework with customizable LLM backend

Analyzes chat context and stream topics

Generates natural, contextual responses

Simulates a knowledgeable viewer personality

🧩 Agent Configuration
The AI agent is configured with:

Role: Streamer viewer

Personality: Long-time viewer with good humor and game knowledge

Topics: Customizable based on stream content

Response style: Short, natural chat messages without formatting

🎛️ Customization
Modifying Behavior
Edit the agent's characteristics in agents/agent.py:


📜 Disclaimer
This project is for educational purposes. Users are responsible for complying with Twitch's Terms of Service and applicable laws. Excessive automation may result in account restrictions.

📄 License
This project is provided as-is for educational and research purposes.
