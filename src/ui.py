import time

from rich.align import Align
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.text import Text
from rich.theme import Theme

try:
    from prompt_toolkit import PromptSession
    from prompt_toolkit.styles import Style
except ImportError:
    PromptSession = None
    Style = None


cli_theme = Theme({
    "prompt": "bold blue",
    "system.info": "dim",
    "tool.call": "dim cyan",
    "tool.success": "dim green",
})

console = Console(theme=cli_theme)

if PromptSession:
    session = PromptSession(style=Style.from_dict({"prompt": "ansiblue bold"}))
else:
    session = None


def display_splash_screen():
    title = Text("MISSION CONTROL AI", justify="center", style="bold blue")
    subtitle = Text("ConnectSat - Comunicacao e Inclusao Digital", justify="center", style="dim")

    splash_panel = Panel(
        Align.center(title + Text("\n") + subtitle),
        border_style="blue",
        padding=(1, 4),
        title="[System Online]",
        title_align="left",
        subtitle="[v1.2.0]",
        subtitle_align="right"
    )

    console.print(splash_panel)
    console.print("System initialized. Type /help for options or /exit to quit.", style="system.info", justify="center")
    console.print()


def show_alert(alert_type, message, analysis):
    title = f"AI Alert Analysis - {alert_type.upper()}"
    console.print()
    console.print(Panel(Markdown(analysis), title=title, border_style="red"))
    console.print()


def show_help():
    console.print("""
Commands:
  /help              - Display this manual
  /status            - Show current telemetry snapshot
  /scenario normal   - Restore normal mission conditions
  /scenario power    - Force low battery and economy mode
  /scenario thermal  - Force transponder overheating
  /scenario link     - Force latency, throughput and beam steering issues
  /scenario antenna  - Force phased-array antenna degradation
  /clear             - Reinitialize display and AI context
  /exit              - Terminate connection
""", style="system.info")


def show_ai_response(text):
    console.print()
    console.print(Markdown(text))
    console.print()


def show_status(text):
    console.print()
    console.print(Panel(text, title="Telemetry", border_style="blue"))
    console.print()


def update_tool_status(status_display, tool_name, status):
    if status == "thinking":
        status_display.update("[tool.call]Thinking with Ollama Cloud...[/tool.call]")
        return

    if status == "using":
        status_display.update(f"[tool.call]Using tool: {tool_name}...[/tool.call]")
        time.sleep(0.6)
    else:
        status_display.update(f"[tool.success]Used tool: {tool_name}[/tool.success]")
        time.sleep(0.6)


def read_user_input():
    if session:
        return session.prompt("> ")

    console.print("> ", style="prompt", end="")
    return input()


def run_cli(engine):
    display_splash_screen()
    engine.start_simulation(on_alert=show_alert)

    while True:
        try:
            user_input = read_user_input()

            if not user_input.strip():
                continue

            command = user_input.strip().lower()

            if command in ["/exit", "/quit"]:
                console.print("Session terminated.", style="system.info")
                break

            if command == "/help":
                show_help()
                continue

            if command == "/status":
                show_status(engine.status_snapshot())
                continue

            if command.startswith("/scenario"):
                parts = command.split(maxsplit=1)
                scenario_name = parts[1] if len(parts) > 1 else "normal"
                show_status(engine.apply_scenario(scenario_name))
                continue

            if command == "/clear":
                engine.reset()
                display_splash_screen()
                continue

            with console.status("[tool.call]Thinking...[/tool.call]", spinner="dots") as status:
                response = engine.answer(
                    user_input,
                    on_tool=lambda name, state: update_tool_status(status, name, state)
                )

            show_ai_response(response)

        except KeyboardInterrupt:
            console.print("\n^C", style="system.info")
            continue
        except EOFError:
            console.print("\nSession terminated.", style="system.info")
            break
