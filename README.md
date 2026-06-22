# 🚀 AI Mock Pitching Platform

An AI-powered interview and startup pitching preparation system designed to help users simulate real-world pitch sessions, analyze delivery, and get instant feedback.

---

## 🛠️ Tech Stack:

![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/react-%2320232a.svg?style=for-the-badge&logo=react&logoColor=%2361DAFB)
![TailwindCSS](https://img.shields.io/badge/tailwindcss-%2338B2AC.svg?style=for-the-badge&logo=tailwind-css&logoColor=white)

---

## 🌟 Key Features

* **AI Interrogator Persona:** Simulates strict venture capitalists, casual angel investors, or technical project managers using LangChain.
* **Real-time Question Generation:** Dynamically spins up challenging follow-up questions based on the user's pitch inputs.
* **Speech/Text Analysis:** Parses responses to highlight filler words, clarity issues, and tone consistency.
* **Comprehensive Evaluation Report:** Generates a structured breakdown of execution scores (out of 10), performance flags, and direct strategic suggestions.

---

## 📂 Project Architecture

```text
ai-mock-pitching/
├── backend/            # FastAPI framework & LLM integration logic
│   ├── app/
│   │   ├── core/       # LangChain configurations & prompt templates
│   │   ├── main.py     # API routes and server initialization
│   └── .env.example    # Structure for secure API keys
└── frontend/           # React dashboard UI components
    ├── src/
    │   ├── components/ # Pitch setup controls & audio interface
    │   └── App.jsx
