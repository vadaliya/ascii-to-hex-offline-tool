; Inno Setup Script for ASCII to Hex (Per-User, No Admin Required)
; Build first with: pyinstaller "ASCII to Hex Installer.spec" --noconfirm
; Then compile with Inno Setup: iscc installer.iss

#define MyAppName "ASCII to Hex"
#ifndef MyAppVersion
  #define MyAppVersion "2.0.0"
#endif
#define MyAppPublisher "Bhargav Vadaliya"
#define MyAppURL "https://github.com/vadaliya/ascii-to-hex-offline-tool"
#define MyAppExeName "ASCII to Hex.exe"

[Setup]
AppId={{8F4E7A21-6C3D-4B9E-9A12-3D5E7F8C9A01}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}
; Per-user install in %LocalAppData%\Programs\ASCII to Hex (no UAC / admin rights required)
PrivilegesRequired=lowest
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
AllowNoIcons=yes
LicenseFile=LICENSE
OutputDir=release_assets
OutputBaseFilename=ascii-to-hex-v{#MyAppVersion}-windows-x64-setup
SetupIconFile=ASCII_to_HEX.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "dist\ASCII to Hex\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent
