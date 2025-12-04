@echo off
setlocal enabledelayedexpansion

REM ==============================================================================
REM Script de Execução Reprodutível (Windows)
REM Uso: scripts\run_experiment.bat [caminho_config] [seed]
REM ==============================================================================

REM 1. Parâmetros
set "CONFIG_PATH=%~1"
if "%CONFIG_PATH%"=="" set "CONFIG_PATH=configs\config.yaml"

set "SEED=%~2"
if "%SEED%"=="" set "SEED=42"

REM Gera Timestamp (Formato YYYYMMDD_HHMMSS) - Método compatível com Wmic
for /f "tokens=2 delims==" %%I in ('wmic os get localdatetime /value') do set datetime=%%I
set "TIMESTAMP=%datetime:~0,8%_%datetime:~8,6%"

set "RESULTS_DIR=results\%TIMESTAMP%"

echo ========================================================
echo >>> INICIANDO EXPERIMENTO (RUN ID: %TIMESTAMP%)
echo >>> Config: %CONFIG_PATH%
echo >>> Seed: %SEED%
echo >>> Output: %RESULTS_DIR%
echo ========================================================

REM 2. Preparação
if not exist "%RESULTS_DIR%" mkdir "%RESULTS_DIR%"

REM 3. Snapshots
echo >>> [1/3] Criando snapshot do ambiente...
pip freeze > "%RESULTS_DIR%\requirements_snapshot.txt"
git rev-parse HEAD > "%RESULTS_DIR%\commit_hash.txt" 2>NUL
copy /Y "%CONFIG_PATH%" "%RESULTS_DIR%\config_snapshot.yaml" >NUL

REM 4. Execução
echo >>> [2/3] Executando main.py...
echo     (Logs estao sendo salvos em %RESULTS_DIR%\execution.log)

REM No Windows, 'tee' não é nativo, então redirecionamos para arquivo.
python main.py --config "%CONFIG_PATH%" --seed "%SEED%" > "%RESULTS_DIR%\execution.log" 2>&1

REM 5. Organização
echo >>> [3/3] Organizando resultados...

if exist "summary_table.csv" (
    move /Y "summary_table.csv" "%RESULTS_DIR%\" >NUL
    echo     - Tabela resumo movida com sucesso.
)

if exist "results\run_config.yaml" (
    move /Y "results\run_config.yaml" "%RESULTS_DIR%\run_config_debug.yaml" >NUL
)

echo ========================================================
echo >>> SUCESSO!
echo >>> Verifique os resultados em: %RESULTS_DIR%
echo ========================================================
pause