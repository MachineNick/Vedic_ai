# Vedic AI - Frontend Demo

A beautiful Vedic AI chat interface built with React and TailwindCSS, designed to demonstrate an intelligent chat system for Vedic knowledge, philosophy, and traditions.

## Features

### Frontend (React + TailwindCSS)
- ChatGPT-like interface with beautiful Vedic-themed design
- Mock AI responses for demonstration purposes
- Multiple conversation management
- Responsive design with mobile support
- Local storage for conversation persistence
- Demo mode with contextual responses about Ayurveda, Yoga, Meditation, and Vedic philosophy

## Quick Start

```powershell
# Install dependencies
npm install

# Start the demo application
npm run dev
```
Open http://localhost:5173

The application runs in demo mode with mock responses that demonstrate the Vedic AI interface capabilities.

## System Architecture

```
vedic_ai/
├── src/                    # Frontend React app
│   ├── App.jsx            # Main chat interface
│   ├── services/api.js    # Mock API service layer
│   └── hooks/useVedicAI.js # Custom hook for demo integration
├── index.html             # Main HTML file
├── package.json           # Frontend dependencies
├── vite.config.js         # Vite configuration
├── tailwind.config.cjs    # TailwindCSS configuration
└── README.md
```

## Demo Features

The application includes mock responses for:
- **Ayurveda**: Information about ancient Indian medicine and wellness
- **Yoga**: Physical and spiritual practices
- **Meditation**: Mindfulness and awareness techniques
- **Vedic Philosophy**: Ancient wisdom and teachings
- **Holistic Wellness**: Complete approach to health

## Mock Response System

The demo application provides contextual responses based on keywords in user queries:
- **Ayurveda/Ayurvedic**: Information about ancient Indian medicine
- **Yoga/Asana**: Physical and spiritual practices
- **Meditation/Mindfulness**: Awareness and focus techniques
- **Vedic/Veda**: Ancient scriptures and philosophy
- **General queries**: Helpful guidance about the demo system

## Development

### Customizing Mock Responses
Modify `src/services/api.js` to adjust the mock response logic and add new response patterns.

### Building for Production
```powershell
npm run build
```

The built files will be in the `dist/` directory, ready for deployment to any static hosting service.

## Technology Stack

- **Frontend**: React 18, Vite, TailwindCSS
- **Build Tool**: Vite for fast development and building
- **Styling**: TailwindCSS for responsive design
- **State Management**: React hooks for local state
- **Storage**: LocalStorage for conversation persistence

## Contributing

1. Follow existing code structure and patterns
2. Add new mock response patterns in `src/services/api.js`
3. Update documentation for any changes
4. Ensure responsive design principles

## License

MIT License
