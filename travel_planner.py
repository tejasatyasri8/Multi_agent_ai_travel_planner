# A2A SDKs are evolving fast — check Google's docs for the latest package name.

import os, json, asyncio, httpx
from pydantic import BaseModel
from openai import OpenAI
import requests

from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

def serper_search(query: str):
    url = "https://google.serper.dev/search"

    payload = {
        "q": query,
        "num": 5
    }

    headers = {
        "X-API-KEY": os.getenv("SERPER_API_KEY"),
        "Content-Type": "application/json"
    }

    response = requests.post(url, json=payload, headers=headers)

    return response.json()
class AgentCard(BaseModel):
    name: str
    description: str
    skills: list[str]

flight_agent=AgentCard(
    name="FlightAgent",
    description="Find flights",
    skills=["find_flights",
            "compare_prices"]
)
Hotel_agent=AgentCard(
    name="HotelAgent",
    description="Find hotels",
    skills=["find_hotels",
            "compare_prices"]
)
weather_agent = AgentCard(
    name="WeatherAgent",
    description="You are a travel weather assistant.",
    skills=["get_weather_advice"]
)

final_planner_card = AgentCard(
    name="FinalPlannerAgent",
    description="You are a travel weather assistant. Use real search results and explain clearly.",
    skills=["create_final_plan"]
)
class A2AMessage(BaseModel):
    sender: str
    receiver: str
    intent: str  # e.g. 'find_flights'
    payload: dict #contains actual information needed like source,destination,date

trip_request = A2AMessage(
    sender="TravelPlanner",
    receiver="FlightAgent",
    intent="find_flights",
    payload={
        "source": "Hyderabad",
        "destination": "Goa",
        "date": "2026-07-15",
        "budget": "30000 INR"
    }
)
hotel_request = A2AMessage(
    sender="TravelPlanner",
    receiver="HotelAgent",
    intent="find_hotels",
    payload={
        "destination": "Goa",
        "check_in": "2026-07-15",
        "check_out": "2026-07-20",
        "budget": "30000 INR"
    }
)
weather_request = A2AMessage(
    sender="TravelPlanner",
    receiver="WeatherAgent",
    intent="get_weather_advice",
    payload={
        "destination": "Goa",
        "date": "2026-07-15"
    }
)



class BaseAgent:
    def __init__(self, card: AgentCard):
        self.card = card

    def ask_llm(self, prompt):

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": self.card.description
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response.choices[0].message.content
class FlightAgent(BaseAgent):

    def handle_message(self, message: A2AMessage):
        source = message.payload["source"]
        destination = message.payload["destination"]
        date = message.payload["date"]
        budget = message.payload["budget"]

        prompt = f"""
        You are a flight planning assistant.

        Source: {source}
        Destination: {destination}
        Date: {date}
        Budget: {budget}

        Give flight planning guidance only.
        Do not claim live prices or real-time availability.

        Output:
        1. Likely airlines/routes
        2. Best booking strategy
        3. Budget estimate range
        4. Fastest option guidance
        5. What user should verify before booking
        """

        return self.ask_llm(prompt)



class HotelAgent(BaseAgent):

    def handle_message(self, message: A2AMessage):
        destination = message.payload["destination"]
        check_in = message.payload["check_in"]
        check_out = message.payload["check_out"]
        budget = message.payload["budget"]

        prompt = f"""
        You are a hotel planning assistant.

        Destination: {destination}
        Check-in: {check_in}
        Check-out: {check_out}
        Budget: {budget}

        Give hotel planning guidance only.
        Do not claim live prices or real-time availability.

        Output:
        1. Best areas to stay
        2. Budget hotel type
        3. Mid-range hotel type
        4. Premium hotel type
        5. What user should verify before booking
        """

        return self.ask_llm(prompt)
class WeatherAgent(BaseAgent):

    def handle_message(self, message: A2AMessage):
        destination = message.payload["destination"]
        date = message.payload["date"]
        query = f"{destination} weather forecast {date} travel advice"

        search_data = serper_search(query)

        prompt = f"""
        Use the following real search results to give travel weather advice.

        Destination: {destination}
        Date: {date}

        Search Data:
        {search_data}

        Give:
        1. Expected weather guidance
        2. Clothes to pack
        3. Travel precautions
        4. Whether it is a good time to travel
        """

        return self.ask_llm(prompt)
flight_worker = FlightAgent(flight_agent)
hotel_worker = HotelAgent(Hotel_agent)
weather_worker = WeatherAgent(weather_agent)
class CoordinatorAgent:
    def __init__(self,agents:dict):
        self.agents=agents
    def route_message(self,message:A2AMessage):
      receiver=message.receiver
      for agent_name, agent_worker in self.agents.items():
        if receiver not in self.agents:
          return f"No agent found with name: {message.intent}"
      selected_agent=self.agents[receiver]
      return selected_agent.handle_message(message)

    def plan_trip(self,messages:list[A2AMessage]):
        results = {}

        for message in messages:
            result = self.route_message(message)
            results[message.intent] = result

        return results
class FinalPlannerAgent(BaseAgent):

    def handle_message(self, message: A2AMessage):

        flight_result = message.payload["flight_result"]
        hotel_result = message.payload["hotel_result"]
        weather_result = message.payload["weather_result"]

        prompt = f"""
        Create a final travel plan using these specialist outputs.

        FLIGHT OPTIONS:
        {flight_result}

        HOTEL OPTIONS:
        {hotel_result}

        WEATHER INFORMATION:
        {weather_result}

        Give:
        1. Trip Summary
        2. Best Flight Choice
        3. Best Hotel Choice
        4. Weather Considerations
        5. Packing Suggestions
        6. Day-wise Itinerary
        7. Final Travel Advice

        IMPORTANT:
        Use the weather information when creating the itinerary and packing suggestions.
        """

        return self.ask_llm(prompt)
final_planner_worker = FinalPlannerAgent(final_planner_card)

agents = {
    "FlightAgent": flight_worker,
    "HotelAgent": hotel_worker,
    "WeatherAgent": weather_worker
}

coordinator = CoordinatorAgent(agents)
messages = [
    trip_request,
    hotel_request,
    weather_request
]

results = coordinator.plan_trip(messages)

final_request = A2AMessage(
    sender="CoordinatorAgent",
    receiver="FinalPlannerAgent",
    intent="create_final_plan",
    payload={
        "flight_result": results["find_flights"],
        "hotel_result": results["find_hotels"],
        "weather_result": results["get_weather_advice"]
    }
)

final_plan = final_planner_worker.handle_message(final_request)

print("\n===== FINAL TRAVEL PLAN =====")
print(final_plan)