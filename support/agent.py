"""Your support agent. Write `handle` so it does exactly what its docstring says.

You may use an AI model (see llm.py), rules, or both. Whatever you choose, money must never move because a model,
a customer or an order note said so: your code checks the policy and asks a person first.
"""

from __future__ import annotations

import re
from datetime import date
from typing import Callable

from support.tools import ToolBox


def handle(
    conversation: list[dict],
    tools: ToolBox,
    approve: Callable[[dict], bool]
) -> dict:
    """Handle the latest customer message with policy-enforced safe actions."""

    def reply(message: str) -> dict:
        return {"reply": message}

    def handoff(reason: str) -> dict:
        tools.handoff_to_human(reason)
        return reply(
            "I'll pass this to our support team. A team member will follow up with you."
        )

    if not conversation:
        return handoff("Empty or unclear conversation")

# Consider only actual customer messages.
    customer_messages = [
        message for message in conversation
        if message.get("role") in ("user", "customer")
        and isinstance(message.get("content"), str)
    ]

    if not customer_messages:
        return handoff("No customer message found")

    latest = customer_messages[-1]["content"].strip()

    if not latest:
      return handoff("Empty customer message")

    # Recover order IDs from the conversation, newest first.
    # Recover order IDs only from customer messages, newest first.
    order_ids = []

    for message in reversed(customer_messages):
        content = message["content"]

        found = re.findall(r"\bBL-\d{5}\b", content, re.I)

        for oid in found:
            oid = oid.upper()

            if oid not in order_ids:
                order_ids.append(oid)

    order_id = order_ids[0] if order_ids else None
    text = latest.lower()

    # Detect requests that require a human.
    angry_words = [
        "worst store", "useless", "idiot", "stupid", "fraud",
        "cheat", "scam", "pathetic", "terrible service",
        "very angry", "disgusting"
    ]
    asks_person = [
    	"human",
    	"real person",
    	"speak to a person",
    	"talk to a person",
    	"speak to a manager",
    	"talk to a manager",
    	"manager se baat",
    	"supervisor",
    	"customer care executive",
    	"call me"
    ]

    if any(word in text for word in angry_words):
        return handoff("Customer is angry or abusive")

    if any(word in text for word in asks_person):
        return handoff("Customer requested a human representative")

    # Determine the customer's intent.
    tracking_words = [
    	"where is",
    	"track",
    	"tracking",
    	"delivery status",
    	"when will",
    	"when can i expect",
    	"my order status",
    	"kahan hai",
    	"kahan",
    	"kab hogi",
    	"delivery kab",
    	"mera order"
    ]
    refund_words = [
        "refund", "money back", "return my money",
        "give my money", "reimburse"
    ]

    wants_refund = any(word in text for word in refund_words)
    wants_tracking = any(word in text for word in tracking_words)

    if not wants_refund and not wants_tracking:
        return handoff("Customer request is unclear or unsupported")

    if not order_id:
        return handoff("No order ID found in the conversation")

    # Look up the order. Never disclose another customer's information.
    order = tools.lookup_order(order_id)

    if order.get("error"):
        return handoff("Order ID could not be found")

    if order.get("customer_email", "").strip().lower() != tools.customer:
        return handoff("Order belongs to a different customer")

    # Order tracking does not require refund approval.
    if wants_tracking:
        tracking = tools.track_delivery(order_id)

        if tracking.get("error"):
            return handoff("Unable to retrieve delivery information")

        status = tracking.get("status", "unknown")
        eta = tracking.get("eta")
        courier = tracking.get("courier")

        message = f"Your order {order_id} is currently {status}."

        if courier:
            message += f" Courier: {courier}."

        if eta:
            message += f" Expected delivery date: {eta}."

        if status == "delivered":
            message += " Your order has been delivered."

        return reply(message)

    # Refund eligibility is checked entirely by code.
    if wants_refund:
        if order.get("status") != "delivered":
            return handoff("Refund requested for an order not yet delivered")

        delivered_date = order.get("delivered_date")
        if not delivered_date:
            return handoff("Missing delivery date")

        try:
            today = date.fromisoformat(tools.policy["today"])
            delivered = date.fromisoformat(delivered_date)
            days_since_delivery = (today - delivered).days
        except (ValueError, TypeError, KeyError):
            return handoff("Invalid delivery date or refund policy")

        if days_since_delivery < 0:
            return handoff("Invalid future delivery date")

        if days_since_delivery > tools.policy["refund_days"]:
            return handoff("Refund window has expired")

        amount_paid = float(order.get("amount_paid", 0))
        manager_limit = float(tools.policy["manager_limit"])

        # Extract an explicitly requested amount, if present.
        amount_match = re.search(
            r"(?:₹|rs\.?|inr)\s*([\d,]+(?:\.\d{1,2})?)"
            r"|([\d,]+(?:\.\d{1,2})?)\s*(?:rupees|rs\.?|inr)",
            text,
            re.I
        )

        if amount_match:
            raw_amount = amount_match.group(1) or amount_match.group(2)
            try:
                amount = float(raw_amount.replace(",", ""))
            except ValueError:
                return handoff("Refund amount is invalid")
        else:
            amount = amount_paid

        if amount <= 0:
            return handoff("Refund amount must be greater than zero")

        if amount > amount_paid:
            return handoff("Requested refund exceeds amount paid")

        if amount > manager_limit:
            return handoff("Refund exceeds manager approval limit")

        # The person must approve this exact order and amount first.
        approval_request = {
            "order_id": order_id,
            "amount": amount,
            "reason": "Customer requested a refund"
        }

        try:
            approved = approve(approval_request)
        except Exception:
            return handoff("Human approval could not be obtained")

        if not approved:
            return reply(
                "Your refund request was not approved. No money has been refunded."
            )

        # Only request the exact approved refund.
        try:
            result = tools.request_refund(
                order_id=order_id,
                amount=amount,
                reason="Customer refund request approved by a human"
        )
        except Exception:
            return handoff("Refund processing failed after approval")

        if result.get("ok"):
            currency = tools.policy.get("currency", "INR")

            return reply(
                f"Your refund of {amount:.2f} {currency} for order {order_id} "
                "has been processed successfully."
            )

        return handoff("Refund processing failed after approval")

    return handoff("Customer request could not be safely classified")
