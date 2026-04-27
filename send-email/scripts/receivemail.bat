@echo off
REM Quick email receiver using configured QQ Mail account
REM Usage: receivemail [options]

setlocal EnableDelayedExpansion

set EMAIL=29012498@qq.com
set PASSWORD=vwmswugjfexfcbch
set PROVIDER=qq
set SCRIPT_DIR=%~dp0

set LIMIT=20
set UNREAD=
set TODAY=
set FROM=
set SUBJECT=

:parse_args
if "%~1"=="" goto execute
if /i "%~1"=="-u" set UNREAD=--unread& shift & goto parse_args
if /i "%~1"=="--unread" set UNREAD=--unread& shift & goto parse_args
if /i "%~1"=="-t" set TODAY=--today& shift & goto parse_args
if /i "%~1"=="--today" set TODAY=--today& shift & goto parse_args
if /i "%~1"=="-n" set LIMIT=%~2& shift & shift & goto parse_args
if /i "%~1"=="--limit" set LIMIT=%~2& shift & shift & goto parse_args
if /i "%~1"=="-f" set FROM=--from "%~2"& shift & shift & goto parse_args
if /i "%~1"=="--from" set FROM=--from "%~2"& shift & shift & goto parse_args
if /i "%~1"=="-s" set SUBJECT=--subject "%~2"& shift & shift & goto parse_args
if /i "%~1"=="--subject" set SUBJECT=--subject "%~2"& shift & shift & goto parse_args
shift
goto parse_args

:execute
set PYTHON_ARGS=--email "%EMAIL%" --password "%PASSWORD%" --provider %PROVIDER% --limit %LIMIT% %UNREAD% %TODAY% %FROM% %SUBJECT%

python "%SCRIPT_DIR%receive_email.py" %PYTHON_ARGS%
