# Driver Voice Agent

A full-stack application for managing driver voice calls with React frontend and FastAPI backend integration with Supabase.

## Project Structure

```
RetellAI_Task/
├── Frontend/                    # React + Vite frontend application
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── StartCallForm.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   ├── package.json
│   ├── package-lock.json
│   ├── vite.config.js
│   ├── eslint.config.js
│   ├── postcss.config.js
│   └── index.html
├── Backend/                     # FastAPI backend with Supabase integration
│   ├── app/
│   │   ├── main.py
│   │   ├── db.py
│   │   ├── calls_routes.py
│   │   ├── agent_configs_routes.py
│   │   ├── retell_agent_setup.py
│   │   └── webhook_handler.py
│   ├── requirements.txt
│   ├── pyproject.toml
│   ├── uv.lock
│   ├── ngrok.exe
│   ├── README.md
│   ├── SETUP.md
│   └── WEBHOOK_SETUP.md
├── .gitignore
└── README.md
```

## Features

- **Frontend**: React-based admin interface for managing driver calls
- **Backend**: FastAPI server with Supabase database integration
- **Call Management**: Start calls, track call status, view transcripts and summaries
- **Real-time Updates**: Automatic refresh of call data

## Quick Start

### Backend Setup

1. Navigate to the Backend directory:
   ```bash
   cd Backend
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set up environment variables:
   ```bash
   # Create .env file with your Supabase credentials
   SUPABASE_URL=your_supabase_url
   SUPABASE_KEY=your_supabase_key
   ```

4. Run the backend server:
   ```bash
   python main.py
   ```

The backend will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to the Frontend directory:
   ```bash
   cd Frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Set up environment variables:
   ```bash
   # Create .env file
   VITE_API_BASE=http://localhost:8000
   ```

4. Run the development server:
   ```bash
   npm run dev
   ```

The frontend will be available at `http://localhost:5173`

## API Endpoints

- `GET /calls` - Retrieve all calls
- `POST /start_call` - Start a new call
- `GET /calls/{call_id}` - Get specific call details

## Technologies Used

### Frontend
- React 19.1.1
- Vite
- Supabase Client

### Backend
- FastAPI
- Supabase
- Python 3.x

## Development

Both frontend and backend can be run simultaneously for full-stack development. The frontend will automatically connect to the backend API.

## License

This project is part of the RetellAI Task assignment.
