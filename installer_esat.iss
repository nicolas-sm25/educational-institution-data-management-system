; Script de instalación para ESAT - Gestión Académica y Administrativa (Beta)
#define MyAppName "ESAT Gestión Académica (Beta)"
#define MyAppVersion "0.1.0-beta"
#define MyAppPublisher "ESAT - Educación, Salud, Arte y Turismo"
#define MyAppExeName "ESAT_Gestion_Beta.exe"

[Setup]
; GUID único para identificar la aplicación en Windows
AppId={{8F4E2B91-3C7A-4D1E-9B52-7A1C6E4D902F}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
; Instala en AppData del usuario para evitar bloqueos de permisos de escritura en SQLite y /exports
DefaultDirName={localappdata}\Programs\ESAT_Gestion_Beta
DefaultGroupName={#MyAppName}
AllowNoIcons=yes
; Carpeta de salida del instalador final y nombre del archivo Setup
OutputDir=installer_output
OutputBaseFilename=Setup_ESAT_Gestion_Beta_v0.1
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
; Toma todos los archivos compilados desde dist\ESAT_Gestion_Beta\
Source: "dist\ESAT_Gestion_Beta\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion
Source: "dist\ESAT_Gestion_Beta\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\Desinstalar {#MyAppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent
