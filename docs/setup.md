# Local Setup & Installation Guide

## 1. Prerequisites
- **Python**: Version 3.11 or 3.12 (Tested on Python 3.12.3)
- **Node.js**: Version 18+ or 20+ (Tested on Node v22.15.0)
- **Git**

## 2. Backend Setup
1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Create and activate a Python virtual environment:
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On Linux/macOS:
   source venv/bin/activate
   ```
3. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Configure environment:
   Copy `.env.example` to `backend/.env` or configure root `.env`:
   ```bash
   cp ../.env.example .env
   ```
5. Run the automated test suite to verify everything:
   ```bash
   python -m pytest tests -v
   ```
6. Start the FastAPI development server:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```
   The backend API and Swagger UI will be available at:
   - API: `http://localhost:8000/api/v1`
   - Interactive Docs: `http://localhost:8000/docs`

## 3. Frontend Setup
1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install npm packages:
   ```bash
   npm.cmd install
   # or on Linux/macOS:
   npm install
   ```
3. Start the Next.js development server:
   ```bash
   npm.cmd run dev
   ```
   Open `http://localhost:3000` in your web browser.

## 4. 1-Click Pilot Demonstrations
When navigating to `http://localhost:3000/login`, choose any of the 4 instant demo presets:
- **FitZone Gym Mumbai** (`gym`)
- **Spice Route Restaurant Delhi** (`restaurant`)
- **Apex IIT & NEET Academy Kota** (`coaching`)
- **Prime Realty Estates Bangalore** (`real_estate`)

Each preset instantly seeds domain-specific FAQs, services, pricing, business rules, and qualification questions!
