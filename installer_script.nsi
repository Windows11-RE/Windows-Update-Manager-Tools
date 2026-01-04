; Windows Update管理工具 - NSIS安装脚本
; 只能安装在系统盘，支持管理员权限检查

;--------------------------------
; 包含现代UI
!include "MUI2.nsh"
!include "FileFunc.nsh"
!include "LogicLib.nsh"

;--------------------------------
; 常量定义
!define PRODUCT_NAME "Windows Update管理工具"
!define PRODUCT_VERSION "1.0.0"
!define PRODUCT_PUBLISHER "Windows Update Manager Team"
!define PRODUCT_WEB_SITE "https://github.com/WindowsUpdateManager"
!define PRODUCT_DIR_REGKEY "Software\Microsoft\Windows\CurrentVersion\App Paths\WindowsUpdateManager.exe"
!define PRODUCT_UNINST_KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\${PRODUCT_NAME}"
!define PRODUCT_UNINST_ROOT_KEY "HKLM"

;--------------------------------
; 安装程序属性
Name "${PRODUCT_NAME}"
OutFile "WindowsUpdateManager_Setup.exe"
InstallDir "$PROGRAMFILES\WindowsUpdateManager"
InstallDirRegKey HKLM "${PRODUCT_DIR_REGKEY}" ""
ShowInstDetails show
ShowUnInstDetails show
RequestExecutionLevel admin
BrandingText "${PRODUCT_NAME} v${PRODUCT_VERSION}"

;--------------------------------
; 版本信息
VIProductVersion "1.0.0.0"
VIAddVersionKey "ProductName" "${PRODUCT_NAME}"
VIAddVersionKey "ProductVersion" "${PRODUCT_VERSION}"
VIAddVersionKey "CompanyName" "${PRODUCT_PUBLISHER}"
VIAddVersionKey "FileDescription" "${PRODUCT_NAME} 安装程序"
VIAddVersionKey "FileVersion" "1.0.0.0"
VIAddVersionKey "LegalCopyright" "Copyright © 2024 ${PRODUCT_PUBLISHER}"

;--------------------------------
; 现代UI配置
!define MUI_ABORTWARNING
!define MUI_ICON "${NSISDIR}\Contrib\Graphics\Icons\modern-install.ico"
!define MUI_UNICON "${NSISDIR}\Contrib\Graphics\Icons\modern-uninstall.ico"

; 欢迎页面
!insertmacro MUI_PAGE_WELCOME

; 许可协议页面
!define MUI_LICENSEPAGE_TEXT_TOP "请仔细阅读以下许可协议。您必须接受协议条款才能继续安装。"
!define MUI_LICENSEPAGE_TEXT_BOTTOM "如果您接受协议条款，请点击"我接受"继续安装。"
!insertmacro MUI_PAGE_LICENSE "LICENSE"

; 组件选择页面
!insertmacro MUI_PAGE_COMPONENTS

; 安装目录页面（限制只能安装在系统盘）
!define MUI_DIRECTORYPAGE_TEXT_TOP "安装程序将把 ${PRODUCT_NAME} 安装到以下文件夹。$\r$\n$\r$\n注意：为了确保程序正常运行，只能安装在系统盘（通常是C盘）。"
!define MUI_DIRECTORYPAGE_TEXT_DESTINATION "安装文件夹"
!define MUI_PAGE_CUSTOMFUNCTION_PRE DirectoryPagePre
!insertmacro MUI_PAGE_DIRECTORY

; 安装页面
!insertmacro MUI_PAGE_INSTFILES

; 完成页面
!define MUI_FINISHPAGE_RUN "$INSTDIR\WindowsUpdateManager.exe"
!define MUI_FINISHPAGE_RUN_TEXT "立即运行 ${PRODUCT_NAME}"
!define MUI_FINISHPAGE_SHOWREADME "$INSTDIR\README.md"
!define MUI_FINISHPAGE_SHOWREADME_TEXT "查看使用说明"
!insertmacro MUI_PAGE_FINISH

; 卸载页面
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES

;--------------------------------
; 语言文件
!insertmacro MUI_LANGUAGE "SimpChinese"

;--------------------------------
; 安装程序初始化
Function .onInit
  ; 检查管理员权限
  UserInfo::GetAccountType
  pop $0
  ${If} $0 != "admin"
    MessageBox MB_ICONSTOP "此程序需要管理员权限才能安装。$\r$\n请右键点击安装程序，选择"以管理员身份运行"。"
    Abort
  ${EndIf}
  
  ; 检查系统版本
  ${If} ${AtMostWin7}
    MessageBox MB_ICONSTOP "此程序需要 Windows 10 或更高版本。$\r$\n当前系统版本不受支持。"
    Abort
  ${EndIf}
  
  ; 检查是否已安装
  ReadRegStr $R0 ${PRODUCT_UNINST_ROOT_KEY} "${PRODUCT_UNINST_KEY}" "UninstallString"
  StrCmp $R0 "" done
  
  MessageBox MB_ICONQUESTION|MB_YESNO|MB_DEFBUTTON2 "检测到已安装 ${PRODUCT_NAME}。$\r$\n$\r$\n是否要先卸载现有版本？" IDYES uninst
  Abort
  
