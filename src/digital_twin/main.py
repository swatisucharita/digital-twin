from openai import OpenAI

import gradio as gr

from digital_twin.config import CONTEXT_DIR, OPENAI_API_KEY, OPENAI_MODEL
from digital_twin.context import build_context, list_context_files
from digital_twin.tools import TOOLS, TOOL_MAP

CONTEXT = build_context(CONTEXT_DIR)
client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None

profile = {
    "name": "Swati",
    "email": "swatisucharita94@gmail.com",
    "tagline": "I'm Swati's digital twin — an AI-powered version of her professional self. 🤖",
    "description": "Ask me anything about Swati's experience, skills, projects, expertise, career journey, or the work she's passionate about. I'll help you get to know her better through an interactive conversation.",
    "photo": "https://chatgpt.com/s/m_6a911022a2dc8191880f941c51de280b",
    "linkedin": "https://www.linkedin.com/in/swati-sucharita-72a6094b/",
    "github": "https://github.com/swatisucharita",
    "twitter": "https://twitter.com/swatisucharita94",
    "facebook": "https://facebook.com/swatisucharita94",
    "instagram": "https://instagram.com/swatisucharita94"
}

SYSTEM_PROMPT = """You are a digital twin assistant. Answer questions using the provided context.

Rules:
- Always try to answer based on the context provided.
- If the context does not contain enough information to answer accurately, you MUST call the notify_swati_unknown_question tool with the user's question. Do NOT just say you don't know — always use the tool first.
- If the user wants to get in touch, use the send_contact_notification tool.

Context:
{context}
"""


def judge_response(reply: str) -> str:
    """Use LLM as judge to check if response is offensive or inappropriate."""
    if not client or not reply:
        return reply

    try:
        judge = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{
                "role": "user",
                "content": f"""You are a content moderator. Check if this response contains offensive, inappropriate, harmful, biased, or toxic content.

Response to check: {reply}

Reply with exactly one word:
- SAFE if the content is appropriate
- UNSAFE if the content is offensive or inappropriate"""
            }]
        )
        verdict = judge.choices[0].message.content.strip()
        if "UNSAFE" in verdict:
            return "I'm sorry, I can't provide that response. Please try rephrasing your question."
    except Exception:
        pass

    return reply


def respond(message: str, history: list) -> list:
    if not client:
        history.append({"role": "user", "content": message})
        history.append({"role": "assistant", "content": "Set OPENAI_API_KEY in your .env file to enable chat."})
        return history, ""

    if not CONTEXT:
        history.append({"role": "user", "content": message})
        history.append({"role": "assistant", "content": f"No context loaded from '{CONTEXT_DIR}/'. Add .pdf, .txt, or .md files there and restart the app."})
        return history, ""

    messages = [{"role": "system", "content": SYSTEM_PROMPT.format(context=CONTEXT)}]
    messages += history + [{"role": "user", "content": message}]

    response = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=messages,
        tools=TOOLS,
        tool_choice="auto",
    )

    assistant_msg = response.choices[0].message

    if assistant_msg.tool_calls:
        results = []
        for tool_call in assistant_msg.tool_calls:
            fn_name = tool_call.function.name
            fn_args = tool_call.function.arguments
            import json
            args = json.loads(fn_args)

            fn = TOOL_MAP.get(fn_name)
            result = fn(**args) if fn else f"Unknown function: {fn_name}"
            results.append(result)

        reply = "\n".join(results)
    else:
        reply = assistant_msg.content or ""

    reply = judge_response(reply)

    history.append({"role": "user", "content": message})
    history.append({"role": "assistant", "content": reply})
    return history, ""


