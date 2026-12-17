# Carbon Footprint Tracker

A simple, gamified web application built with **Python Flask**, **SQLite**, and **Chart.js** to help users track, understand, and reduce their daily carbon dioxide (CO₂) emissions. This project supports **SDG 13: Climate Action**.

## Features

- **Quick Activity Logging:** Log daily activities across three categories—**Travel**, **Electricity**, and **Food**—in under 30 seconds.
- **Automatic CO₂ Calculation:** Converts logged amounts (km, kWh, or meals) into kg of CO₂ using standard emission factors.
- **Dashboard & Personalised Eco Tips:** Displays today's total CO₂, percentage change compared to yesterday, current streak, and a tailored tip based on your highest emission source.
- **History & Charts:** Visualizes the last 7 days of emissions with a **Chart.js** bar chart and compares this week's total against last week's.
- **Streak System:** Encourages daily logging habits by tracking current and best streaks.
- **Achievement Badges:** Earn badges (*First Step*, *On a Roll*, *Week Warrior*, *Green Day*, *Low-Carbon Week*, and *Bike Hero*) as you build greener habits.
- **Emission Factors Reference:** Transparently lists the approximate emission factors used in calculations.

## Technology Stack

- **Frontend:** HTML, CSS, JavaScript, Chart.js
- **Backend:** Python Flask
- **Database:** SQLite (`activities`, `streak`, `badges`)
- **Version Control:** Git & GitHub

## Project Structure

```text
carbon-tracker/
├── app.py
├── requirements.txt
├── README.md
├── static/
│   └── style.css
└── templates/
    ├── base.html
    ├── dashboard.html
    ├── log.html
    ├── history.html
    ├── badges.html
    └── factors.html
```

## How to Run Locally

1. **Clone the repository**
   ```bash
   git clone https://github.com/YOUR-USERNAME/YOUR-REPO-NAME.git
   cd YOUR-REPO-NAME
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. Open **`http://127.0.0.1:5000`** in your browser.

## Future Scope

- User accounts and leaderboards
- Progressive Web App (PWA) with daily reminders
- Smart integrations (maps & smart meters)
- AI-powered emission reduction tips
- Regional emission factors and multi-language support
