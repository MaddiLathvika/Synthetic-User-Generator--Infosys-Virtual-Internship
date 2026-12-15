# Generation of Synthetic Users Using Gen-AI

### AI-Powered Synthetic User Generation and Market Research Platform

An intelligent market research platform that leverages Generative AI and a Multi-Agent Architecture to create realistic synthetic users, analyze their behavioural patterns, understand consumer psychology, simulate user journeys, and generate research insights without depending entirely on real-world participants.

---

## Overview

**Generation of Synthetic Users Using Gen-AI** is an AI-powered platform developed to simplify and enhance the market research process.

Traditional market research often requires significant time, resources, and human participation to understand customer preferences and purchasing behaviour. This project addresses these challenges by generating AI-driven synthetic user personas that simulate different customer demographics, interests, behaviours, and decision-making patterns.

The platform uses multiple specialized AI agents coordinated through a Multi-Agent Orchestrator. Each agent performs a specific research task, allowing different stages of synthetic user analysis to work together as an integrated system.

The application provides capabilities for persona generation, behavioural analysis, psychological profiling, survey simulation, product feature evaluation, customer journey simulation, user memory management, analytics, and automated research report generation.

## Objectives

- Generate realistic synthetic customer personas using Generative AI.
- Understand customer preferences and behavioural patterns.
- Analyze consumer psychology and purchasing motivations.
- Simulate surveys and compare responses across different user segments.
- Evaluate product features using synthetic user feedback.
- Simulate customer journeys and interactions.
- Maintain user interaction history for contextual analysis.
- Generate meaningful research insights through analytics.
- Produce downloadable research reports in PDF format.
- Demonstrate the practical application of Multi-Agent AI architecture.

## Key Features

### 1. Synthetic Persona Generation
Generates diverse AI-powered synthetic users based on demographic and behavioural attributes such as age, gender, occupation, income, shopping budget, interests, and location.

### 2. Behavioural Analysis
Analyzes synthetic users to identify behavioural characteristics, shopping preferences, affordability, and product interests.

### 3. Psychological Profiling
Uses Generative AI to understand consumer motivations, preferences, psychological characteristics, and purchasing tendencies.

### 4. Survey Simulation
Creates AI-generated survey questions and simulates responses from synthetic users. Supports response comparison across different demographic segments.

### 5. Product Feature Testing
Evaluates product features based on synthetic user preferences and feedback. Provides feature rankings and segment-based comparisons.

### 6. Customer Journey Simulation
Simulates customer journeys to understand how users interact with products and make purchasing decisions.

### 7. User Memory Management
Maintains synthetic user information and interaction history using an SQLite database to support contextual analysis.

### 8. Analytics Engine
Generates research insights through demographic distributions, behavioural analysis, purchase patterns, and statistical summaries.

### 9. Research Report Generation
Generates downloadable PDF research reports containing summaries and analytical findings.

### 10. Multi-Agent Orchestration
Coordinates the specialized AI agents and their operations through a centralized orchestrator, enabling multiple research activities to function as an integrated platform.

## System Architecture

The application follows a modular Multi-Agent Architecture.

Each specialized agent is responsible for a particular research activity, while the Multi-Agent Orchestrator coordinates their execution and manages the overall workflow.

**High-Level Workflow:**

1. User interacts with the Streamlit application.
2. Synthetic personas are generated using the Persona Generator.
3. Generated personas are processed by specialized AI agents.
4. Behavioural and psychological characteristics are analyzed.
5. Surveys and product feature evaluations are performed.
6. Customer journeys and user interactions are simulated.
7. User information and interaction history are maintained.
8. Analytics Engine processes the collected research data.
9. Report Generator produces downloadable research reports.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Frontend / UI | Streamlit |
| Generative AI | Groq API |
| AI Model | openai/gpt-oss-20b |
| Database | SQLite |
| Data Analysis | Pandas |
| PDF Generation | ReportLab |
| Development Environment | Visual Studio Code |
| Version Control | Git and GitHub |

## Project Structure

```text
Synthetic-User-Generator/
│
├── app.py
│
├── modules/
│   ├── agents.py
│   ├── persona.py
│   ├── behaviour.py
│   ├── psychology.py
│   ├── survey.py
│   ├── product_testing.py
│   ├── journey.py
│   ├── memory.py
│   ├── analytics.py
│   └── report.py
│
├── database/
│
├── reports/
│
├── requirements.txt
├── .gitignore
├── .env.example
└── README.md
```

## Installation and Setup

Follow these steps to run the application locally.

### Prerequisites

- Python 3.10 or above
- pip package manager
- Groq API key
- Git

### Step 1: Clone the Repository

```bash
git clone https://github.com/MaddiLathvika/Synthetic-User-Generator--Infosys-Virtual-Internship.git
```

### Step 2: Navigate to the Project Directory

```bash
cd Synthetic-User-Generator--Infosys-Virtual-Internship
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment.

**Windows:**

```bash
venv\Scripts\activate
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Configure Environment Variables

Create a `.env` file in the project root directory.

Add the following configuration:

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=openai/gpt-oss-20b
```

Replace the placeholder with your actual Groq API key.

**Important:** Never upload your `.env` file or API credentials to GitHub.

### Step 6: Run the Application

```bash
streamlit run app.py
```

The application will start locally and can be accessed through the URL provided in the terminal.

## Generative AI Integration

The platform integrates the Groq API to enable AI-powered persona generation and research operations.

Generative AI is used to create synthetic user profiles, simulate consumer responses, and derive insights from generated user characteristics.

The modular design allows different agents to perform specialized tasks while sharing relevant information through the orchestrator.

## Multi-Agent Architecture

The Multi-Agent Architecture is one of the central components of this project.

Instead of implementing all research operations in a single component, the application separates responsibilities into specialized agents.

The Multi-Agent Orchestrator coordinates these agents and connects their individual capabilities into a unified research workflow.

This approach improves modularity, maintainability, scalability, and separation of responsibilities.

## Applications

- Market research and consumer behaviour analysis.
- Product testing and feature evaluation.
- Customer preference analysis.
- Synthetic survey response generation.
- Demographic-based research.
- Early-stage product research and validation.
- AI-driven customer experience analysis.

## Future Enhancements

- Integration of additional Large Language Models.
- Advanced multi-agent collaboration and communication.
- More sophisticated customer journey simulations.
- Interactive research dashboards and visualizations.
- Enhanced persona customization.
- Integration with external market research datasets.
- Deployment through cloud-based platforms.
- Advanced evaluation of synthetic user response quality.
