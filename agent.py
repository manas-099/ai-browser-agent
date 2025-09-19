import asyncio
import os
from dotenv import load_dotenv
from autogen_agentchat.agents import AssistantAgent,UserProxyAgent
from autogen_ext.models.openai import OpenAIChatCompletionClient
from playwright.async_api import async_playwright, Browser
from autogen_core.tools import FunctionTool
from autogen_agentchat.teams import SelectorGroupChat
from autogen_core.models import ModelInfo
from autogen_core.models import ModelInfo
from autogen_agentchat.conditions import  MaxMessageTermination, FunctionCallTermination
from autogen_agentchat.base import TaskResult
from autogen_agentchat.base import TaskResult
#==== user defined====
from tool_library.toolbox import start_browser,open_web_page,close_web_page,input_text,enter_button,close_browser,stop_playwright,find_dom,fill_form_field,evaluate_field_of_form
from utils.agent_console import Console

load_dotenv()
gemini_api_key = os.getenv("GOOGLE_API_KEY")
anthropic_api_key=os.getenv("ANTHROPIC_API_KEY")
OPENROUTER_API_KEY=os.getenv("OPENROUTER_API_KEY")


# print("✅ Gemini key loaded" if gemini_api_key else "✅ Anthropic key loaded" if anthropic_api_key else "✅ OpenRouter key loaded" if OPENROUTER_API_KEY else "❌ No API keys loaded")
def check_api_key_for_model(model_name):
    """Check if API key is available for the selected model, print message, and stop if missing."""
    if model_name.startswith("gemini"):
        if not gemini_api_key:
            print(f"❌ Gemini API key not set for model {model_name}")
            raise ValueError("Please set the Gemini API key in your .env file")
        else:
            print(f"✅ Gemini API key is set for model {model_name}")
    elif model_name.startswith("openai/gpt-oss") or model_name.startswith("nvidia/nemotron"):
        if not OPENROUTER_API_KEY:
            print(f"❌ OpenRouter API key not set for model {model_name}")
            raise ValueError("Please set the OpenRouter API key in your .env file")
        else:
            print(f"✅ OpenRouter API key is set for model {model_name}")
    elif model_name.startswith("anthropic"):
        if not anthropic_api_key:
            print(f"❌ Anthropic API key not set for model {model_name}")
            raise ValueError("Please set the Anthropic API key in your .env file")
        else:
            print(f"✅ Anthropic API key is set for model {model_name}")
    else:
        print(f"❌ Unknown model: {model_name}")
        raise ValueError(f"Unknown model {model_name}")




# -------------------- FunctionTools --------------------
StartBrowser_tool = FunctionTool(start_browser, description="use this to start the chomium browser")
OpenTabInBrowser_tool = FunctionTool(open_web_page, description="usefull for opening a web tab or web page in browser with a url ")
CloseTabInBrowser_tool = FunctionTool(close_web_page, description="usefull for closing a web tab or web page in browser")

InputText_tool = FunctionTool(input_text, description="use this tool for inputing text in search area or search box or input area")
ClickEnter_tool = FunctionTool(enter_button, description="use this tool for click enter ")
CloseBrowser_tool = FunctionTool(close_browser, description="use this tool for close the browser after closing all the tabs or web pages")
StopPlaywright_tool = FunctionTool(stop_playwright, description="use this tool for stop the running playwright after close  the browser ")
DOMExtractor_tool=FunctionTool(find_dom, description="use this tool for extract the dom(document object model ) of a web page ")
Form_fillup_tool=FunctionTool(fill_form_field, description="use this tool for filling a form it can take a dict of selector and value to fill ")
Form_fillup_evaluation_tool=FunctionTool(evaluate_field_of_form, description="use this tool for evaluating the fields a filled or not or a form")


# -------------------- Main Agent --------------------

