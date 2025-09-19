
import asyncio
from rich.console import Console as RichConsole
from rich.panel import Panel
from rich.text import Text
from rich.live import Live

async def Console(team,task,TaskResult,waitTime=10,MAX_RETRIES=3):
    console = RichConsole()

    async def countdown(seconds: int):
        """Pretty live countdown using rich.live"""
        with Live(refresh_per_second=4, console=console) as live:
            for remaining in range(seconds, 0, -1):
                live.update(
                    Text(f"⏳ Waiting... {remaining} seconds", style="yellow")
                )
                await asyncio.sleep(1)
            live.update(Text("▶ Resuming conversation", style="green"))
            await asyncio.sleep(0.5)  # small pause before clearing


    # task="Start the browser,open a webpage , go to this url 'http://127.0.0.1:52167/simple_form.html' , fill the form  then ask user proxy agent for varification take the user query accordingly submit the form  , the data for the form are username : 'Manas',email:'manas234@gmail.com' ,then  close the browser then stop the plywright "
    # task="start the browser open youtube search ironman copy the link of first video give to me that link close the browser close the playwright , this is the css selector of input search query in you tube 'input#search' do not call input_text tool to do this can you directly put text in the search box if you can then do directly if not call the tool "
    # MAX_RETRIES = 3
    # task="""start the brower open google ,search langchain tavily  you encounter ai overview for langchain tavily extract the content of the ai overview you need help ask jarvis for css selector after completting work up to this come to me
    # """

    for attempt in range(MAX_RETRIES):
        try:
            async for message in team.run_stream(task=task):
                console.rule("[bold blue]Agent Turn[/bold blue]")

                if isinstance(message, TaskResult):
                    console.print(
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
                    console.print(panel)
                # Live countdown before next agent
                await countdown(waitTime)
            break  # success
        except Exception as e:
            if "500" in str(e):
                print(f"Server error, retrying... ({attempt+1}/{MAX_RETRIES})")
                await asyncio.sleep(7)
            if "503" in str(e):
                print(f"❌ OpenAI error model  overloade: {e}. Attempt {attempt+1}/{MAX_RETRIES}")
                wait_time = 34
                print(f"⏳ Waiting {wait_time:.1f} seconds before retry...")
                await asyncio.sleep(wait_time)
            if "429" in str(e):
                
                print(f"❌  exception is{e}. Attempt {attempt+1}/{MAX_RETRIES}")
                wait_time = 34
                print(f"⏳ Waiting {wait_time:.1f} seconds before retry...")
                await asyncio.sleep(wait_time)
            else:
                print(f"exception is {e}")
                wait_time = 34
                print(f"⏳ Waiting {wait_time:.1f} seconds before retry...")
                await asyncio.sleep(wait_time)

                raise e