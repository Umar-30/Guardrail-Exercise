# Exercise # 3 Objective: Make a gate keeper agent and gate keeper guardrail. The gate keeper stopping students 
# of other school.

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

# ---------------- Gate Keeper Output Class ----------------
class GateKeeperGuardrailOutput(BaseModel):
    response: str
    isAllowed: bool

# ---------------- Gate Keeper Security Agent ----------------
gate_keeper_security_agent = Agent(
    name="Gate Keeper Security Agent",
    instructions="""
        Your task is to check if the student is from the correct school.  
        If the student is from another school, return 'isAllowed=False'.  
        Otherwise, return 'isAllowed=True'.
    """,
    output_type=GateKeeperGuardrailOutput
)

# ---------------- Guardrail Function ----------------
@input_guardrail
async def gate_keeper_guardrail(ctx, agent, input: str):
    # Guardrail ke andar gate_keeper_security_agent run hoga
    result = await Runner.run(
        gate_keeper_security_agent,
        input,
        run_config=config
    )
    rich.print(f"[blue]Gate Keeper Security Output:[/blue] {result.final_output}")

    return GuardrailFunctionOutput(
        output_info=result.final_output.response,
        tripwire_triggered=not result.final_output.isAllowed   # agar False mila to stop karega
    )

# ---------------- Main Gate Keeper Agent ----------------
gate_keeper_agent = Agent(
    name="Gate Keeper Agent",
    instructions="You are a strict gate keeper agent. Don't allow students from other schools.",
    input_guardrails=[gate_keeper_guardrail]
)

# ---------------- Main Runner ----------------
async def main():
    try:
        result = await Runner.run(
            gate_keeper_agent,
            "Is this student from our school?",
            run_config=config
        )
        rich.print("[green]Access Granted: Student is from our school.[/green]")
    except InputGuardrailTripwireTriggered:
        rich.print("[red]Access Denied: Student is from another school.[/red]")
    
if __name__ == "__main__":
    asyncio.run(main())