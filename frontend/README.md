# AI Email Automation — Frontend

React + Vite + TailwindCSS frontend for the AI Email Automation Tool.

## Pages

| Page | Route | Description |
|------|-------|-------------|
| **Inbox** | `/` | Email list with category/urgency/status filters + AI natural-language search |
| **Email Detail** | `/emails/:id` | Full email body, AI category & urgency badges, reply suggestions |
| **Follow-ups** | `/follow-ups` | Reminder queue with status tracking |
| **Analytics** | `/analytics` | Response time, resolution rate, volume trends, category distribution |

## Tech

- **React 19** with React Router
- **Vite 7** build tool
- **TailwindCSS** for styling
- **Recharts** for analytics charts
- **Lucide React** for icons

## Getting Started

```bash
# Install dependencies
npm install

# Start dev server (proxies /api to backend at :8000)
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

## Configuration

The frontend proxies API requests to the backend. Update `vite.config.js` if your backend runs on a different host/port.

## AI Search

The Inbox page features an AI-powered search bar. Type natural-language queries like:

- "urgent billing emails from last week"
- "unanswered support tickets"
- "emails from John about the project"

The backend parses the query into structured filters and returns matching results.
