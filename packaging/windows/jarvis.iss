; Inno Setup script for the Windows installer. Build the app with PyInstaller first, then run from the
; repository root:   ISCC /DAppVersion=3.2.0 packaging\windows\jarvis.iss
; The installer is written to dist\Jarvis-Setup-v<version>.exe.

#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif

[Setup]
AppId={{8E0F1C5B-4E5A-4C77-9C1B-5A1F3D2E7B90}
AppName=Jarvis
AppVersion={#AppVersion}
AppVerName=Jarvis {#AppVersion}
AppPublisher=Kishan Kumar Rai
AppPublisherURL=https://github.com/kishanrajput23/Jarvis-Desktop-Voice-Assistant
AppSupportURL=https://github.com/kishanrajput23/Jarvis-Desktop-Voice-Assistant/issues
DefaultDirName={autopf}\Jarvis
DefaultGroupName=Jarvis
DisableProgramGroupPage=yes
; Installs for the current user without admin rights; the setup offers an all-users install too.
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
LicenseFile=..\..\LICENSE
OutputDir=..\..\dist
OutputBaseFilename=Jarvis-Setup-v{#AppVersion}
UninstallDisplayIcon={app}\Jarvis.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\..\dist\Jarvis\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\Jarvis"; Filename: "{app}\Jarvis.exe"
Name: "{autodesktop}\Jarvis"; Filename: "{app}\Jarvis.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\Jarvis.exe"; Description: "{cm:LaunchProgram,Jarvis}"; Flags: nowait postinstall skipifsilent
