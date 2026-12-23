; Instalador da tradução PT-BR de The Maw
; Compilar: ISCC.exe TheMaw_PTBR.iss   (antes: ferramentas\aplica.py, monta.py e imagens_instalador.py)
; A tradução acrescenta dados no fim de 2 pacotes .hha, troca a tabela deles e alguns bytes do TheMaw.exe (janela de abertura).
; Desinstalar = cortar o que foi acrescentado e devolver a tabela e os bytes originais.

#define AppVer "1.0"
#define Repo "TheMaw-PTBR"

#ifdef Teste
  #define MeuId "{{3B8E51C7-0000-4D26-8A74-C1F09E6D42AA}"
#else
  #define MeuId "{{3B8E51C7-92DA-4D26-8A74-C1F09E6D42B8}"
#endif

[Setup]
AppId={#MeuId}
AppName=The Maw - Tradução PT-BR
AppVersion={#AppVer}
AppVerName=The Maw - Tradução PT-BR {#AppVer}
AppPublisher=Flash21
DefaultDirName={code:GetGameDir}
AppendDefaultDirName=no
DirExistsWarning=no
DisableProgramGroupPage=yes
UsePreviousAppDir=no
DisableWelcomePage=no
DisableDirPage=yes
DisableReadyPage=no
UninstallFilesDir={app}\PTBR_Traducao
UninstallDisplayName=The Maw - Tradução PT-BR
PrivilegesRequired=admin
WizardStyle=modern
WizardImageFile=imagens\wizard.bmp
WizardSmallImageFile=imagens\wizard_pequena.bmp
SetupIconFile=imagens\icone.ico
UninstallDisplayIcon={uninstallexe}
Compression=lzma2/max
SolidCompression=yes
LZMANumBlockThreads=4
OutputDir=saida
#ifdef Teste
OutputBaseFilename=teste
#else
OutputBaseFilename=TheMaw_Traducao_PTBR_v{#AppVer}
#endif
ShowLanguageDialog=no

[Languages]
Name: "ptbr"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Messages]
WelcomeLabel2=Este assistente vai instalar a tradução para português do Brasil de The Maw (versão Steam): menus, tutoriais, avisos, conquistas dentro do jogo, créditos e a janela de abertura.%n%nA tradução ocupa o lugar do inglês.%n%nFeche o jogo antes de continuar.
FinishedHeadingLabel=Tradução instalada!
FinishedLabel=A tradução PT-BR de The Maw foi aplicada. É só abrir o jogo pela Steam.%n%nSe a Steam restaurar os arquivos do jogo, basta executar este instalador de novo.
FinishedLabelNoIcons=A tradução PT-BR de The Maw foi aplicada. É só abrir o jogo pela Steam.%n%nSe a Steam restaurar os arquivos do jogo, basta executar este instalador de novo.
BeveledLabel=Tradução PT-BR: Flash21

[Files]
Source: "arquivos\*_ptbr.bin"; DestDir: "{tmp}"; Flags: dontcopy
Source: "arquivos\*_original.bin"; DestDir: "{app}\PTBR_Traducao"; Flags: ignoreversion
Source: "imagens\creditos.bmp"; DestDir: "{tmp}"; Flags: dontcopy
Source: "LEIAME.txt"; DestDir: "{app}\PTBR_Traducao"; Flags: ignoreversion isreadme

[UninstallDelete]
Type: filesandordirs; Name: "{app}\PTBR_Traducao"

[Code]
const
  GAMEDIR = 'The Maw';
  GAMEEXE = 'TheMaw.exe';

  PACOTE = 'content\loadonly.hha';
  TEXTURAS = 'content\textures.hha';


var
  ExePage: TInputFileWizardPage;
  StatusLabel: TNewStaticText;
  Progresso: TOutputProgressWizardPage;

function JogoEm(Dir: String): Boolean;
begin
  Result := FileExists(AddBackslash(Dir) + GAMEEXE) and
            FileExists(AddBackslash(Dir) + PACOTE) and
            FileExists(AddBackslash(Dir) + TEXTURAS);
end;

function SteamLibDir(Lib: String): String;
begin
  Result := AddBackslash(Lib) + 'steamapps\common\' + GAMEDIR;
end;

// procura nas bibliotecas da Steam e em caminhos comuns de todas as unidades
function BuscaJogo: String;
var
  Steam, Line, P: String;
  Lines: TArrayOfString;
  I, A, B: Integer;
  L: Char;
begin
  Result := '';
  if not RegQueryStringValue(HKCU, 'Software\Valve\Steam', 'SteamPath', Steam) then
    if not RegQueryStringValue(HKLM, 'SOFTWARE\WOW6432Node\Valve\Steam', 'InstallPath', Steam) then
      Steam := '';
  StringChangeEx(Steam, '/', '\', True);
  if (Steam <> '') and JogoEm(SteamLibDir(Steam)) then begin
    Result := SteamLibDir(Steam); exit;
  end;
  if (Steam <> '') and LoadStringsFromFile(AddBackslash(Steam) + 'steamapps\libraryfolders.vdf', Lines) then
    for I := 0 to GetArrayLength(Lines) - 1 do begin
      Line := Trim(Lines[I]);
      if Pos('"path"', Line) = 1 then begin
        P := Copy(Line, 7, Length(Line));
        A := Pos('"', P);
        if A > 0 then begin
          P := Copy(P, A + 1, Length(P));
          B := Pos('"', P);
          if B > 0 then begin
            P := Copy(P, 1, B - 1);
            StringChangeEx(P, '\\', '\', True);
            if JogoEm(SteamLibDir(P)) then begin
              Result := SteamLibDir(P); exit;
            end;
          end;
        end;
      end;
    end;
  for I := Ord('C') to Ord('Z') do begin
    L := Chr(I);
    if not DirExists(L + ':\') then continue;
    if JogoEm(SteamLibDir(L + ':\Program Files (x86)\Steam')) then Result := SteamLibDir(L + ':\Program Files (x86)\Steam')
    else if JogoEm(SteamLibDir(L + ':\Program Files\Steam')) then Result := SteamLibDir(L + ':\Program Files\Steam')
    else if JogoEm(SteamLibDir(L + ':\SteamLibrary')) then Result := SteamLibDir(L + ':\SteamLibrary')
    else if JogoEm(SteamLibDir(L + ':\Steam')) then Result := SteamLibDir(L + ':\Steam')
    else if JogoEm(SteamLibDir(L + ':\Games\SteamLibrary')) then Result := SteamLibDir(L + ':\Games\SteamLibrary')
    else if JogoEm(SteamLibDir(L + ':\Games\Steam')) then Result := SteamLibDir(L + ':\Games\Steam')
    else if JogoEm(SteamLibDir(L + ':\Jogos\SteamLibrary')) then Result := SteamLibDir(L + ':\Jogos\SteamLibrary')
    else if JogoEm(SteamLibDir(L + ':\Jogos\Steam')) then Result := SteamLibDir(L + ':\Jogos\Steam');
    if Result <> '' then exit;
  end;
end;

function GetGameDir(Param: String): String;
begin
  Result := BuscaJogo;
  if Result = '' then Result := ExpandConstant('{commonpf32}\Steam\steamapps\common\') + GAMEDIR;
end;

procedure AtualizaStatus(Achou: Boolean);
begin
  if Achou then
    StatusLabel.Caption := 'Jogo encontrado automaticamente. Confira o caminho acima e clique em Avançar.'
  else
    StatusLabel.Caption := 'Não encontrei o jogo automaticamente. Clique em Procurar e selecione o "' + GAMEEXE + '".';
end;

procedure BuscaClick(Sender: TObject);
var
  D: String;
begin
  StatusLabel.Caption := 'Procurando...';
  D := BuscaJogo;
  if D <> '' then ExePage.Values[0] := AddBackslash(D) + GAMEEXE;
  AtualizaStatus(D <> '');
end;

procedure FaixaCreditos(Pagina: TNewNotebookPage; Texto: TNewStaticText);
var
  Img: TBitmapImage;
begin
  Img := TBitmapImage.Create(WizardForm);
  Img.Parent := Pagina;
  Img.Stretch := True;
  Img.Left := Texto.Left;
  Img.Width := Texto.Width;
  Img.Height := Img.Width * 120 div 760;
  Img.Top := Pagina.Height - Img.Height - ScaleY(14);
  Img.Bitmap.LoadFromFile(ExpandConstant('{tmp}\creditos.bmp'));
  if Texto.Top + Texto.Height > Img.Top - ScaleY(6) then
    Texto.Height := Img.Top - ScaleY(6) - Texto.Top;
end;

procedure AbreApoio(Sender: TObject);
var
  Err: Integer;
begin
  ShellExecAsOriginalUser('open', 'https://livepix.gg/flash21', '', '', SW_SHOWNORMAL, ewNoWait, Err);
end;

procedure AbreRepo(Sender: TObject);
var
  Err: Integer;
begin
  ShellExecAsOriginalUser('open', 'https://github.com/Flash2021/{#Repo}', '', '', SW_SHOWNORMAL, ewNoWait, Err);
end;

function CriaLink(Y: Integer; Texto: String): TNewStaticText;
begin
  Result := TNewStaticText.Create(WizardForm);
  Result.Parent := WizardForm.FinishedPage;
  Result.Left := WizardForm.FinishedLabel.Left;
  Result.Top := Y;
  Result.Caption := Texto;
  Result.Font.Color := clBlue;
  Result.Font.Style := [fsUnderline];
  Result.Cursor := crHand;
end;

procedure LinksApoio;
var
  Y: Integer;
  L: TNewStaticText;
begin
  { logo acima da faixa de créditos (mesma conta de FaixaCreditos) }
  Y := WizardForm.FinishedPage.Height - (WizardForm.FinishedLabel.Width * 120 div 760) - ScaleY(14) - ScaleY(8) - ScaleY(34);
  L := CriaLink(Y, 'Apoie o tradutor (opcional): livepix.gg/flash21');
  L.OnClick := @AbreApoio;
  L := CriaLink(Y + ScaleY(17), 'Arquivos da tradução no GitHub');
  L.OnClick := @AbreRepo;
  if WizardForm.FinishedLabel.Top + WizardForm.FinishedLabel.Height > Y - ScaleY(6) then
    WizardForm.FinishedLabel.Height := Y - ScaleY(6) - WizardForm.FinishedLabel.Top;
end;

procedure InitializeWizard;
var
  D: String;
  Btn: TNewButton;
begin
  ExtractTemporaryFile('creditos.bmp');
  FaixaCreditos(WizardForm.WelcomePage, WizardForm.WelcomeLabel2);
  FaixaCreditos(WizardForm.FinishedPage, WizardForm.FinishedLabel);
  LinksApoio;
  WizardForm.BeveledLabel.Font.Color := $8C3A22;
  WizardForm.BeveledLabel.Font.Style := [fsBold];
  ExePage := CreateInputFilePage(wpWelcome, 'Localizar o jogo',
    'Selecione o executável de The Maw.',
    'Selecione o arquivo "' + GAMEEXE + '" que fica na pasta do jogo.' + #13#10 +
    'Na Steam: clique com o botão direito no jogo > Gerenciar > Ver arquivos locais.');
  ExePage.Add('Executável do jogo:', 'The Maw|' + GAMEEXE + '|Executáveis (*.exe)|*.exe', '.exe');
  Btn := TNewButton.Create(ExePage);
  Btn.Parent := ExePage.Surface;
  Btn.Caption := 'Busca automática';
  Btn.Width := ScaleX(140);
  Btn.Height := WizardForm.NextButton.Height;
  Btn.Top := ExePage.Edits[0].Top + ExePage.Edits[0].Height + ScaleY(12);
  Btn.Left := 0;
  Btn.OnClick := @BuscaClick;
  StatusLabel := TNewStaticText.Create(ExePage);
  StatusLabel.Parent := ExePage.Surface;
  StatusLabel.Top := Btn.Top + Btn.Height + ScaleY(10);
  StatusLabel.Left := 0;
  StatusLabel.Width := ExePage.SurfaceWidth;
  StatusLabel.AutoSize := False;
  StatusLabel.WordWrap := True;
  StatusLabel.Height := ScaleY(40);
  Progresso := CreateOutputProgressPage('Aplicando a tradução', 'Aguarde, isso leva alguns segundos.');
  D := WizardForm.DirEdit.Text;          // /DIR= da linha de comando, ou o padrão (busca automática)
  if not JogoEm(D) then D := BuscaJogo;
  if D <> '' then ExePage.Values[0] := AddBackslash(D) + GAMEEXE;
  AtualizaStatus(D <> '');
end;

function NextButtonClick(CurPageID: Integer): Boolean;
var
  Exe: String;
begin
  Result := True;
  if CurPageID = ExePage.ID then begin
    Exe := Trim(ExePage.Values[0]);
    if (Exe = '') or not FileExists(Exe) then begin
      MsgBox('Selecione o arquivo "' + GAMEEXE + '".', mbError, MB_OK);
      Result := False;
    end else if CompareText(ExtractFileName(Exe), GAMEEXE) <> 0 then begin
      MsgBox('O arquivo escolhido não é o "' + GAMEEXE + '".' + #13#10 +
             'Selecione o executável que fica na pasta do jogo.', mbError, MB_OK);
      Result := False;
    end else if not JogoEm(ExtractFileDir(Exe)) then begin
      MsgBox('Não encontrei o arquivo "content\loadonly.hha" na pasta do executável escolhido.', mbError, MB_OK);
      Result := False;
    end else
      WizardForm.DirEdit.Text := ExtractFileDir(Exe);
  end;
end;

procedure Trecho(D, B: TFileStream; Pos, Qtd: Integer);
begin
  D.Seek(Pos, soFromBeginning);
  D.CopyFrom(B, Qtd, Qtd);
end;

#include "dados.iss"

function Tamanho(F: String): Int64;
begin
  if not FileSize64(F, Result) then Result := -1;
end;

function Sha(F: String): String;
begin
  try
    Result := Lowercase(GetSHA1OfFile(F));
  except
    Result := '?';
  end;
end;

// SHA-1 de um trecho do arquivo ('?' se não der para ler)
function ShaTrecho(F: String; Pos, Qtd: Int64): String;
var
  E, S: TFileStream;
  T: String;
begin
  Result := '?';
  T := ExpandConstant('{tmp}\trecho.bin');
  try
    E := TFileStream.Create(F, fmOpenRead or fmShareDenyNone);
    try
      E.Seek(Pos, soFromBeginning);
      S := TFileStream.Create(T, fmCreate);
      try
        S.CopyFrom(E, Qtd, 1048576);
      finally
        S.Free;
      end;
    finally
      E.Free;
    end;
    Result := Sha(T);
  except
    Result := '?';
  end;
  DeleteFile(T);
end;

// troca os bytes da janela de abertura (Bin = exe_ptbr.bin ou exe_original.bin)
function RemendaExe(F, Bin: String): Boolean;
var
  D, B: TFileStream;
begin
  Result := False;
  try
    D := TFileStream.Create(F, fmOpenReadWrite or fmShareExclusive);
    try
      B := TFileStream.Create(Bin, fmOpenRead or fmShareDenyNone);
      try
        TrechosExe(D, B);
        Result := True;
      finally
        B.Free;
      end;
    finally
      D.Free;
    end;
  except
    Log('RemendaExe: ' + GetExceptionMessage);
  end;
end;

// Tam = tamanho original; Tab = arquivo da tabela; Bin = o que vai no fim ('' = nada, volta ao original)
function GravaPacote(F: String; Tam: Integer; Tab, Bin: String): Boolean;
var
  D, B: TFileStream;
  Q: Int64;
begin
  Result := False;
  try
    D := TFileStream.Create(F, fmOpenReadWrite or fmShareExclusive);
    try
      if Bin <> '' then begin
        D.Size := Tam;
        D.Seek(Tam, soFromBeginning);
        Q := Tamanho(Bin);
        B := TFileStream.Create(Bin, fmOpenRead or fmShareDenyNone);
        try
          D.CopyFrom(B, Q, 1048576);
        finally
          B.Free;
        end;
      end;
      Q := Tamanho(Tab);
      B := TFileStream.Create(Tab, fmOpenRead or fmShareDenyNone);
      try
        D.Seek(0, soFromBeginning);
        D.CopyFrom(B, Q, 1048576);
      finally
        B.Free;
      end;
      if Bin = '' then D.Size := Tam;
      Result := True;
    finally
      D.Free;
    end;
  except
    Log('GravaPacote: ' + GetExceptionMessage);
  end;
end;

// o miolo original continua no lugar mesmo com a tradução instalada
function PacoteConhecido(F: String; Tam, Tab: Integer; ShaMeio: String): Boolean;
begin
  Result := (Tamanho(F) >= Tam) and (ShaTrecho(F, Tab, Tam - Tab) = ShaMeio);
end;

function ExeConhecido(F: String): Boolean;
begin
  Result := (Sha(F) = EXE_SHA) or (Sha(F) = EXE_SHA_PT);
end;

function PodeGravar(F: String): Boolean;
var
  D: TFileStream;
begin
  Result := False;
  try
    D := TFileStream.Create(F, fmOpenReadWrite or fmShareExclusive);
    D.Free;
    Result := True;
  except
    Log('PodeGravar: ' + F + ': ' + GetExceptionMessage);
  end;
end;

// devolve cada arquivo ao original; não toca em arquivo que esta tradução não reconhece
function RestauraTudo(Dir, Orig: String): Boolean;
var
  F: String;
begin
  Result := True;
  F := Dir + PACOTE;
  if PacoteConhecido(F, LOADONLY_TAM, LOADONLY_TAB, LOADONLY_SHA_MEIO) and (Sha(F) <> LOADONLY_SHA) then
    Result := GravaPacote(F, LOADONLY_TAM, Orig + 'loadonly_tab_original.bin', '') and Result;
  F := Dir + TEXTURAS;
  if PacoteConhecido(F, TEXTURES_TAM, TEXTURES_TAB, TEXTURES_SHA_MEIO) and (Sha(F) <> TEXTURES_SHA) then
    Result := GravaPacote(F, TEXTURES_TAM, Orig + 'textures_tab_original.bin', '') and Result;
  F := Dir + GAMEEXE;
  if (Tamanho(F) = EXE_TAM) and (Sha(F) = EXE_SHA_PT) then
    Result := RemendaExe(F, Orig + 'exe_original.bin') and Result;
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  G, T, Ruim: String;
  Ok: Boolean;
begin
  Result := '';
  G := AddBackslash(WizardDirValue);
  T := ExpandConstant('{tmp}\');
  Progresso.SetText('Conferindo a versão do jogo...', '');
  Progresso.SetProgress(0, 4);
  Progresso.Show;
  try
    // 1) confere tudo antes de mexer no jogo
    if not (PodeGravar(G + 'Maw.bin') and PodeGravar(G + GAMEEXE) and PodeGravar(G + PACOTE) and PodeGravar(G + TEXTURAS)) then begin
      Result := 'Não consegui abrir os arquivos do jogo para gravar. Feche o jogo e tente de novo. Nada foi alterado.';
      exit;
    end;
    Ruim := '';
    if not PacoteConhecido(G + PACOTE, LOADONLY_TAM, LOADONLY_TAB, LOADONLY_SHA_MEIO) then Ruim := PACOTE
    else if not PacoteConhecido(G + TEXTURAS, TEXTURES_TAM, TEXTURES_TAB, TEXTURES_SHA_MEIO) then Ruim := TEXTURAS
    else if not ExeConhecido(G + GAMEEXE) then Ruim := GAMEEXE;
    if Ruim <> '' then begin
      Result := 'O arquivo "' + Ruim + '" não é da versão para a qual a tradução foi feita' +
                ' (o jogo pode ter sido atualizado ou ter outra modificação).' + #13#10#13#10 +
                'Nada foi alterado. Na Steam, use "Verificar integridade dos arquivos" e execute o instalador de novo.' +
                ' Se o erro continuar, o jogo foi atualizado e a tradução precisa ser ajustada.';
      exit;
    end;
    try
      ExtractTemporaryFiles('*_ptbr.bin');
      ExtractTemporaryFiles('{app}\PTBR_Traducao\*_original.bin');
    except
      Result := 'Não foi possível descompactar a tradução (falta de espaço em disco?). Nada foi alterado.';
      exit;
    end;
    if (Sha(T + 'loadonly_ptbr.bin') <> LOADONLY_BIN) or (Sha(T + 'textures_ptbr.bin') <> TEXTURES_BIN) then begin
      Result := 'O instalador parece estar corrompido. Baixe de novo. Nada foi alterado.';
      exit;
    end;
    // 2) aplica; se algo falhar, volta tudo ao original
    Progresso.SetText('Gravando a tradução no jogo...', '');
    Progresso.SetProgress(1, 4);
    Ok := GravaPacote(G + PACOTE, LOADONLY_TAM, T + 'loadonly_tab_ptbr.bin', T + 'loadonly_ptbr.bin') and (Sha(G + PACOTE) = LOADONLY_SHA_PT);
    Progresso.SetProgress(2, 4);
    Ok := Ok and GravaPacote(G + TEXTURAS, TEXTURES_TAM, T + 'textures_tab_ptbr.bin', T + 'textures_ptbr.bin') and (Sha(G + TEXTURAS) = TEXTURES_SHA_PT);
    Progresso.SetProgress(3, 4);
    Ok := Ok and RemendaExe(G + GAMEEXE, T + 'exe_ptbr.bin') and (Sha(G + GAMEEXE) = EXE_SHA_PT);
    Progresso.SetProgress(4, 4);
    if not Ok then begin
      if RestauraTudo(G, T + '{app}\PTBR_Traducao\') then
        Result := 'Não foi possível gravar a tradução (falta de espaço em disco?). O jogo voltou ao original.'
      else
        Result := 'Não foi possível gravar a tradução. Na Steam, use "Verificar integridade dos arquivos" para restaurar o jogo.';
    end;
  finally
    Progresso.Hide;
  end;
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  G: String;
begin
  if CurUninstallStep <> usUninstall then exit;
  G := ExpandConstant('{app}\');
  while not (PodeGravar(G + 'Maw.bin') and RestauraTudo(G, G + 'PTBR_Traducao\')) do
    if SuppressibleMsgBox('Não foi possível restaurar os arquivos do jogo (talvez ele esteja aberto).' + #13#10#13#10 +
              'Feche o jogo e clique em OK para tentar de novo.', mbError, MB_OKCANCEL, IDCANCEL) <> IDOK then break;
end;
