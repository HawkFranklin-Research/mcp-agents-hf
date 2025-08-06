import gradio as gr


def about_finario():
    gr.Markdown("---")
    gr.Markdown(
        """# About Finario   

## 🎬 Demo Video

[![Watch the Demo](https://img.youtube.com/vi/6QbW6Qk8QhU/0.jpg)](https://www.youtube.com/watch?v=I4DCtMReo48)

Check out our [YouTube Demo](https://www.youtube.com/watch?v=I4DCtMReo48) to see Finario in action!

[Jump to **Generic Summary**](#generic-summary) | [Jump to **Brief Summary**](#brief-summary)

## Generic Summary

### ✨ Finario - Your Intelligent Financial Co-Pilot for Life's Journey

Finario is not your average expense tracker. It's a cutting-edge AI (Multi)Agent designed to manage, analyze, reason, and assist you with your financial decisions, uniquely integrating your finances with the significant life events and scenarios you experience.

---

### What is Finario?

Meet **Finario** – your personal AI Agent and trusted assistant for managing your financial portfolio, life events, and scenarios. Our goal is to empower you to make informed financial decisions, ultimately improving your wealth and life.

---

### The Problem Finario Solves

Everyone deals with financial management and events daily. However, many are uncomfortable sharing sensitive financial details, yet still desire deep insights and suggestions on expenditure, savings, and overall financial management.

Finario addresses this by providing a trusted and practical AI Agent, powered by Generative AI and backed by personally hosted data stores. This allows you to securely share your vital financial details, ensuring a lifelong financial advisor that genuinely helps you improve your wealth and life.

---

### How Finario is Unique

- **Life-Event Driven Insights:** Beyond just financial data, day-to-day life events significantly influence your wealth. Finario considers your added event data, correlating it with your income/expenditure and event patterns to provide highly personalized plans, forecasts, and insights.
- **Advisor Persona:** Get financial advice in the tone you prefer! Choose from personas like your Mother, Friend, Well-wisher, or even your Aggressive Manager, making financial guidance comfortable and easy to understand.
- **Comprehension Level:** Whether you're a financial novice or an expert, Finario adapts. Select your knowledge level (Novice, Medium, Expert) to receive responses tailored to your understanding.
- **Extensions/Plugins:** Finario aims to be a Meta App. In later stages, you'll be able to connect to external components, connectors, or MCPs (Multi-Component Platforms) like Stock Analyzers, Investment Advisors, or Loan interest rate details. These will be available via registries like HuggingFace or MCP servers, addressing your specific needs within Finario.

---

### Overview

Finario is developed under track 1: **MCP Server** and track 3: **Agentic Demo**.

This preliminary prototype utilizes Agents from the smolagents framework, featuring a chat interface with examples and a gallery to showcase the agent's capabilities. The agent is equipped with a comprehensive set of tools:

- **Finance Tools:** Connect your emails, document stores, and upload bills to parse transactional details.

  - **Accounts**: Manage your financial institution accounts (bank, credit card, loans, UPIs, etc.).
  - **Transactions**: Track transaction details including accounts, amounts, taxes, transfers, expenditures, and income.
  - **Subscriptions/Bills**: Manage daily subscriptions like internet, streaming platforms, gym memberships, mobile tariffs, and various bills.
  - **Assets**: Keep track of your assets such as real estate, gold, stocks, and funds.

- **Events or Scenarios Tools:** Connect your calendars, to-do lists, and event managers to integrate events that complement your financial data. These can be any life events indirectly related to your wealth and health, like:
  - Throwing a birthday party
  - Planning travel or a vacation
  - Medical treatments or hospital visits
  - Career achievements
  - Fitness goals or health tracking
  - Preparing dinner with family or friends
  - Petting a new dog
  - Financial scenarios like stock market collapses, EMI/loan repayments contingent on promotions, or needing to switch companies with or without an emergency fund.
- **Core Data Integrity:** User core data is kept intact, allowing for future swapping with any LLM or GenAI Models to tune the overall quality of the AI Agents.

---

#### Architecture

- **Finario Agent**: Follows an Agentic AI flow to manage financial and event details. This includes uploading and parsing bills, connecting to emails, calendars, and to-do lists, and processing data into your Agent's data store. Users can use natural language to add, update, and query accounts, transactions, assets, and more.
- **Finario MCP**: Exposes an MCP server for connecting to other LLMs/Agents, facilitating data exchange with Finario.
- **Multimodal Capabilities**: Utilizes both Text and Image LLM Models for enhanced functionality.

---

#### Tech Stack

- UI/MCP: Gradio
- Agent Framework: smolagents
- LLM Providers: Nebius, Sambanova, OpenAI, Ollama, and others
- Models: Qwen/Qwen2.5-Coder, gpt-4.1, granite3.3, Llama-4-Scout, DeepSeek-R1-Distill

"""
    )
