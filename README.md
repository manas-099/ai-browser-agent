
# Browser Agent Project

## 🚀 Project Overview
This project is a **Browser Agent** that uses LLMs (Large Language Models) to automate web tasks like opening a browser, searching, extracting DOM content, filling forms, and evaluating results. The agent is powered by multiple LLMs including **Gemini**, **OpenAI GPT-OSS**, and **NVIDIA Nemotron**, integrated with **Playwright** for browser automation.

The system has a **Main Model** and a **Selector Model** architecture:
- **Main Model:** Handles the primary reasoning and task execution.
- **Selector Model (Gemini only):** Helps in selecting the correct steps or actions, e.g., CSS selectors.

## 📝 My Work & Learnings
During this project, I learned:
1. How to integrate **LLM APIs** with Python for automation tasks.
2. How to use **Playwright** with async Python for browser control.
3. Building a **multi-agent system** using `AssistantAgent`, `UserProxyAgent`, and `SelectorGroupChat`.
4. Managing multiple tools like opening tabs, filling forms, extracting DOM, and interacting with web pages programmatically.
5. Handling **API keys and rate limits** while using free-tier LLM APIs.

I also improved my knowledge of **rich console interfaces** to make the CLI interactive and user-friendly.

## ⚠️ Problems & Challenges
While working on this project, I faced several challenges:
1. **LLM hallucinations:** Sometimes the model suggested irrelevant steps or incorrect selectors.
2. **Rate-limit issues:** Free-tier API limits caused many interruptions, especially with multiple requests.
3. **Advanced features not fully implemented:** Due to API restrictions and rate limits, building a fully advanced version of the agent with high reliability was not possible.
4. **Error handling:** Managing Playwright and asynchronous tasks required careful planning to avoid crashes.

Despite these issues, I tried my best to make the agent **functional, extendable, and modular**. The project can be upgraded in the future with:
- Paid LLM API access.
- Advanced multi-agent coordination.
- Better error recovery and retry strategies.
- Enhanced DOM extraction and evaluation capabilities.

## 🛠 Tools & Libraries Used
- Python 3.12+
- [Playwright](https://playwright.dev/python/)
- [Autogen AgentChat](https://github.com/your-repo/autogen-agentchat)
- [Rich](https://rich.readthedocs.io/en/stable/) for console UI
- dotenv for environment variable management

## ⚙️ How to Run
1. Install dependencies:
```bash
pip install -r requirements.txt
```
2. Add your API keys to a `.env` file:
```
GOOGLE_API_KEY=your_gemini_key
OPENROUTER_API_KEY=your_openrouter_key
ANTHROPIC_API_KEY=your_anthropic_key
```
3. Run the console interface:
```bash
python main.py
```
4. Follow the prompts to select the **Main Model**, **Selector Model**, and input your query.

## 💡 Future Improvements
- Upgrade to **paid LLM APIs** to avoid rate limits.
- Add more **selector models** and multi-agent logic.
- Implement **error recovery** and task retries for robust execution.
- Improve **LLM prompts** to reduce hallucinations.
- Add **task logging and reporting** features.

---

This project demonstrates practical experience with **LLMs, multi-agent systems, and browser automation**, while highlighting the limitations and challenges of using free-tier APIs for advanced AI automation.
