const { app, BrowserWindow, ipcMain, shell } = require('electron')
const path = require('path')
const { spawn } = require('child_process')
const fs = require('fs')

const isDev = process.env.NODE_ENV === 'development' || !app.isPackaged

let mainWindow
let backendProcess

// ── Start Python backend ──────────────────────────────────────────────────────
function startBackend() {
  // In packaged app, backend is in resources/backend/
  const backendDir = isDev
    ? path.join(__dirname, '..')
    : path.join(process.resourcesPath, 'backend')

  // Find Python: prefer venv, fall back to system
  const venvPython = isDev
    ? path.join(backendDir, 'venv', 'Scripts', 'python.exe')
    : null

  let pythonExe = 'python'
  if (venvPython && fs.existsSync(venvPython)) {
    pythonExe = venvPython
  }

  const mainScript = path.join(backendDir, 'main.py')

  console.log(`Starting backend: ${pythonExe} ${mainScript}`)

  backendProcess = spawn(pythonExe, [mainScript], {
    cwd: backendDir,
    stdio: ['ignore', 'pipe', 'pipe'],
  })

  backendProcess.stdout.on('data', (data) => {
    const lines = data.toString().split('\n').filter(Boolean)
    lines.forEach((line) => console.log(`[backend] ${line}`))
  })

  backendProcess.stderr.on('data', (data) => {
    const lines = data.toString().split('\n').filter(Boolean)
    lines.forEach((line) => console.error(`[backend] ${line}`))
  })

  backendProcess.on('close', (code) => {
    console.log(`Backend exited with code ${code}`)
  })

  backendProcess.on('error', (err) => {
    console.error('Failed to start backend:', err.message)
  })
}

// ── Create main window ────────────────────────────────────────────────────────
function createWindow() {
  mainWindow = new BrowserWindow({
    width: 960,
    height: 720,
    minWidth: 800,
    minHeight: 600,
    backgroundColor: '#0f1117',
    titleBarStyle: 'default',
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
    },
    title: 'VoxBridge AI',
  })

  // Load app
  if (isDev) {
    mainWindow.loadURL('http://localhost:5173')
    mainWindow.webContents.openDevTools({ mode: 'detach' })
  } else {
    mainWindow.loadFile(path.join(__dirname, 'dist', 'index.html'))
  }

  mainWindow.on('closed', () => {
    mainWindow = null
  })

  // Open external links in browser
  mainWindow.webContents.setWindowOpenHandler(({ url }) => {
    shell.openExternal(url)
    return { action: 'deny' }
  })
}

// ── App lifecycle ─────────────────────────────────────────────────────────────
app.whenReady().then(() => {
  // In dev mode, start_dev.bat already started the backend.
  // Only spawn it here in the packaged production app.
  if (!isDev) {
    startBackend()
  }

  setTimeout(() => {
    createWindow()
  }, isDev ? 0 : 2000)

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow()
  })
})

app.on('window-all-closed', () => {
  if (backendProcess) {
    backendProcess.kill()
  }
  if (process.platform !== 'darwin') app.quit()
})

app.on('before-quit', () => {
  if (backendProcess) {
    backendProcess.kill()
  }
})

// ── IPC handlers ──────────────────────────────────────────────────────────────
ipcMain.handle('get-backend-url', () => 'ws://127.0.0.1:8765/ws')
ipcMain.handle('get-api-url', () => 'http://127.0.0.1:8765')