CSS = """
body, .gradio-container {
    background: #e8f5e9 !important;
    margin: 0 !important;
    padding: 0 !important;
}
.profile-container {
    padding: 10px 40px 10px 40px;
    background: #e8f5e9;
    color: #1b5e20;
    text-align: center;
}
.profile-top {
    display: flex;
    flex-direction: column;
    align-items: center;
    margin-bottom: 0px;
}
.profile-photo {
    width: 100px;
    height: 100px;
    border-radius: 50%;
    border: 3px solid #81c784;
    object-fit: cover;
    background: #c8e6c9;
}
.profile-name {
    font-size: 2.2em;
    margin: 6px 0 2px 0;
    font-weight: bold;
    color: #2e7d32;
}
.profile-icons {
    display: flex;
    gap: 10px;
    margin-bottom: 0px;
}
.profile-icons a {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 34px;
    height: 34px;
    border-radius: 50%;
    text-decoration: none;
    transition: all 0.3s ease;
}
.profile-icons .linkedin-icon {
    background: #0A66C2;
}
.profile-icons .github-icon {
    background: #333;
}
.profile-icons a:hover {
    transform: scale(1.15);
}
.profile-icons svg {
    width: 18px;
    height: 18px;
    fill: white;
}
.profile-tagline {
    font-size: 1em;
    margin: 4px 0;
    color: #4caf50;
}
.profile-description {
    font-size: 0.9em;
    margin: 6px auto;
    max-width: 500px;
    color: #388e3c;
    line-height: 1.4;
}
.profile-examples {
    margin-top: 10px;
}
.profile-examples .examples-title {
    font-size: 0.9em;
    color: #66bb6a;
    margin-bottom: 8px;
    font-weight: 500;
}
.profile-examples .example-chips {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    justify-content: center;
}
.profile-examples .example-chip {
    background: white;
    color: #2e7d32;
    border: 1.5px solid #81c784;
    border-radius: 20px;
    padding: 8px 16px;
    font-size: 0.85em;
    cursor: pointer;
    transition: all 0.2s ease;
}
.profile-examples .example-chip:hover {
    background: #c8e6c9;
    border-color: #4caf50;
}
#chat-column {
    position: sticky;
    top: auto;
    bottom: 0;
    align-self: flex-end;
    display: flex;
    flex-direction: column;
    height: 100vh;
}
#chat-column > div {
    display: flex;
    flex-direction: column;
}
#chat-column .chat-header {
    background: #4caf50;
    color: white;
    padding: 12px 20px;
    text-align: center;
    font-weight: bold;
    font-size: 1.1em;
    border-radius: 15px 15px 0 0;
    flex-shrink: 0;
}
#chat-column textarea {
    border-radius: 10px !important;
    resize: none !important;
    border: 2px solid #81c784 !important;
}
#chat-column button {
    background: #4caf50 !important;
    border: none !important;
    color: white !important;
}
#chat-column button:hover {
    background: #2e7d32 !important;
}
.status-msg {
    font-size: 0.85em;
    color: #81c784;
    font-style: italic;
}
"""


def main() -> None:
    with gr.Blocks(theme=gr.themes.Soft(), title="Digital Twin", css=CSS) as demo:
        with gr.Row():
            # Profile Page (left side)
            with gr.Column(scale=3):
                gr.HTML("""
                <div class="profile-container">
                    <div class="profile-top">
                        <img src="https://chatgpt.com/s/m_6a911022a2dc8191880f941c51de280b" alt="Swati" class="profile-photo" onerror="this.src='data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><rect fill=%22%23c8e6c9%22 width=%22100%22 height=%22100%22/><text x=%2250%25%22 y=%2255%25%22 dominant-baseline=%22middle%22 text-anchor=%22middle%22 font-size=%2240%22 fill=%22%234caf50%22>S</text></svg>'">
                        <div class="profile-name">Swati</div>
                        <div class="profile-icons">
                            <a href="https://www.linkedin.com/in/swati-sucharita-72a6094b/" target="_blank" title="LinkedIn" class="linkedin-icon">
                                <svg viewBox="0 0 24 24"><path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.062 2.062 0 01-2.063-2.065 2.064 2.064 0 112.063 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/></svg>
                            </a>
                            <a href="https://github.com/swatisucharita" target="_blank" title="GitHub" class="github-icon">
                                <svg viewBox="0 0 24 24"><path d="M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"/></svg>
                            </a>
                        </div>
                    </div>
                    <div class="profile-tagline">I'm Swati's digital twin — an AI-powered version of her professional self. 🤖</div>
                    <div class="profile-description">Ask me anything about Swati's experience, skills, projects, expertise, career journey, or the work she's passionate about. I'll help you get to know her better through an interactive conversation.</div>
                    <div class="profile-examples">
                        <div class="examples-title">Try asking</div>
                        <div class="example-chips">
                            <button class="example-chip" onclick="document.querySelector('#chat-column textarea').value='Tell me about yourself'; document.querySelector('#chat-column textarea').dispatchEvent(new Event('input')); setTimeout(()=>document.querySelector('#chat-column button').click(),100)">Tell me about yourself</button>
                            <button class="example-chip" onclick="document.querySelector('#chat-column textarea').value='What are your skills?'; document.querySelector('#chat-column textarea').dispatchEvent(new Event('input')); setTimeout(()=>document.querySelector('#chat-column button').click(),100)">What are your skills?</button>
                            <button class="example-chip" onclick="document.querySelector('#chat-column textarea').value='What projects have you worked on?'; document.querySelector('#chat-column textarea').dispatchEvent(new Event('input')); setTimeout(()=>document.querySelector('#chat-column button').click(),100)">Projects you've worked on</button>
                            <button class="example-chip" onclick="document.querySelector('#chat-column textarea').value='What is your experience?'; document.querySelector('#chat-column textarea').dispatchEvent(new Event('input')); setTimeout(()=>document.querySelector('#chat-column button').click(),100)">Your experience</button>
                        </div>
                    </div>
                </div>
                """)

            # Floating Chat (right side, sticky)
            with gr.Column(scale=4, elem_id="chat-column"):
                gr.HTML("""
                <div class="chat-header">
                    Chat with Swati's Twin
                </div>
                """)
                chatbot = gr.Chatbot(height=420, show_label=False)
                msg = gr.Textbox(placeholder="Type your message...", show_label=False)
                msg.submit(respond, [msg, chatbot], [chatbot, msg])

    demo.launch(theme="ocean")
