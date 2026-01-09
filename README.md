# SetTimePc - Auto Time Synchronizer

[English](#english) | [Español](#español)

---

<a name="english"></a>
## 🇬🇧 English

**SetTimePc** is a lightweight, reliable Python utility for Windows that ensures your system clock is always accurate. It synchronizes your time with internet NTP servers and includes robust offline recovery features for systems with weak CMOS batteries.

### Features

#### 🕒 Smart Time Synchronization
- **NTP Time Sync**: Fetches accurate time from `pool.ntp.org` to correct your system clock.
- **Hourly Auto-Check**: Automatically checks and corrects the time every hour in the background.
- **High Precision**: Calculates latency to ensure millisecond-level accuracy.

#### 🛡️ Offline Rescue & Heartbeat
- **Offline Failure Protection**: If internet sync fails, the system intelligently checks if your clock has reset (e.g., to a default date like 2015).
- **Heartbeat Mechanism**: Saves the current trusted time to a local file (`last_known.json`) every minute.
- **Auto-Recovery**: If your PC allows the time to drift or reset while offline, SetTimePc restores the time from its last known good state, preventing certificate errors and software malfunctions.

#### 🚀 Seamless Integration
- **Run on Startup**: Integrated option to automatically start with Windows (minimized).
- **System Tray**: Runs silently in the background. Minimize to tray to keep your desktop clean.
- **Auto-Elevation**: Automatically requests Administrator privileges (UAC) required to change the system time.
- **Standalone Executable**: Portable `.exe` available, no Python installation required for end-users.

### Installation & Usage

#### Method 1: Standalone Executable (Recommended)
1.  Download or navigate to `dist/SetTimePc.exe`.
2.  Double-click to run.
3.  Click **Yes** on the "Run as Administrator" prompt.
4.  Toggle **Run on Startup** in the GUI to ensure it runs every time you boot.

#### Method 2: Running from Source
**Requirements:** Python 3.10+
**Libraries:** `customtkinter`, `ntplib`, `pystray`, `Pillow`, `requests`

1.  Clone the repository.
2.  Install dependencies:
    ```bash
    pip install customtkinter ntplib pystray Pillow requests
    ```
3.  Run the application:
    ```bash
    python main.py
    ```

### Development

#### Building the Executable
To compile the project into a single `.exe` file:
```bash
pip install pyinstaller
pyinstaller --noconsole --onefile --icon=assets/icon.png --add-data "assets/icon.png;assets" --collect-all customtkinter --name SetTimePc main.py
```

### Known Issues / Notes
*   **Administrator Rights**: Changing the system time is a protected action in Windows. This app *must* run as Administrator. It handles the elevation request automatically.
*   **Offline Accuracy**: Restoring time from the "Heartbeat" file is accurate to within ~1 minute of the last shutdown.

---

<a name="español"></a>
## 🇪🇸 Español

**SetTimePc** es una utilidad ligera y confiable en Python para Windows que asegura que el reloj de tu sistema sea siempre preciso. Sincroniza tu hora con servidores NTP de internet e incluye funciones robustas de recuperación offline para sistemas con baterías CMOS débiles.

### Características

#### 🕒 Sincronización Inteligente
- **Sincronización NTP**: Obtiene la hora exacta de `pool.ntp.org` para corregir el reloj del sistema.
- **Verificación Automática**: Comprueba y corrige la hora automáticamente cada hora en segundo plano.
- **Alta Precisión**: Calcula la latencia para asegurar precisión a nivel de milisegundos.

#### 🛡️ Rescate Offline y "Latido" (Heartbeat)
- **Protección contra Fallos Offline**: Si falla la sincronización por internet, el sistema verifica inteligentemente si el reloj se ha reiniciado (ej. a una fecha antigua como 2015).
- **Mecanismo de Heartbeat**: Guarda la hora actual confiable en un archivo local (`last_known.json`) cada minuto.
- **Auto-Recuperación**: Si tu PC pierde la hora o se reinicia mientras está apagada, SetTimePc restaura la hora desde su último estado bueno conocido, evitando errores de certificados y mal funcionamiento del software.

#### 🚀 Integración Perfecta
- **Iniciar con Windows**: Opción integrada para iniciar automáticamente con Windows (minimizado).
- **Bandeja del Sistema (System Tray)**: Se ejecuta silenciosamente en segundo plano. Minimízalo a la bandeja para mantener tu escritorio limpio.
- **Auto-Elevación**: Solicita automáticamente privilegios de Administrador (UAC) requeridos para cambiar la hora del sistema.
- **Ejecutable Independiente**: Disponible como `.exe` portable, sin necesidad de instalar Python.

### Instalación y Uso

#### Método 1: Ejecutable Independiente (Recomendado)
1.  Descarga o ve a `dist/SetTimePc.exe`.
2.  Haz doble clic para ejecutar.
3.  Haz clic en **Sí** en el aviso de "Ejecutar como Administrador".
4.  Activa **Run on Startup** en la interfaz para asegurar que se ejecute cada vez que enciendas la PC.

#### Método 2: Ejecutando desde el Código Fuente
**Requisitos:** Python 3.10+
**Librerías:** `customtkinter`, `ntplib`, `pystray`, `Pillow`, `requests`

1.  Clona el repositorio.
2.  Instala las dependencias:
    ```bash
    pip install customtkinter ntplib pystray Pillow requests
    ```
3.  Ejecuta la aplicación:
    ```bash
    python main.py
    ```

### Desarrollo

#### Construir el Ejecutable
Para compilar el proyecto en un solo archivo `.exe`:
```bash
pip install pyinstaller
pyinstaller --noconsole --onefile --icon=assets/icon.png --add-data "assets/icon.png;assets" --collect-all customtkinter --name SetTimePc main.py
```

### Notas Importantes
*   **Permisos de Administrador**: Cambiar la hora del sistema es una acción protegida en Windows. Esta aplicación *debe* ejecutarse como Administrador. Maneja la solicitud de elevación automáticamente.
*   **Precisión Offline**: Restaurar la hora desde el archivo "Heartbeat" tiene una precisión de aproximadamente ~1 minuto desde el último apagado.

## Licencia
MIT License
