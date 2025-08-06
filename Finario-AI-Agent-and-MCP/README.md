---
title: Finario AI Agent And MCP
emoji: ✨
colorFrom: purple
colorTo: blue
sdk: gradio
sdk_version: 5.33.1
app_file: app.py
pinned: true
license: mit
short_description: Your Intelligent Financial Co-Pilot with Life's Events
tags:
  - agent-demo-track
  - mcp-server-track
  - finance
  - events
  - gradio
  - ai-agent
---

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

#### Stack

- UI/MCP: Gradio
- Agent Framework: smolagents
- LLM Providers: Nebius, Sambanova, OpenAI, Ollama, and others
- Models: Qwen/Qwen2.5-Coder, gpt-4.1, granite3.3, Llama-4-Scout, DeepSeek-R1-Distill

## Brief Summary:

### ✨Finario - an AI Agent & MCP

- #### It is NOT an usual Expense Tracker that just dumps transaction details and plot graphs.
- #### It is also NOT an API wrapper of an Expenditure or Financial analyser or Events manager.
- #### It is an AI (Multi)Agent that manages, analyzes, reasons and assists you in your Financial decisions with a unique blend of life events and scenarios that you might go through.

> Meet **Finario** - your (personal) AI Agent who can be your trusted assistant in managing your Financial portfolio, events and scenarios.
> Which helps you in taking informed decisions about your finances and events and improving your wealth and life for good.

### Problem Statement / Use-case:

- Financial portfolio and Events management are very common things everyone around the globe deals with at least once or daily. Everyone is not comfortable sharing their vital financial details, but at the same time they deserve to get deep insights and suggestions on their expenditure, money saving instruments and manage their financial situation and events that revolve around the same.
- And Finario will be their trusted and practical Agent which is powered by GenAI Agents and with personal hosted data stores they can share their vital financial details and be their lifelong financial advisor and improve their wealth and life for good.

> ## How Finario is unique:
>
> - Just Finance data is not enough to provide a better insight, day-to-day Events in your > life could also be a strong factor in directing your wealth. That's why Finario > considers your events data that you add, which is complemented and correlated with your > income/expenditure and events patterns and caters and provides a very personalized > plans, forecast and insights on your queries.
> - How about getting financial advice in the tone of your Mother, Friend, Wellwisher or > your Aggressive Manager: Introducing **Advisor Persona**choose your liked one and feel > comfortable in understanding the tone of suggestions.
> - Are you already expert in financial terminologies or a novice, Choose your > **Comprehension Level**, like Novice, Medium, Expert, so your assistant responses > inline with your knowledge level and make it work well for you.
> - **Extensions/Plugins**: Are your financial queries covered? Finario might be a Meta > App at later stages, Which means you might connect to external components, connectors > or MCPs like Stock Analyser, Investment Advisor, Loan interest rates details, etc which > is available over the HuggingFace or MCP server registries to address your special > needs within Finario.

---

### Overview:

This app falls under track 1 : MCP Server and track 3 : Agentic Demo.
In this preliminary or prototype app, has Agents provided by the smolagents framework. Its interface consists of a chat interface with examples and a gallery which is used to display the agent's work. The agent is provided with a set of tools :

- Finance: (Connect your emails, documents stores, upload bills so it parses all your transactional details )
  - Accounts: Your financial institutions accounts like, bank, credit card, loans, UPIs etc
  - Transactions: Your transaction details like account, amount, tax, transfers, expenditures, income etc.
  - Subscriptions/Bills: Your day-to-day subscription details like Internet, Video Platforms, online services, Gym, Mobile tariff, Dine-In bills, Grocery store bills etc.
  - Assets: your assets like real estate, gold, metal, Stocks, Funds, etc.
- Events or Scenarios: (Connect your Calendars, Todo list apps, event manager so it not misses events which complements your financial data)
  It can be anything in your life which is indirectly related with your wealth and health. or can be your Journal or daily tracker, Examples like below:
  - Throwing a birthday party
  - Planning a Travel, vacation
  - visiting hospitals, taking treatments
  - your career achievements
  - fitness goals, health tracks
  - preparing dinner with family or friends
  - petting a new dog
  - Scenarios stock collapsed,
  - need to re-pay EMI or Loan, mortgage but it depends on Current Job's promotion
  - Need to switch companies but do have an emergency fund?
  - or anything that puts you in a financial situation for a good or bad move.
- Keep the user's core data intact so it can be swapped with any LLM or GenAI Models in future to tune the overall quality of the AI Agents in the service.

Architecture:

- Finario Agent: Follows an Agentic AI flow which manages your financial and events details, like uploading a bill and parsing the transactions details and entering into the database. Connect to email, calendars, todo list and parses data to your Agents data store. using natural language flow add, update and query accounts, transactions, assets etc.
- Finario MCP: Expose MCP server for connecting to any other LLMs/Agents to bring details in and out of Finario.
- Use Multimodal like Text and Image LLM Models/

#### Tech Stack

- UI/MCP: Gradio
- Agent Framework: smolagents
- LLM Providers: Nebius, Sambanova, OpenAI, Ollama, and others
- Models: Qwen/Qwen2.5-Coder, gpt-4.1, granite3.3, Llama-4-Scout, DeepSeek-R1-Distill