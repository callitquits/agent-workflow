@echo off
REM ============================================================
REM  safety_guard_fn.bat — guard BODY, called by the doskey
REM  macros set up in safety_guard.bat. Do not run this file
REM  directly (it expects: command-name + args).
REM
REM  %1 = DEL | RMDIR | GITCLEAN | GITRESET | GITCHECKOUT
REM ============================================================
setlocal EnableExtensions
set "sg_rc=0"
set "sg_what=%~1 %2 %3 %4 %5 %6 %7 %8 %9"

echo.
echo  !!! DESTRUCTIVE COMMAND INTERCEPTED !!!
echo   Command: %sg_what%
set /p "sg_a=  Approve? (yes/no): "

if /i not "%sg_a%"=="yes" (
    echo   ABORTED - nothing was done.
    set "sg_rc=1"
    goto :sg_restore
)

REM Remove this command's macro so the real builtin/executable
REM runs below (prevents infinite re-interception), then
REM restore it after we're done.
if "%~1"=="DEL"         doskey del= /insert
if "%~1"=="RMDIR"       doskey rmdir= /insert
if "%~1"=="GITCLEAN"    doskey "git clean"= /insert
if "%~1"=="GITRESET"    doskey "git reset"= /insert
if "%~1"=="GITCHECKOUT" doskey "git checkout"= /insert

if not "%~1"=="DEL" goto :sg_chk_rmdir
shift
call del %*
set "sg_rc=%errorlevel%"
goto :sg_restore

:sg_chk_rmdir
if not "%~1"=="RMDIR" goto :sg_chk_gitclean
shift
call rmdir %*
set "sg_rc=%errorlevel%"
goto :sg_restore

:sg_chk_gitclean
if not "%~1"=="GITCLEAN" goto :sg_chk_gitreset
call git clean
set "sg_rc=%errorlevel%"
goto :sg_restore

:sg_chk_gitreset
if not "%~1"=="GITRESET" goto :sg_chk_gitcheckout
shift
call git reset %*
set "sg_rc=%errorlevel%"
goto :sg_restore

:sg_chk_gitcheckout
shift
call git checkout %*
set "sg_rc=%errorlevel%"
goto :sg_restore

:sg_restore
if "%~1"=="DEL"         doskey del=@call "%~dp0safety_guard_fn.bat" DEL $*
if "%~1"=="RMDIR"       doskey rmdir=@call "%~dp0safety_guard_fn.bat" RMDIR $*
if "%~1"=="GITCLEAN"    doskey "git clean"=@call "%~dp0safety_guard_fn.bat" GITCLEAN
if "%~1"=="GITRESET"    doskey "git reset"=@call "%~dp0safety_guard_fn.bat" GITRESET $*
if "%~1"=="GITCHECKOUT" doskey "git checkout"=@call "%~dp0safety_guard_fn.bat" GITCHECKOUT $*
endlocal & exit /b %sg_rc%
