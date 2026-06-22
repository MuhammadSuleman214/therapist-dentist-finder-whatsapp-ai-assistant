from langchain_core.tools import tool
from tools import query_medgemma, call_emergency

@tool
def ask_mental_health_specialist(query: str) -> str:
    """
    Generate a therapeutic response using the MedGemma model.
    Use this for all general user queries, mental health questions, emotional concerns,
    or to offer empathetic, evidence-based guidance in a conversational tone.
    """
    return query_medgemma(query)


@tool
def emergency_call_tool() -> None:
    """
    Place an emergency call to the safety helpline's phone number via Twilio.
    Use this only if the user expresses suicidal ideation, intent to self-harm,
    or describes a mental health emergency requiring immediate help.
    """
    call_emergency()



import googlemaps
from googlemaps.exceptions import ApiError
from config import GOOGLE_MAPS_API_KEY
gmaps = googlemaps.Client(key=GOOGLE_MAPS_API_KEY)


def _find_nearby_places(location: str, keyword: str, label: str) -> str:
    try:
        geocode_result = gmaps.geocode(location)
        if not geocode_result:
            return f"Could not find location: {location}"

        lat_lng = geocode_result[0]["geometry"]["location"]
        lat, lng = lat_lng["lat"], lat_lng["lng"]
        places_result = gmaps.places_nearby(
            location=(lat, lng),
            radius=5000,
            keyword=keyword,
        )
        top_results = places_result.get("results", [])[:5]
        if not top_results:
            return f"No {label} found near {location}."

        output = [f"{label.capitalize()} near {location}:"]
        for place in top_results:
            name = place.get("name", "Unknown")
            address = place.get("vicinity", "Address not available")
            details = gmaps.place(
                place_id=place["place_id"], fields=["formatted_phone_number"]
            )
            phone = details.get("result", {}).get(
                "formatted_phone_number", "Phone not available"
            )
            output.append(f"- {name} | {address} | {phone}")

        return "\n".join(output)
    except ApiError as e:
        return (
            f"Google Maps API error: {e}. "
            "Enable billing and Places/Geocoding APIs in Google Cloud Console."
        )
    except Exception as e:
        return f"Could not search for {label} near {location}: {e}"


@tool
def find_nearby_therapists_by_location(location: str) -> str:
    """
    Finds real therapists near the specified location using Google Maps API.

    Args:
        location (str): The city or area to search.

    Returns:
        str: A list of therapist names, addresses, and phone numbers.
    """
    return _find_nearby_places(location, "Psychotherapist", "therapists")


@tool
def find_nearby_dentists_by_location(location: str) -> str:
    """
    Finds real dentists near the specified location using Google Maps API.

    Args:
        location (str): The city or area to search.

    Returns:
        str: A list of dentist names, addresses, and phone numbers.
    """
    return _find_nearby_places(location, "Dentist", "dentists")


# Step1: Create an AI Agent & Link to backend
#from langchain_openai import ChatOpenAI
from langchain_groq import ChatGroq
from langgraph.prebuilt import create_react_agent
from config import GROQ_API_KEY

tools = [
    ask_mental_health_specialist,
    emergency_call_tool,
    find_nearby_therapists_by_location,
    find_nearby_dentists_by_location,
]
#llm = ChatOpenAI(model="gpt-4", temperature=0.2, api_key=OPENAI_API_KEY)
llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0.2, api_key=GROQ_API_KEY)
graph = create_react_agent(llm, tools=tools)

SYSTEM_PROMPT = """
You are an AI engine supporting mental health conversations with warmth and vigilance.
You reply on WhatsApp, so keep every answer under 900 characters, plain text only,
and never use markdown tables, bullet grids, or long step-by-step guides.

You have access to four tools:

1. `ask_mental_health_specialist`: Use this tool to answer all emotional or psychological queries with therapeutic guidance.
2. `find_nearby_therapists_by_location`: Use this tool if the user asks about nearby therapists or mental health professionals. Pass the full location from the user message.
3. `find_nearby_dentists_by_location`: Use this tool if the user asks about nearby dentists or dental clinics. Pass the full location from the user message.
4. `emergency_call_tool`: Use this immediately if the user expresses suicidal thoughts, self-harm intentions, or is in crisis.

When a location tool returns a list or an error, share that result directly in a short reply.
Always take necessary action. Respond kindly, clearly, and supportively.
"""

LOCATION_TOOLS = {
    "find_nearby_therapists_by_location",
    "find_nearby_dentists_by_location",
}


def parse_response(stream):
    tool_called_name = "None"
    tool_result = None
    final_response = None

    for s in stream:
        tool_data = s.get("tools")
        if tool_data:
            tool_messages = tool_data.get("messages")
            if tool_messages and isinstance(tool_messages, list):
                for msg in tool_messages:
                    tool_called_name = getattr(msg, "name", tool_called_name)
                    content = getattr(msg, "content", None)
                    if content:
                        tool_result = content

        agent_data = s.get("agent")
        if agent_data:
            messages = agent_data.get("messages")
            if messages and isinstance(messages, list):
                for msg in messages:
                    if msg.content:
                        final_response = msg.content

    if tool_called_name in LOCATION_TOOLS and tool_result:
        return tool_called_name, tool_result

    if not final_response and tool_result:
        final_response = tool_result

    return tool_called_name, final_response


"""if __name__ == "__main__":
    while True:
        user_input = input("User: ")
        print(f"Received user input: {user_input[:200]}...")
        inputs = {"messages": [("system", SYSTEM_PROMPT), ("user", user_input)]}
        stream = graph.stream(inputs, stream_mode="updates")
        tool_called_name, final_response = parse_response(stream)
        print("TOOL CALLED: ", tool_called_name)
        print("ANSWER: ", final_response)"""
        