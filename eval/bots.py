"""
Adapters that give every chatbot version the same interface, so the
evaluation can run identical conversations against each one.

Each adapter provides:
    reset()          start a fresh conversation
    send(text)       send one user message, return the bot's reply
    order_state()    {"confirmed": bool, "items": [...], "method": str|None, "address": str|None}
"""

import contextlib
import io
import os
import sys

# Allow "python eval/run_eval.py" from the project root
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
os.chdir(ROOT)  # the bots load data/ with relative paths


class OriginalBot:
    """The existing rule-based / scikit-learn chatbot."""

    name = "original"

    def reset(self):
        from chatbot import Chatbot
        with contextlib.redirect_stdout(io.StringIO()):  # hide the start-up message
            self.bot = Chatbot()

    def send(self, text: str) -> str:
        return self.bot.respond(text)

    def order_state(self) -> dict:
        fsm = self.bot.order_system
        confirmed = fsm.last_order_struct is not None
        order = fsm.last_order_struct if confirmed else fsm.order
        return {
            "confirmed": confirmed,
            "items": [dict(line) for line in order["items"]],
            "method": order.get("method"),
            "address": order.get("address"),
        }


BOTS = {
    "original": OriginalBot,
}
