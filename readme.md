# Medical Assistant – AI-Powered Multi-Agent Medical Diagnosis Assistant

Medical Assistant is a **Python-based multi-agent conversational AI system** designed to assist users in diagnosing diseases based on symptoms provided in natural language. The system leverages multiple specialized agents orchestrated by an LLM to guide users through a multi-turn diagnostic process, ensuring accurate and context-aware medical advice.

---

## Table of Contents
- [Overview](#overview)  
- [Architecture](#architecture)  
  - [Care Orchestrator Agent](#care-orchestrator-agent)  
  - [Clinical Reasoner Agent](#clinical-reasoner-agent)  
  - [Symptom Explorer Agent](#symptom-explorer-agent)  
  - [Care Advisor Agent](#care-advisor-agent)  
- [Key Features](#key-features)  
- [Vector Database Integration](#vector-database-integration)  
- [Disease Confidence Scoring](#disease-confidence-scoring)  
- [Symptom Severity Analysis](#symptom-severity-analysis)  
- [Optimized LLM Calls](#optimized-llm-calls)  
- [Visualizations](#visualizations)  
- [Installation](#installation)  
- [Usage](#usage)  
- [Contributing](#contributing)  
- [License](#license)  

---

## Overview
Medical Assistant enables users to describe their symptoms in **natural language**, even if the phrasing does not exactly match standardized medical terminology. It then identifies potential diseases, assesses severity, and provides actionable advice while maintaining a multi-turn, interactive conversation.

The system implements a **ReAct pattern** using a **Care Orchestrator Agent** that coordinates sub-agents to manage diagnosis, symptom exploration, and care advice.

---

## Architecture

### Care Orchestrator Agent
- Acts as the central controller of the system.  
- **Responsibilities:**
  - Detects the user’s intent (medical diagnosis vs other queries).  
  - Delegates tasks to the appropriate sub-agent based on the conversation flow.  
  - Ensures smooth multi-turn interaction with the user.

### Clinical Reasoner Agent
- Receives processed symptoms from the orchestrator.  
- **Responsibilities:**
  - Matches user symptoms to known diseases.  
  - Calculates **confidence scores** for each potential disease based on symptom overlap.  
  - Returns a ranked list of possible diagnoses.

### Symptom Explorer Agent
- Engaged when user-provided symptoms are insufficient for confident diagnosis.  
- **Responsibilities:**
  - Generates follow-up questions targeting the **most probable missing symptoms**.  
  - Helps refine user input to improve diagnostic accuracy.

### Care Advisor Agent
- Activated once a disease is identified with high confidence.  
- **Responsibilities:**
  - Determines disease severity.  
  - Provides detailed narration for the user, including:
    - Disease name  
    - Description  
    - Severity level  
    - Recommended precautions  

---

## Key Features
- Natural language symptom input with **vector similarity matching**.  
- Multi-agent, **ReAct-based conversational AI** for medical reasoning.  
- Multi-turn interactions for progressive refinement of symptoms.  
- Confidence scoring of diseases for accurate recommendations.  
- Severity analysis of symptoms and diseases.  
- Visualizations to support clinical insights.  
- Human-readable symptom descriptions for conversational clarity.  

---

## Vector Database Integration
- User-entered symptoms often differ from system symptom names.  
- A **FAISS-based vector database** retrieves the top 10 closest matching symptoms.  
- These are then passed to the LLM for final resolution.  

---

## Disease Confidence Scoring
- Calculated in the Clinical Reasoner Agent:  
  - The **more symptoms match a disease**, the higher its confidence score.  
  - Confidence score reflects **diagnostic certainty** to guide subsequent conversation.  

---

## Symptom Severity Analysis
- Disease severity is determined based on the **severity of individual symptoms**.  
- Supports prioritization and care advice for critical conditions.  

---

## Optimized LLM Calls
- To reduce redundant calls:  
  - Only unresolved symptom IDs are sent to the LLM.  
  - Previously resolved symptoms in earlier conversation turns are cached internally.  

---

## Visualizations
- `disease_freq_per_symptom`: Shows the prevalence of a symptom across diseases.  
- `symptom_severity`: Provides a comparative view of symptom severity.  
- Improves interpretability and communication of diagnostic insights.  

---

## Architecture Diagrams

### Medical Assistant Architecture
![Medical Assistant Architecture](./architecture.png)

### Medical Assistant Workflow
![Medical Assistant Workflow](./workflow.png)

---

## Installation
```bash
# Clone the repository
git clone git@github.com:VivekShah1983/Medical-Assistant.git
cd Medical Assistant

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt
```
## Launch App
```
python apps/gradio_app.py
```

## Interact with Medical Assistant
- Enter your symptoms in natural language.
- The system will:
    - Identify potential diseases with confidence scores.
    - Ask follow-up questions if symptoms are insufficient.
    - Provide disease severity, description, and recommended precautions.

