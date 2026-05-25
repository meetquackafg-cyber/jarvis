#define MyAppName "JARVIS AI Assistant"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "JARVIS"
#define MyAppURL "http://127.0.0.1:8765"
#define MyAppExeName "run.ps1"

[Setup]
AppId={{A1B2C3D4-E5F6-7890-ABCD-EF1234567890}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\JARVIS
DefaultGroupName=JARVIS
AllowNoIcons=yes
OutputDir=installer
OutputBaseFilename=JARVIS_Setup_v{#MyAppVersion}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin
SetupIconFile=frontend\favicon.ico
DisableProgramGroupPage=no
UninstallDisplayIcon={app}\frontend\favicon.ico

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a &desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: checkedonce
Name: "startup"; Description: "Launch JARVIS automatically when &Windows starts"; GroupDescription: "Startup options:"; Flags: checkedonce

[Files]
Source: "run.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "run.ps1"; DestDir: "{app}"; Flags: ignoreversion
Source: "config.json"; DestDir: "{app}"; Flags: ignoreversion
Source: "requirements.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "backend\*"; DestDir: "{app}\backend"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "frontend\*"; DestDir: "{app}\frontend"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "install_deps.ps1"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\JARVIS AI Assistant"; Filename: "{app}\run.ps1"; WorkingDir: "{app}"; IconFilename: "{app}\frontend\favicon.ico"
Name: "{group}\JARVIS Dashboard (Browser)"; Filename: "http://127.0.0.1:8765"; IconFilename: "{app}\frontend\favicon.ico"
Name: "{group}\JARVIS Config"; Filename: "{app}\config.json"
Name: "{group}\Uninstall JARVIS"; Filename: "{uninstallexe}"
Name: "{commondesktop}\JARVIS AI Assistant"; Filename: "{app}\run.ps1"; WorkingDir: "{app}"; Tasks: desktopicon; IconFilename: "{app}\frontend\favicon.ico"
Name: "{userstartup}\JARVIS AI Assistant"; Filename: "{app}\run.ps1"; WorkingDir: "{app}"; Tasks: startup; IconFilename: "{app}\frontend\favicon.ico"

[Run]
Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\install_deps.ps1"""; Description: "Install Python dependencies"; Flags: postinstall nowait runhidden skipifsilent shellexec; StatusMsg: "Installing Python dependencies..."
Filename: "{app}\run.ps1"; Description: "Launch JARVIS now"; Flags: postinstall nowait skipifsilent shellexec; WorkingDir: "{app}"

[UninstallRun]
Filename: "powershell.exe"; Parameters: "-Command ""Stop-Process -Name 'python*' -Force -ErrorAction SilentlyContinue"""; Flags: runhidden

[Code]
function InitializeSetup: Boolean;
begin
  Result := True;
end;
