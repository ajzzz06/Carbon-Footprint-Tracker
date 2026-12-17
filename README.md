# Carbon Footprint Tracker

A vibrant, gamified web application built with **Python Flask**, **SQLite**, and **Chart.js** to help users track, understand, and reduce their daily carbon dioxide (CO₂) emissions. This project supports **SDG 13: Climate Action**.

## Features

- **XP & Level System:** Earn **+20 XP** for every activity logged, a **+15 bonus XP** for zero-carbon activities (walking/cycling), and **+50 XP** for each unlocked badge. Level up through 5 titles (*Eco Rookie* → *Carbon Cutter* → *Green Guardian* → *Planet Protector* → *Climate Hero*).
- **Daily Carbon Budget Bar:** Track today's emissions against a **10 kg CO₂** daily target with color-coded feedback (green, yellow, red).
- **Interactive Activity Logging:** Log daily activities across **Travel**, **Electricity**, and **Food** in under 30 seconds using clickable category tabs, selectable activity cards, quick-amount buttons, and a live CO₂ & XP preview.
- **Confetti Celebrations & Toasts:** Get instant celebratory feedback with confetti bursts whenever you log an activity or unlock a badge.
- **Dashboard & Personalised Eco Tips:** Displays today's total CO₂, percentage change compared to yesterday, current streak, XP banner, delete button for accidental entries, and a tailored tip based on your highest emission source.
- **History & Gradient Charts:** Visualizes the last 7 days of emissions with an emerald-to-sky gradient **Chart.js** bar chart and compares this week's total against last week's with trend pills.
- **Streak System:** Encourages daily logging habits by tracking current and best streaks.
- **Trophy Cabinet & Badges:** Earn badges (*First Step*, *On a Roll*, *Week Warrior*, *Green Day*, *Low-Carbon Week*, and *Bike Hero*) displayed with a collection progress bar and unlock status.
- **Emission Factors Reference:** Color-coded category cards listing the approximate emission factors used in calculations along with impact pills (*Zero Carbon*, *Low*, *Medium*, *High*).
- **Vibrant, Modern UI:** Consistent gradient theme across all five pages with active navigation bar highlighting and smooth hover effects.

## Technology Stack

- **Frontend:** HTML, CSS, JavaScript, Chart.js, canvas-confetti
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
   git clone https://github.com/ajzzz06/Carbon-Footprint-Tracker.git
   cd Carbon-Footprint-Tracker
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

## Screenshots

*Add screenshots of your Dashboard, Log Activity, History, Badges, and Emission Factors pages here.*

## Future Scope

- User accounts and leaderboards
- Progressive Web App (PWA) with daily reminders
- Smart integrations (maps & smart meters)
- AI-powered emission reduction tips
- Regional emission factors and multi-language support
