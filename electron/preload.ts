import { contextBridge, ipcRenderer } from 'electron';

contextBridge.exposeInMainWorld('electronAPI', {
  ollamaRequest: (endpoint: string, method: string = 'GET', body?: any) =>
    ipcRenderer.invoke('ollama-request', { endpoint, method, body }),
});

