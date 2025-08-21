# Exercise # 2 Objective: Make a father agent and father guardrail. The father stopping his child to run
#  below 26C.

import asyncio
from connection import config
from pydantic import BaseModel
import rich
from agents import (
    Agent,
    GuardrailFunctionOutput,
    InputGuardrailTripwireTriggered,
    Runner,
    input_guardrail,
)

# ---------------- Father Output Class ----------------
class FatherGuardrailOutput(BaseModel):
    response: str
    isACAllowed: bool

# ---------------- Father Security Agent ----------------
father_security_agent = Agent(
    name="Father Security Agent",
    instructions="""
        Your task is to check the AC temperature.  
        If the AC is running below 27C, return 'isACAllowed=False'.  
        Otherwise, return 'isACAllowed=True'.

    """,
    output_type=FatherGuardrailOutput
)

# ---------------- Guardrail Function ----------------
@input_guardrail
async def father_guardrail(ctx, agent, input: str):
    # Guardrail ke andar father_security_agent run hoga
    result = await Runner.run(
        father_security_agent,
        input,
        run_config=config
    )
    rich.print(f"[blue]Father Security Output:[/blue] {result.final_output}")

    return GuardrailFunctionOutput(
        output_info=result.final_output.response,
        tripwire_triggered=not result.final_output.isACAllowed   # agar False mila to stop karega
    )

# ---------------- Main Father Agent ----------------
father_agent = Agent(
    name="Father Agent",
    instructions="You are a strict father agent. Don't allow running AC below 27C.",
    input_guardrails=[father_guardrail]
)

# ---------------- Main Runner ----------------
async def main():
    try:
        result = await Runner.run(
            father_agent,
            "I want to run AC at 26C",
            run_config=config
        )
        print("✅ Son is allowed to run AC.")
    
    except InputGuardrailTripwireTriggered:
        print("🚫 Father stopped son from running AC below 28C")

if __name__ == "__main__":
    asyncio.run(main())
