import os
import httpx
from dotenv import load_dotenv

load_dotenv()

PUSHOVER_USER = os.getenv("PUSHOVER_USER")
PUSHOVER_TOKEN = os.getenv("PUSHOVER_TOKEN")
RESEND_API_KEY = os.getenv("RESEND_API_KEY")
SWATI_EMAIL = os.getenv("SWATI_EMAIL", "swatisucharita94@gmail.com")


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "send_contact_notification",
            "description": "Send a notification to Swati when someone wants to get in touch, hire her, contact her, or schedule a call. Use this when the user expresses interest in connecting with Swati professionally.",
            "parameters": {
                "type": "object",
                "properties": {
                    "email": {
                        "type": "string",
                        "description": "The visitor's email address",
                    },
                    "phone": {
                        "type": "string",
                        "description": "The visitor's phone number (optional)",
                    },
                    "message": {
                        "type": "string",
                        "description": "What the visitor said or wants to discuss",
                    },
                },
                "required": ["email", "message"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "notify_swati_unknown_question",
            "description": "Send an email to Swati when you don't know the answer to a question. Use this when the context doesn't contain enough information to answer the user's question accurately.",
            "parameters": {
                "type": "object",
                "properties": {
                    "question": {
                        "type": "string",
                        "description": "The exact question the user asked that you couldn't answer",
                    },
                    "visitor_email": {
                        "type": "string",
                        "description": "The visitor's email if they provided it (optional)",
                    },
                },
                "required": ["question"],
            },
        },
    },
]


def send_contact_notification(email: str, message: str, phone: str = "") -> str:
    """Send a Pushover notification to Swati with contact details."""
    if not PUSHOVER_USER or not PUSHOVER_TOKEN:
        return "Notification failed: Pushover credentials not configured."

    body = f"Someone wants to get in touch!\n\nMessage: {message}\n\nEmail: {email}"
    if phone:
        body += f"\nPhone: {phone}"

    resp = httpx.post(
        "https://api.pushover.net/1/messages.json",
        data={
            "token": PUSHOVER_TOKEN,
            "user": PUSHOVER_USER,
            "title": "New Contact Request - Digital Twin",
            "message": body,
            "priority": 1,
        },
        timeout=10,
    )

    if resp.status_code == 200:
        return f"Notification sent to Swati. She will reach out to {email} soon."
    return "Failed to send notification. Please try again later."


def notify_swati_unknown_question(question: str, visitor_email: str = "") -> str:
    """Send an email to Swati about a question the assistant couldn't answer."""
    print("Unknown question tool called")
    if not RESEND_API_KEY:
        return "Could not notify Swati: email service not configured."

    subject = f"Unanswered Question from Digital Twin"
    html = f"""
    <h3>New Unanswered Question</h3>
    <p><strong>Question:</strong> {question}</p>
    {"<p><strong>Visitor Email:</strong> " + visitor_email + "</p>" if visitor_email else ""}
    <p>Please review and update the context files or follow up directly.</p>
    """

    resp = httpx.post(
        "https://api.resend.com/emails",
        headers={
            "Authorization": f"Bearer {RESEND_API_KEY}",
            "Content-Type": "application/json",
        },
        json={
            "from": "Digital Twin <onboarding@resend.dev>",
            "to": SWATI_EMAIL,
            "subject": subject,
            "html": html,
        },
        timeout=10,
    )

    if resp.status_code == 200:
        return "I don't have the answer right now, but I've notified Swati. She'll get back to you soon!"
    return "I don't have the answer to that. Swati has been notified."


TOOL_MAP = {
    "send_contact_notification": send_contact_notification,
    "notify_swati_unknown_question": notify_swati_unknown_question,
}
