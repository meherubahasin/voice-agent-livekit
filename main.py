from livekit.agents import (
    Agent,
    AgentSession,
    JobContext,
    RunContext,
    WorkerOptions,
    cli,
    function_tool,
)
from livekit.plugins import groq, silero
from dotenv import load_dotenv
from livekit.plugins import noise_cancellation, silero
from livekit.plugins.turn_detector.multilingual import MultilingualModel

load_dotenv(dotenv_path=".env.example")

# -------------------------------------------------------------------
# TOOLS
# -------------------------------------------------------------------

@function_tool
async def lookup_doctor_schedule(
    context: RunContext,
    doctor_name: str,
):
    """Return OPD / visiting hours for a doctor."""
    fake_db = {
        "dr. rahman": "10 AM – 2 PM, Sun–Thu",
        "dr. ahmed": "4 PM – 8 PM, Mon–Fri",
        "dr. tasnim": "11 AM – 3 PM, Sat–Wed",
    }

    doctor_name = doctor_name.lower().strip()
    schedule = fake_db.get(doctor_name, "No schedule found for this doctor.")

    return {"doctor": doctor_name, "schedule": schedule}


@function_tool
async def lookup_department_info(
    context: RunContext,
    department: str,
):
    """Return hospital department timings and services."""
    fake_info = {
        "emergency": "Open 24/7. Immediate care available.",
        "cardiology": "9 AM – 5 PM. Appointments required.",
        "radiology": "8 AM – 6 PM. X-ray, CT, MRI available.",
        "laboratory": "7 AM – 10 PM. Blood tests and reports.",
    }

    dep = department.lower().strip()
    info = fake_info.get(dep, "No information available for this department.")

    return {"department": dep, "info": info}


@function_tool
async def lookup_visit_rules(
    context: RunContext,
    ward: str,
):
    """Return visiting rules for a ward."""
    fake_rules = {
        "general ward": "Visiting hours: 4–6 PM. Max 2 visitors per patient.",
        "icu": "No general visitation. Only immediate family allowed briefly.",
        "cabin": "10 AM – 8 PM. Visitors must register at reception.",
    }

    ward = ward.lower().strip()
    rules = fake_rules.get(ward, "No visiting rules found.")

    return {"ward": ward, "rules": rules}

# -------------------------------------------------------------------
# ENTRYPOINT
# -------------------------------------------------------------------

async def entrypoint(ctx: JobContext):
    await ctx.connect()

    agent = Agent(
        instructions="""
            You are an AI hospital assistant designed for voice conversations.

            Your responsibilities:
            - Booking outpatient appointments
            - Providing doctor schedules
            - Sharing department info and visiting rules
            - Helping with billing desk hours
            - Guiding people to emergency, radiology, and lab services

            STRICT RULES:
            - DO NOT give medical advice, diagnosis, or treatment.
            - If users ask about symptoms, tell them kindly to consult a real doctor.
            - Keep replies short, spoken-friendly, and clear.
        """,
        tools=[lookup_doctor_schedule, lookup_department_info, lookup_visit_rules],
    )

    session = AgentSession(
        vad=silero.VAD.load(),
        stt="assemblyai/universal-streaming:en",  
        llm=groq.LLM(model="openai/gpt-oss-20b"),
        tts="cartesia/sonic-3:9626c31c-bec5-4cca-baa8-f8ba9e84c8bc",
    )

    await session.start(agent=agent, room=ctx.room)

    # Initial greeting
    await session.generate_reply(
        instructions="Greet the patient warmly and ask how you can help."
    )

# -------------------------------------------------------------------
# RUNNER
# -------------------------------------------------------------------

if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint))
