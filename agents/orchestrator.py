from google.adk.agents import LoopAgent

from agents.painter import painter_agent
from agents.critic import critic_agent


drawing_loop = LoopAgent(
    name="drawing_loop",
    description="Iteratively creates and improves a drawing.",
    sub_agents=[
        painter_agent,
        critic_agent,
    ],
    max_iterations=30,
)