uninst:
  ClearErrors
  ExecWait '$R0 _?=$INSTDIR'
  
  IfErrors no_remove_uninstaller done
    no_remove_uninstaller:
  
done:
FunctionEnd

; 目录页面预处理 - 限制只能安装在系统盘
Function DirectoryPagePre
  ; 获取系统盘符
  System::Call 'kernel32::GetSystemDirectory(t .r0, i ${NSIS_MAX_STRLEN})'
  StrCpy $1 $0 3  ; 获取盘符，如 "C:\"
  
  ; 设置默认安装目录为系统盘
  StrCpy $INSTDIR "$1Program Files\WindowsUpdateManager"
  
  ; 检查用户选择的目录是否在系统盘
  Push $INSTDIR
  Call CheckSystemDrive
  Pop $2
  
  ${If} $2 == "0"
    MessageBox MB_ICONEXCLAMATION "为了确保程序正常运行，只能安装在系统盘（$1）。$\r$\n安装目录已自动调整。"
    StrCpy $INSTDIR "$1Program Files\WindowsUpdateManager"
  ${EndIf}
FunctionEnd

; 检查是否为系统盘
Function CheckSystemDrive
  Exch $0  ; 要检查的路径
  Push $1
  Push $2
  
  ; 获取系统盘符
  System::Call 'kernel32::GetSystemDirectory(t .r1, i ${NSIS_MAX_STRLEN})'
  StrCpy $1 $1 1  ; 获取盘符字母
  
  ; 获取安装路径的盘符
  StrCpy $2 $0 1
  
  ; 比较盘符
  ${If} $1 == $2
    StrCpy $0 "1"  ; 是系统盘
  ${Else}
    StrCpy $0 "0"  ; 不是系统盘
  ${EndIf}
  
  Pop $2
  Pop $1
  Exch $0
FunctionEnd

;--------------------------------
; 安装节
Section "主程序文件" SEC01
  SectionIn RO  ; 必选组件
  
  SetOutPath "$INSTDIR"
  SetOverwrite ifnewer
  
  ; 复制主程序文件
  File /r "dist\WindowsUpdateManager\*.*"
  
  ; 复制文档文件
  File "README.md"
  File "LICENSE"
  File "USER_GUIDE.md"
  File "config.ini.example"
  
  ; 创建配置文件
  IfFileExists "$INSTDIR\config.ini" +2 0
  CopyFiles "$INSTDIR\config.ini.example" "$INSTDIR\config.ini"
SectionEnd

Section "桌面快捷方式" SEC02
  CreateShortCut "$DESKTOP\${PRODUCT_NAME}.lnk" "$INSTDIR\WindowsUpdateManager.exe"
SectionEnd

Section "开始菜单快捷方式" SEC03
  CreateDirectory "$SMPROGRAMS\${PRODUCT_NAME}"
  CreateShortCut "$SMPROGRAMS\${PRODUCT_NAME}\${PRODUCT_NAME}.lnk" "$INSTDIR\WindowsUpdateManager.exe"
  CreateShortCut "$SMPROGRAMS\${PRODUCT_NAME}\使用说明.lnk" "$INSTDIR\USER_GUIDE.md"
  CreateShortCut "$SMPROGRAMS\${PRODUCT_NAME}\卸载程序.lnk" "$INSTDIR\uninst.exe"
SectionEnd

Section "开机自启动" SEC04
  ; 创建任务计划程序自启动项
  nsExec::ExecToLog 'schtasks /create /tn "WindowsUpdateManager" /tr "$INSTDIR\WindowsUpdateManager.exe" /sc onlogon /ru SYSTEM /f'
SectionEnd

Section -AdditionalIcons
  WriteIniStr "$INSTDIR\${PRODUCT_NAME}.url" "InternetShortcut" "URL" "${PRODUCT_WEB_SITE}"
  CreateShortCut "$SMPROGRAMS\${PRODUCT_NAME}\项目主页.lnk" "$INSTDIR\${PRODUCT_NAME}.url"
SectionEnd

