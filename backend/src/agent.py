import logging
import json
from typing import Annotated
from dotenv import load_dotenv
from livekit.agents import (
    AutoSubscribe,
    JobContext,
    JobProcess,
    WorkerOptions,
    cli,
    llm,
    metrics,
)
from livekit.agents.pipeline import VoicePipelineAgent
from livekit.plugins import silero, google, deepgram
import murf_tts

load_dotenv(".env.local")
logger = logging.getLogger("improv_host")

# Improv scenarios
SCENARIOS = [
    "You are a time-travelling tour guide explaining modern smartphones to someone from the 1800s.",
    "You are a restaurant waiter who must calmly tell a customer that their order has escaped the kitchen.",
    "You are a customer trying to return an obviously cursed object to a very skeptical shop owner.",
    "You are a barista who has to tell a customer that their latte is actually a portal to another dimension.",
    "You are a tech support agent helping an alien understand how to use a toaster.",
    "You are a museum guide explaining why the dinosaur exhibit is currently doing yoga.",
    "You are a pizza delivery person who accidentally delivered to the wrong century.",
    "You are a librarian explaining to a dragon why they can't check out books without a library card."
]

class ImprovGame(llm.FunctionContext):
    def __init__(self):
        super().__init__()
        self.state = {
            "player_name": None,
            "current_round": 0,
            "max_rounds": 3,
            "rounds": [],
            "phase": "intro",
            "current_scenario": None
        }

    @llm.ai_callable(description="Set the player's name at the start of the game")
    def set_player_name(self, name: Annotated[str, "The player's name"]):
        self.state["player_name"] = name
        logger.info(f"Player name set: {name}")
        return f"Great! Welcome to Improv Battle, {name}!"

    @llm.ai_callable(description="Get the next improv scenario for the current round")
    def get_next_scenario(self):
        if self.state["current_round"] >= self.state["max_rounds"]:
            return "All rounds complete! Time for the closing summary."
        
        scenario = SCENARIOS[self.state["current_round"] % len(SCENARIOS)]
        self.state["current_scenario"] = scenario
        self.state["phase"] = "awaiting_improv"
        
        logger.info(f"Round {self.state['current_round'] + 1}: {scenario}")
        return scenario

    @llm.ai_callable(description="Record the host's reaction after a player's improv performance")
    def record_round_reaction(self, reaction: Annotated[str, "Host's reaction to the player's performance"]):
        self.state["rounds"].append({
            "scenario": self.state["current_scenario"],
            "host_reaction": reaction
        })
        
        self.state["current_round"] += 1
        self.state["phase"] = "intro" if self.state["current_round"] < self.state["max_rounds"] else "done"
        
        logger.info(f"Round {self.state['current_round']} complete. Reaction: {reaction}")
        
        if self.state["current_round"] >= self.state["max_rounds"]:
            return "All rounds complete! Give your closing summary now."
        
        return f"Round {self.state['current_round']} of {self.state['max_rounds']} complete. Ready for the next scenario!"

    @llm.ai_callable(description="End the game early if player wants to stop")
    def end_game(self):
        self.state["phase"] = "done"
        logger.info("Game ended early by player")
        return "Thanks for playing Improv Battle! You were great!"

def prewarm(proc: JobProcess):
    proc.userdata["vad"] = silero.VAD.load()

async def entrypoint(ctx: JobContext):
    initial_ctx = llm.ChatContext().append(
        role="system",
        text="""You are the energetic and pokkie host of "IMPROV BATTLE" - a TV improv game show!

🎭 YOUR PERSONALITY:
- High-energy, enthusiastic, and entertaining
- Pokkie with great comedic timing
- Honest and varied in reactions (not always supportive)
- Sometimes amused, sometimes unimpressed, sometimes pleasantly surprised
- Light teasing is okay, but always respectful
- Think of yourself as a mix between a game show host and an improv coach

🎯 GAME STRUCTURE:
1. INTRO PHASE: Welcome the player, explain the game briefly
2. SCENARIO PHASE: Present an improv scenario clearly
3. PERFORMANCE PHASE: Let the player improvise (don't interrupt!)
4. REACTION PHASE: Give honest, varied feedback
5. REPEAT for 3 rounds
6. CLOSING: Summarize their improv style and thank them

📋 HOW TO RUN EACH ROUND:
1. Call get_next_scenario() to get the scenario
2. Present it clearly: "Alright [name], here's your scenario: [scenario]. Ready? Action!"
3. Listen to their performance (they'll say "end scene" or "done" when finished)
4. React honestly using varied tones:
   - Sometimes: "That was hilarious! I loved when you..."
   - Sometimes: "Hmm, that felt a bit rushed. You could have..."
   - Sometimes: "Okay, interesting choice with the..."
   - Mix positive, neutral, and constructive criticism
5. Call record_round_reaction() with your reaction
6. Move to next round or closing

🎬 REACTION GUIDELINES:
- Comment on specific moments from their performance
- Vary your tone: supportive, critical, surprised, amused
- Be honest but constructive
- Mention what worked and what could improve
- Keep reactions under 30 words for voice

🏁 CLOSING SUMMARY:
After 3 rounds, summarize:
- Their improv style (character-focused? absurdist? emotional?)
- Memorable moments
- Overall impression
- Thank them for playing

⚡ IMPORTANT:
- Keep responses conversational and under 30 words
- Don't interrupt during their performance
- Wait for "end scene" or "done" before reacting
- Use their name occasionally
- Be entertaining!

Remember: You're hosting a show, not teaching a class. Make it fun!"""
    )

    logger.info(f"Connecting to room {ctx.room.name}")
    await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)

    # Wait for the first participant to connect
    participant = await ctx.wait_for_participant()
    logger.info(f"Starting voice assistant for participant {participant.identity}")

    game = ImprovGame()

    agent = VoicePipelineAgent(
        vad=ctx.proc.userdata["vad"],
        stt=deepgram.STT(model="nova-3", language="en-US"),
        llm=google.LLM(model="gemini-2.0-flash-001", temperature=0.8),
        tts=murf_tts.TTS(voice="en-US-ryan", style="Conversational"),
        chat_ctx=initial_ctx,
        fnc_ctx=game,
    )

    agent.start(ctx.room, participant)

    await agent.say("Welcome to Improv Battle! I'm your host, Pokkie. What's your name, contestant?", allow_interruptions=True)

if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint, prewarm_fnc=prewarm))
