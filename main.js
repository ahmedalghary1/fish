const { app, BrowserWindow } = require('electron');
const { spawn } = require('child_process');
const path = require('path');

let mainWindow;
let djangoProcess;

function getPythonPath() {
  const executable = process.platform === 'win32' ? 'python.exe' : 'python';
  const scriptsDir = process.platform === 'win32' ? 'Scripts' : 'bin';
  return path.join(__dirname, '.venv', scriptsDir, executable);
}

function createWindow() {
  // Create the browser window.
  mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
    },
    icon: path.join(__dirname, 'static', 'icon.png'), // Add an icon if available
  });

  // Start Django server
  djangoProcess = spawn(getPythonPath(), ['manage.py', 'runserver', '127.0.0.1:8001'], {
    cwd: __dirname,
    stdio: 'inherit',
  });

  // Wait for Django to start
  setTimeout(() => {
    mainWindow.loadURL('http://127.0.0.1:8001');
  }, 3000);

  // Open the DevTools (optional)
  // mainWindow.webContents.openDevTools();

  mainWindow.on('closed', () => {
    mainWindow = null;
    if (djangoProcess) {
      djangoProcess.kill();
    }
  });
}

app.on('ready', createWindow);

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit();
  }
  if (djangoProcess) {
    djangoProcess.kill();
  }
});

app.on('activate', () => {
  if (mainWindow === null) {
    createWindow();
  }
});
