import { useState, useEffect } from 'react';
import OllamaChat from './components/OllamaChat';
import './App.css';

declare global {
  interface Window {
    electronAPI?: {
      ollamaRequest: (endpoint: string, method?: string, body?: any) => Promise<any>;
    };
  }
}

function App() {
  const [isConnected, setIsConnected] = useState(false);
  const [models, setModels] = useState<string[]>([]);
  const [selectedModel, setSelectedModel] = useState<string>('');

  useEffect(() => {
    checkOllamaConnection();
  }, []);

  const checkOllamaConnection = async () => {
    if (!window.electronAPI) {
      console.error('Electron API not available');
      return;
    }

    try {
      const response = await window.electronAPI.ollamaRequest('/api/tags');
      if (response.success && response.data?.models) {
        const modelList = response.data.models.map((m: any) => m.name);
        setModels(modelList);
        setIsConnected(true);
        if (modelList.length > 0) {
          setSelectedModel(modelList[0]);
        }
      } else {
        setIsConnected(false);
      }
    } catch (error) {
      console.error('Ollama connection error:', error);
      setIsConnected(false);
    }
  };

  return (
    <div className="app">
      <header className="app-header">
        <h1>🤖 Stealth Ollama App</h1>
        <div className="status-indicator">
          <span className={`status-dot ${isConnected ? 'connected' : 'disconnected'}`}></span>
          <span>{isConnected ? 'Ollama Connected' : 'Ollama Disconnected'}</span>
        </div>
      </header>

      <main className="app-main">
        {!isConnected ? (
          <div className="connection-error">
            <h2>⚠️ Ollama Not Detected</h2>
            <p>Please make sure Ollama is running on your system.</p>
            <p>Default URL: http://localhost:11434</p>
            <button onClick={checkOllamaConnection} className="retry-button">
              Retry Connection
            </button>
          </div>
        ) : (
          <>
            <div className="model-selector">
              <label htmlFor="model-select">Select Model:</label>
              <select
                id="model-select"
                value={selectedModel}
                onChange={(e) => setSelectedModel(e.target.value)}
                className="model-select"
              >
                {models.map((model) => (
                  <option key={model} value={model}>
                    {model}
                  </option>
                ))}
              </select>
            </div>
            <OllamaChat model={selectedModel} />
          </>
        )}
      </main>

      <footer className="app-footer">
        <p>Press Ctrl+Shift+H to hide | Ctrl+Shift+S to show | Ctrl+Shift+T to toggle taskbar</p>
      </footer>
    </div>
  );
}

export default App;

