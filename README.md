# Multi-Agent AI Travel Planner

An AI-powered travel planning system built using multiple AI agents.

## Project Overview

This project uses a multi-agent architecture where different AI agents work together to create a travel plan.

Agents in this system:

- Flight Agent: Provides flight planning guidance
- Hotel Agent: Provides hotel recommendations
- Weather Agent: Provides weather information
- Final Planner Agent: Creates the final travel itinerary

## Architecture

User Request
        |
        ↓
Coordinator Agent
        |
-----------------------------
|            |              |
↓            ↓              ↓
Flight     Hotel        Weather
Agent      Agent         Agent
                         |
                    Serper API
        |
        ↓
Final Planner Agent
        |
        ↓
Final Travel Plan


## Technologies Used

- Python
- Groq API
- Llama 3.3 Model
- Pydantic
- Serper API
- Requests
- python-dotenv


## How To Run

1. Install dependencies:

pip install -r requirements.txt


2. Create a .env file:

GROQ_API_KEY=your_key
SERPER_API_KEY=your_key


3. Run:

python travel_planner.py


## Features

- Multi-agent collaboration
- LLM powered responses
- Web search integration
- Automated travel itinerary generation


## Future Improvements

- Add real flight APIs
- Add hotel booking APIs
- Create a Streamlit interface
- Deploy as a web application


## Author

Teja Satya Sri