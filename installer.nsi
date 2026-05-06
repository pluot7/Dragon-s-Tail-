; Dragon's Tail 安装包脚本
; 编译方式: "D:\nsis\makensis.exe" installer.nsi

Unicode true

; ====== 版本信息 ======
!define PRODUCT_NAME "Dragon's Tail"
!define PRODUCT_VERSION "1.0.0"
!define PRODUCT_PUBLISHER "Dragon's Tail Dev"
!define PRODUCT_WEB_SITE "https://dragons-tail.game"
!define PRODUCT_DIR "$LOCALAPPDATA\DragonsTail"
!define PRODUCT_UNINSTALL_KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\${PRODUCT_NAME}"

Name "${PRODUCT_NAME} ${PRODUCT_VERSION}"
OutFile "dist\DragonsTail_Setup.exe"
InstallDir "${PRODUCT_DIR}"
RequestExecutionLevel user  ; 无需管理员权限

; ====== 界面设置 ======
ShowInstDetails show
ShowUnInstDetails show

; ====== 语言 ======
!include "MUI2.nsh"

!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH

!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES

!insertmacro MUI_LANGUAGE "SimpChinese"
!insertmacro MUI_LANGUAGE "English"

; ====== 安装段 ======
Section "Install" SEC01
  SetOutPath "$INSTDIR"
  
  ; 复制所有文件
  File /r "dist\DragonsTail\*.*"
  
  ; 创建桌面快捷方式（所有用户）
  CreateShortCut "$DESKTOP\${PRODUCT_NAME}.lnk" "$INSTDIR\DragonsTail.exe" ""
  
  ; 创建开始菜单快捷方式
  CreateDirectory "$SMPROGRAMS\${PRODUCT_NAME}"
  CreateShortCut "$SMPROGRAMS\${PRODUCT_NAME}\${PRODUCT_NAME}.lnk" "$INSTDIR\DragonsTail.exe" ""
  CreateShortCut "$SMPROGRAMS\${PRODUCT_NAME}\卸载 ${PRODUCT_NAME}.lnk" "$INSTDIR\uninstall.exe" ""
  
  ; 写入卸载信息
  WriteUninstaller "$INSTDIR\uninstall.exe"
  WriteRegStr HKCU "${PRODUCT_UNINSTALL_KEY}" "DisplayName" "${PRODUCT_NAME}"
  WriteRegStr HKCU "${PRODUCT_UNINSTALL_KEY}" "DisplayVersion" "${PRODUCT_VERSION}"
  WriteRegStr HKCU "${PRODUCT_UNINSTALL_KEY}" "Publisher" "${PRODUCT_PUBLISHER}"
  WriteRegStr HKCU "${PRODUCT_UNINSTALL_KEY}" "URLInfoAbout" "${PRODUCT_WEB_SITE}"
  WriteRegStr HKCU "${PRODUCT_UNINSTALL_KEY}" "DisplayIcon" "$INSTDIR\DragonsTail.exe"
  WriteRegStr HKCU "${PRODUCT_UNINSTALL_KEY}" "UninstallString" "$INSTDIR\uninstall.exe"
  WriteRegDWORD HKCU "${PRODUCT_UNINSTALL_KEY}" "NoModify" 1
  WriteRegDWORD HKCU "${PRODUCT_UNINSTALL_KEY}" "NoRepair" 1
SectionEnd

; ====== 卸载段 ======
Section "Uninstall"
  ; 删除快捷方式
  Delete "$DESKTOP\${PRODUCT_NAME}.lnk"
  RMDir /r "$SMPROGRAMS\${PRODUCT_NAME}"
  
  ; 删除安装目录（包含所有文件和 uninstall.exe 自身）
  RMDir /r "$INSTDIR"
  
  ; 删除注册表卸载信息
  DeleteRegKey HKCU "${PRODUCT_UNINSTALL_KEY}"
SectionEnd
