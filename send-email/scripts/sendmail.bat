@echo off
REM Quick email sender using configured QQ Mail account
REM Usage: sendmail <subject> [body] [recipient] [attachment]

setlocal EnableDelayedExpansion

set SENDER=29012498@qq.com
set PASSWORD=vwmswugjfexfcbch
set DEFAULT_TO=wangjinsong@cebbank.com
set PROVIDER=qq
set SCRIPT_DIR=%~dp0

if "%~1"=="" (
    echo Usage: sendmail ^<subject^> [body] [recipient] [attachment]
    echo Example: sendmail "测试邮件"
    echo Example: sendmail "报告" "请查收" "wangjinsong@cebbank.com" "C:\file.pdf"
    exit /b 1
)

set SUBJECT=%~1
set BODY=%~2
if "%~2"=="" set BODY= 
set TO=%~3
if "%~3"=="" set TO=%DEFAULT_TO%
set ATTACHMENT=%~4

set PYTHON_ARGS=--from "%SENDER%" --password "%PASSWORD%" --to "%TO%" --subject "%SUBJECT%" --body "%BODY%" --provider %PROVIDER%

if not "%ATTACHMENT%"=="" (
    set PYTHON_ARGS=%PYTHON_ARGS% --attachment "%ATTACHMENT%"
)

python "%SCRIPT_DIR%send_email.py" %PYTHON_ARGS%
