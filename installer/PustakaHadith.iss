[Setup]
AppId={{7DF2553E-9E62-4ED4-929A-61C71AD1047F}
AppName=PustakaHadith
AppVersion=1.2.1
AppPublisher=opencodemk
DefaultDirName={localappdata}\PustakaHadith
DefaultGroupName=PustakaHadith
OutputDir=..\Output
OutputBaseFilename=PustakaHadith-Setup-1.2.1-x64
SetupIconFile=..\app.ico
Compression=lzma2
SolidCompression=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
UninstallDisplayName=PustakaHadith
UninstallDisplayIcon={app}\PustakaHadith.exe
CloseApplications=yes
RestartApplications=no

[Files]
Source: "..\dist\PustakaHadith\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[InstallDelete]
; Naik taraf daripada 1.2.0: buang pintasan Start Menu lama yang
; berada dalam subfolder supaya tidak tinggal dua pintasan.
Type: files; Name: "{group}\PustakaHadith.lnk"
Type: files; Name: "{group}\Uninstall PustakaHadith.lnk"
Type: dirifempty; Name: "{group}"

[Icons]
; Pintasan Start Menu TERUS di akar menu Mula (bukan subfolder) —
; lebih mudah dicari; ikon diambil daripada EXE aplikasi.
Name: "{autoprograms}\PustakaHadith"; Filename: "{app}\PustakaHadith.exe"; WorkingDir: "{app}"; Comment: "Pustaka Hadith - rujukan hadis"
Name: "{autoprograms}\Uninstall PustakaHadith"; Filename: "{uninstallexe}"; Comment: "Buang Pustaka Hadith"
Name: "{autodesktop}\PustakaHadith"; Filename: "{app}\PustakaHadith.exe"; WorkingDir: "{app}"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Bina ikon atas desktop"; GroupDescription: "Pilihan tambahan:"

[Run]
Filename: "{app}\PustakaHadith.exe"; Description: "Jalankan PustakaHadith sekarang"; Flags: nowait postinstall skipifsilent
