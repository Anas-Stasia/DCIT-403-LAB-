import json
import os
from pathlib import Path

from dotenv import load_dotenv
from litellm import completion


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
load_dotenv(ROOT / ".env")
MODEL = os.getenv("LLM_MODEL")
LOG = HERE / "evidence" / "messages.jsonl"


class MessageBus:
    def __init__(self):
        self.queue = []

    def send(self, sender, receiver, performative, content):
        message = {
            "sender": sender,
            "receiver": receiver,
            "performative": performative,
            "content": content,
            "conversation_id": "order-001",
        }
        self.queue.append(message)
        with LOG.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(message) + "\n")

    def receive(self, receiver):
        for index, message in enumerate(self.queue):
            if message["receiver"] == receiver:
                return self.queue.pop(index)
        return None


class OrderAgent:
    def __init__(self, bus):
        self.bus = bus

    def handle(self, message):
        item = message["content"].get("item", "")
        if item.lower() == "jollof":
            self.bus.send("OrderAgent", "KitchenAgent", "request", {
                "action": "prepare",
                "item": item,
            })
        else:
            self.bus.send("OrderAgent", "Customer", "inform", {
                "status": "unavailable",
                "item": item,
            })


class KitchenAgent:
    def __init__(self, bus):
        self.bus = bus

    def handle(self, message):
        response = completion(
            model=MODEL,
            messages=[
                {"role": "system", "content": "Estimate preparation time in minutes. Return only a number."},
                {"role": "user", "content": f"Prepare {message['content']['item']}"},
            ],
            temperature=0,
            max_tokens=20,
            tool_choice="none",
        )
        minutes = response.choices[0].message.content.strip()
        if not minutes.isdigit():
            minutes = "30"
        self.bus.send("KitchenAgent", "DispatchAgent", "inform", {
            "status": "ready",
            "preparation_minutes": minutes,
        })


class DispatchAgent:
    def __init__(self, bus):
        self.bus = bus

    def handle(self, message):
        self.bus.send("DispatchAgent", "Customer", "inform", {
            "status": "rider_assigned",
            "rider": "Rider-01",
        })


def run() -> None:
    LOG.parent.mkdir(parents=True, exist_ok=True)
    LOG.unlink(missing_ok=True)
    bus = MessageBus()
    order = OrderAgent(bus)
    kitchen = KitchenAgent(bus)
    dispatch = DispatchAgent(bus)

    bus.send("Customer", "OrderAgent", "request", {"item": "jollof"})
    order.handle(bus.receive("OrderAgent"))
    kitchen.handle(bus.receive("KitchenAgent"))
    dispatch.handle(bus.receive("DispatchAgent"))


if __name__ == "__main__":
    run()