async def Browser_agent(model,selector_model,task=""):
    check_api_key_for_model(model)
    check_api_key_for_model(selector_model)
    

    if model=="openai/gpt-oss-20b:free":
        model_client=OpenAIChatCompletionClient(
    base_url="https://openrouter.ai/api/v1",
    model="openai/gpt-oss-20b:free",
    api_key=OPENROUTER_API_KEY,
    model_info={
        "family": 'GPT-OSS',
        "vision": True,
        "function_calling": True,
        "json_output": True,
        "structured_output":True
    }
    )
    elif model=="nvidia/nemotron-nano-9b-v2:free":
        model_client=OpenAIChatCompletionClient(
    base_url="https://openrouter.ai/api/v1",
    model="nvidia/nemotron-nano-9b-v2:free",
    api_key=OPENROUTER_API_KEY,
    model_info={
        "family": 'Nemotron_Nano_2',
        "vision": True,
        "function_calling": True,
        "json_output": True,
        "structured_output":True
    }
    )
    elif model=="gemini-2.0-flash-lite":
        model_client= OpenAIChatCompletionClient(
        model="gemini-2.0-flash-lite",
        api_key=gemini_api_key,
        model_info=ModelInfo(vision=True, function_calling=True, json_output=True, family="unknown", structured_output=True),
        api_type="google",
  
    )
    elif model=="gemini-2.5-flash-lite":
        model_name="gemini-2.5-flash-lite"
        model_client= OpenAIChatCompletionClient(
        model="gemini-2.5-flash-lite",
        api_key=gemini_api_key,
        model_info=ModelInfo(vision=True, function_calling=True, json_output=True, family="unknown", structured_output=True),
        api_type="google",
  
    )
    elif model=="gemini-2.5-flash":
        model_client= OpenAIChatCompletionClient(
        model="gemini-2.5-flash",
        api_key=gemini_api_key,
        model_info=ModelInfo(vision=True, function_calling=True, json_output=True, family="unknown", structured_output=True),
        api_type="google",
  
    )
    
    if selector_model=="gemini-2.5-flash":
        selector_model= OpenAIChatCompletionClient(
        model="gemini-2.5-flash",
        api_key=gemini_api_key,
        model_info=ModelInfo(vision=True, function_calling=True, json_output=True, family="unknown", structured_output=True),
        api_type="google",
  
    )
    elif selector_model=="gemini-2.5-flash-lite":
        selector_model= OpenAIChatCompletionClient(
        model="gemini-2.5-flash-lite",
        api_key=gemini_api_key,
        model_info=ModelInfo(vision=True, function_calling=True, json_output=True, family="unknown", structured_output=True),
        api_type="google",
  
    ) 
    elif selector_model=="gemini-2.0-flash-lite":
        
        selector_model= OpenAIChatCompletionClient(
        model="gemini-2.0-flash-lite",
        api_key=gemini_api_key,
        model_info=ModelInfo(vision=True, function_calling=True, json_output=True, family="unknown", structured_output=True),
        api_type="google",
  
    ) 
    




    
  
    
    gemini_20_model = OpenAIChatCompletionClient(
        model="gemini-2.0-flash-lite",
        api_key=gemini_api_key,
        model_info=ModelInfo(vision=True, function_calling=True, json_output=True, family="unknown", structured_output=True),
        api_type="google",
  
    )


    #----------------agent------------
    friday = AssistantAgent(
        name="friday",
        model_client=model_client,
        tools=[StartBrowser_tool, OpenTabInBrowser_tool, CloseTabInBrowser_tool,InputText_tool, ClickEnter_tool,CloseBrowser_tool, StopPlaywright_tool,Form_fillup_tool,Form_fillup_evaluation_tool],
        system_message=open(r'prompt_library\sys_prompt_json.txt').read().strip(),
        
        
    )
    jarvis = AssistantAgent(
        name="jarvis",
        model_client=model_client,
        tools=[DOMExtractor_tool],
        system_message=open(r'prompt_library\dom_extractor.txt').read().strip(),
        
        
    )
    user_agent = UserProxyAgent(
    name="UserProxy",
    description='A proxy agent that represent a user',
    input_func=input
    )
    # --- Termination condition:  ---
   
    termination = FunctionCallTermination("stop_playwright")|MaxMessageTermination(200)




    # # --- Build the SelectorGroupChat team ---
    team = SelectorGroupChat(
        participants=[friday,jarvis,user_agent],
        model_client=selector_model,
        termination_condition=termination,
        selector_prompt=open(r'prompt_library\selectore_prompt.txt').read().strip(),
        allow_repeated_speaker=True  # prevent same agent from speaking twice in a row
    )
    
    # task="""start the brower open google ,search langchain tavily  you encounter ai overview for langchain tavily extract the content of the ai overview you need help ask jarvis for css selector after completting work up to this come to me"""

    console = Console(team, task, TaskResult, wait_time=7, max_retries=3)
    # await console.run()   # explicit
    # # OR
    await console()       # thanks to __call__


    


if __name__ == "__main__":
    asyncio.run(Browser_agent(model="gemini-2.0-flash-lite",selector_model="gemini-2.0-flash-lite"))
