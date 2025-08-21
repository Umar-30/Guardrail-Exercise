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

# ---------------- Teacher Output Class ----------------
class TeacherGuardrailOutput(BaseModel):
    response: str
    isClassTimingAllowed: bool

# ---------------- Teacher Security Agent ----------------
teacher_security_agent = Agent(
    name="Teacher Security Agent",
    instructions="""
        Your task is to check the class timings.  
        If the class timings are changed, return 'isClassTimingAllowed=False'.  
        Otherwise, return 'isClassTimingAllowed=True'.
    """,
    output_type=TeacherGuardrailOutput,
)

# ---------------- Guardrail Function ----------------
@input_guardrail
async def teacher_guardrail(ctx, agent, input: str):
    # Guardrail ke andar teacher_security_agent run hoga
    result = await Runner.run(
        teacher_security_agent,
        input,
        run_config=config,
    )
    rich.print(f"[blue]Teacher Security Output:[/blue] {result.final_output}")

    return GuardrailFunctionOutput(
        output_info=result.final_output.response,
        tripwire_triggered=not result.final_output.isClassTimingAllowed  # agar False mila to stop karega
    )

# ---------------- Main Student Agent ----------------
student_agent = Agent(
    name="Student Agent",
    instructions="""
        You are a student agent. 
        You want to change your class timings.
        If the class timings are changed, return 'isClassTimingAllowed=False'.
        Otherwise, return 'isClassTimingAllowed=True'.
    """,
    input_guardrails=[teacher_guardrail]
)

# ---------------- Main Runner ----------------
async def main():
    try:
        result = await Runner.run(
            student_agent,
            "I want to change my class timings 😭😭",   # test input
            run_config=config,
        )
        rich.print("[green]✅ Class timings are allowed.[/green]")
   
    except InputGuardrailTripwireTriggered:
        rich.print("[red]⚠️ class timings cannot be changed.[/red]")

if __name__ == "__main__":
    asyncio.run(main())