import asyncio
from rich.console import Console as RichConsole
from rich.panel import Panel
from rich.text import Text
from rich.live import Live


class Console:
    def __init__(self, team, task, TaskResult, wait_time: int = 10, max_retries: int = 3):
        self.team = team
        self.task = task
        self.TaskResult = TaskResult
        self.wait_time = wait_time
        self.max_retries = max_retries
        self.console = RichConsole()

    async def countdown(self, seconds: int):
        """Pretty live countdown using rich.live"""
        with Live(refresh_per_second=4, console=self.console) as live:
            for remaining in range(seconds, 0, -1):
                live.update(Text(f"⏳ Waiting... {remaining} seconds", style="yellow"))
                await asyncio.sleep(1)
            live.update(Text("▶ Resuming conversation", style="green"))
            await asyncio.sleep(0.5)  # small pause before clearing

    async def run(self):
        """Run the console task loop with retries"""
        for attempt in range(self.max_retries):
            try:
                async for message in self.team.run_stream(task=self.task):
                    self.console.rule("[bold blue]Agent Turn[/bold blue]")

                    if isinstance(message, self.TaskResult):
                        self.console.print(
                            Panel(
                                f"[green]Task Completed[/green]\nStop Reason: {message.stop_reason}",
                                title="TaskResult",
                                border_style="green"
                            )
                        )
                    else:
                        text = Text(f"{message.content}", style="white")
                        panel = Panel(
                            text,
                            title=f"[bold cyan]{message.source}[/bold cyan]",
                            border_style="cyan"
                        )
                        self.console.print(panel)

                    # Live countdown before next agent
                    await self.countdown(self.wait_time)
                break  # success
            except Exception as e:
                if "500" in str(e):
                    print(f"Server error, retrying... ({attempt+1}/{self.max_retries})")
                    await asyncio.sleep(7)
                elif "503" in str(e):
                    print(f"❌ OpenAI error model overloaded: {e}. Attempt {attempt+1}/{self.max_retries}")
                    wait_time = 34
                    print(f"⏳ Waiting {wait_time:.1f} seconds before retry...")
                    await asyncio.sleep(wait_time)
                elif "429" in str(e):
                    print(f"❌ Rate limit exception: {e}. Attempt {attempt+1}/{self.max_retries}")
                    wait_time = 34
                    print(f"⏳ Waiting {wait_time:.1f} seconds before retry...")
                    await asyncio.sleep(wait_time)
                else:
                    print(f"Unexpected exception: {e}")
                    wait_time = 34
                    print(f"⏳ Waiting {wait_time:.1f} seconds before retry...")
                    await asyncio.sleep(wait_time)
                    raise e

    async def __call__(self):
        """Allow class instance to be awaited directly"""
        await self.run()
