import { app, BrowserWindow, globalShortcut, ipcMain } from 'electron';
import * as path from 'path';

let mainWindow: BrowserWindow | null = null;
const isDev = process.env.NODE_ENV === 'development' || !app.isPackaged;

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      preload: path.join(__dirname, 'preload.js'),
    },
    // Stealth mode: Don't show in taskbar
    skipTaskbar: true,
    // Make it look like a presentation window
    frame: true,
    transparent: false,
    backgroundColor: '#1a1a1a',
    // Optional: Start maximized for presentation
    show: false,
  });

  // Load the app
  if (isDev) {
    mainWindow.loadURL('http://localhost:3000');
    mainWindow.webContents.openDevTools();
  } else {
    mainWindow.loadFile(path.join(__dirname, '../dist-react/index.html'));
  }

  mainWindow.once('ready-to-show', () => {
    mainWindow?.show();
    // Optional: Fullscreen for presentation
    // mainWindow?.setFullScreen(true);
  });

  mainWindow.on('closed', () => {
    mainWindow = null;
  });

  // Global shortcuts for stealth control
  globalShortcut.register('CommandOrControl+Shift+H', () => {
    if (mainWindow) {
      mainWindow.hide();
    }
  });

  globalShortcut.register('CommandOrControl+Shift+S', () => {
    if (mainWindow) {
      mainWindow.show();
    }
  });

  // Toggle taskbar visibility
  globalShortcut.register('CommandOrControl+Shift+T', () => {
    if (mainWindow) {
      const skipTaskbar = mainWindow.isVisible() && !mainWindow.isMinimized();
      mainWindow.setSkipTaskbar(!skipTaskbar);
    }
  });
}

app.whenReady().then(() => {
  createWindow();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow();
    }
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

app.on('will-quit', () => {
  globalShortcut.unregisterAll();
});

// IPC handlers for Ollama
ipcMain.handle('ollama-request', async (event, { endpoint, method = 'GET', body }) => {
  try {
    const baseUrl = 'http://localhost:11434';
    const url = `${baseUrl}${endpoint}`;
    
    const options: RequestInit = {
      method,
      headers: {
        'Content-Type': 'application/json',
      },
    };

    if (body && method !== 'GET') {
      options.body = JSON.stringify(body);
    }

    const response = await fetch(url, options);
    const data = await response.json();
    
    return { success: true, data };
  } catch (error: any) {
    return { success: false, error: error.message };
  }
});