Section -Post
  WriteUninstaller "$INSTDIR\uninst.exe"
  WriteRegStr HKLM "${PRODUCT_DIR_REGKEY}" "" "$INSTDIR\WindowsUpdateManager.exe"
  WriteRegStr ${PRODUCT_UNINST_ROOT_KEY} "${PRODUCT_UNINST_KEY}" "DisplayName" "$(^Name)"
  WriteRegStr ${PRODUCT_UNINST_ROOT_KEY} "${PRODUCT_UNINST_KEY}" "UninstallString" "$INSTDIR\uninst.exe"
  WriteRegStr ${PRODUCT_UNINST_ROOT_KEY} "${PRODUCT_UNINST_KEY}" "DisplayIcon" "$INSTDIR\WindowsUpdateManager.exe"
  WriteRegStr ${PRODUCT_UNINST_ROOT_KEY} "${PRODUCT_UNINST_KEY}" "DisplayVersion" "${PRODUCT_VERSION}"
  WriteRegStr ${PRODUCT_UNINST_ROOT_KEY} "${PRODUCT_UNINST_KEY}" "URLInfoAbout" "${PRODUCT_WEB_SITE}"
  WriteRegStr ${PRODUCT_UNINST_ROOT_KEY} "${PRODUCT_UNINST_KEY}" "Publisher" "${PRODUCT_PUBLISHER}"
  
  ; 计算安装大小
  ${GetSize} "$INSTDIR" "/S=0K" $0 $1 $2
  IntFmt $0 "0x%08X" $0
  WriteRegDWORD ${PRODUCT_UNINST_ROOT_KEY} "${PRODUCT_UNINST_KEY}" "EstimatedSize" "$0"
SectionEnd

;--------------------------------
; 组件描述
!insertmacro MUI_FUNCTION_DESCRIPTION_BEGIN
  !insertmacro MUI_DESCRIPTION_TEXT ${SEC01} "安装 ${PRODUCT_NAME} 主程序文件（必需）"
  !insertmacro MUI_DESCRIPTION_TEXT ${SEC02} "在桌面创建快捷方式"
  !insertmacro MUI_DESCRIPTION_TEXT ${SEC03} "在开始菜单创建程序组"
  !insertmacro MUI_DESCRIPTION_TEXT ${SEC04} "设置开机自动启动（推荐）"
!insertmacro MUI_FUNCTION_DESCRIPTION_END

;--------------------------------
; 卸载程序
Function un.onUninstSuccess
  HideWindow
  MessageBox MB_ICONINFORMATION|MB_OK "$(^Name) 已成功从您的计算机中移除。"
FunctionEnd

Function un.onInit
  MessageBox MB_ICONQUESTION|MB_YESNO|MB_DEFBUTTON2 "您确实要完全移除 $(^Name) 及其所有的组件？" IDYES +2
  Abort
FunctionEnd

Section Uninstall
  ; 停止程序进程
  nsExec::ExecToLog 'taskkill /f /im WindowsUpdateManager.exe'
  
  ; 删除任务计划程序项
  nsExec::ExecToLog 'schtasks /delete /tn "WindowsUpdateManager" /f'
  
  ; 删除文件
  Delete "$INSTDIR\${PRODUCT_NAME}.url"
  Delete "$INSTDIR\uninst.exe"
  Delete "$INSTDIR\WindowsUpdateManager.exe"
  Delete "$INSTDIR\README.md"
  Delete "$INSTDIR\LICENSE"
  Delete "$INSTDIR\USER_GUIDE.md"
  Delete "$INSTDIR\config.ini.example"
  
  ; 删除程序文件夹（保留用户配置）
  MessageBox MB_ICONQUESTION|MB_YESNO|MB_DEFBUTTON2 "是否删除用户配置文件和日志？$\r$\n$\r$\n选择"否"将保留您的个人设置。" IDYES delete_config
  
  ; 只删除程序文件，保留配置
  RMDir /r "$INSTDIR\_internal"
  Delete "$INSTDIR\*.dll"
  Delete "$INSTDIR\*.pyd"
  Goto cleanup_shortcuts
  
delete_config:
  ; 删除所有文件包括配置
  RMDir /r "$INSTDIR"
  
cleanup_shortcuts:
  ; 删除快捷方式
  Delete "$DESKTOP\${PRODUCT_NAME}.lnk"
  
  ; 删除开始菜单项
  Delete "$SMPROGRAMS\${PRODUCT_NAME}\${PRODUCT_NAME}.lnk"
  Delete "$SMPROGRAMS\${PRODUCT_NAME}\使用说明.lnk"
  Delete "$SMPROGRAMS\${PRODUCT_NAME}\卸载程序.lnk"
  Delete "$SMPROGRAMS\${PRODUCT_NAME}\项目主页.lnk"
  RMDir "$SMPROGRAMS\${PRODUCT_NAME}"
  
  ; 删除注册表项
  DeleteRegKey ${PRODUCT_UNINST_ROOT_KEY} "${PRODUCT_UNINST_KEY}"
  DeleteRegKey HKLM "${PRODUCT_DIR_REGKEY}"
  
  SetAutoClose true
SectionEnd