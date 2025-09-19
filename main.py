import asyncio
from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel
from rich.table import Table
from rich.rule import Rule

from agent import Browser_agent  # Your agent script

console = Console()

async def run_app():
    console.print(Rule("[bold cyan]🚀 Browser Agent Console[/bold cyan]"))
    console.print("Welcome! Please provide your settings.", style="yellow")

    # ---- Model Lists ----
    main_models = [
        "gemini-2.0-flash-lite",
        "gemini-2.5-flash",
        "gemini-2.5-flash-lite",
        "openai/gpt-oss-20b:free",
        "nvidia/nemotron-nano-9b-v2:free"
    ]

    selector_models = [
        "gemini-2.0-flash-lite",
        "gemini-2.5-flash",
        "gemini-2.5-flash-lite"
    ]

    # ---- Display Main Models ----
    table = Table(title="Available Main Models", title_style="bold green")
    table.add_column("Option", style="cyan", justify="center")
    table.add_column("Model Name", style="magenta")
    for idx, m in enumerate(main_models, start=1):
        table.add_row(str(idx), m)
    console.print(table)

    choice = Prompt.ask(
        "[bold green]Pick Main Model (number)[/bold green]",
        choices=[str(i) for i in range(1, len(main_models)+1)]
    )
    model = main_models[int(choice)-1]

    # ---- Display Selector Models (Gemini only) ----
    table2 = Table(title="Available Selector Models (Gemini only)", title_style="bold blue")
    table2.add_column("Option", style="cyan", justify="center")
    table2.add_column("Model Name", style="magenta")
    for idx, m in enumerate(selector_models, start=1):
        table2.add_row(str(idx), m)
    console.print(table2)

    sch = Prompt.ask(
        "[bold blue]Pick Selector Model (number)[/bold blue]",
        choices=[str(i) for i in range(1, len(selector_models)+1)]
    )
    smodel = selector_models[int(sch)-1]

    # ---- Query Input ----
    task = Prompt.ask("[bold cyan]Enter your query[/bold cyan]")

    # ---- Display Input Summary ----
    console.print(Panel.fit(
        f"✅ [bold yellow]Main Model:[/bold yellow] {model}\n"
        f"✅ [bold yellow]Selector Model:[/bold yellow] {smodel}\n"
        f"📝 [bold yellow]Query:[/bold yellow] {task}",
        title="Your Input",
        border_style="green"
    ))

    console.print(Rule("[bold cyan]⚡ Running Browser Agent[/bold cyan]"))

    # ---- Run the Agent ----
    try:
        await Browser_agent(model=model, selector_model=smodel, task=task)
        console.print(Rule("[bold green]✨ Task Finished Successfully[/bold green]"))
    except Exception as e:
        console.print(Panel(str(e), title="❌ Error", border_style="red"))

if __name__ == '__main__':
    asyncio.run(run_app())
