@echo off
chcp 65001 >nul
echo ============================================================
echo 曲线提取批处理脚本
echo ============================================================
echo.

REM 激活虚拟环境
call venv\Scripts\activate.bat

REM 处理fig1 （需要用户确认坐标轴范围）
echo [1/6] 处理 fig1.png ...
python curve_extractor.py test\fig1.png --xmin 4 --xmax 5 --xstep 0.25 --ymin -1 --ymax 4 --ystep 1 --samples 500 --adaptive
echo.

REM 处理fig2 （需要用户确认坐标轴范围）
echo [2/6] 处理 fig2.png ...
python curve_extractor.py test\fig2.png --xmin 0 --xmax 720 --xstep 90 --ymin 0 --ymax 2 --ystep 0.2 --samples 500 --adaptive
echo.

REM 处理fig3 （需要用户确认坐标轴范围）
echo [3/6] 处理 fig3.png ...
python curve_extractor.py test\fig3.png --xmin 0 --xmax 1 --xstep 0.25 --ymin -4 --ymax 8 --ystep 2 --samples 500 --adaptive
echo.

REM 处理fig4（需要用户确认坐标轴范围）
echo [4/6] 处理 fig4.png ...
python curve_extractor.py test\fig4.png --xmin 0 --xmax 1 --xstep 0.25 --ymin 0 --ymax 1.5 --ystep 0.5 --samples 500 --adaptive
echo.

REM 处理fig5（需要用户确认坐标轴范围）
echo [5/6] 处理 fig5.png ...
python curve_extractor.py test\fig5.png --xmin 0 --xmax 0.5 --xstep 0.25 --ymin -7.5 --ymax 7.5 --ystep 5 --samples 500 --adaptive
echo.

REM 处理fig6（需要用户确认坐标轴范围）
echo [6/6] 处理 fig6.png ...
python curve_extractor.py test\fig6.png --xmin 0 --xmax 1 --xstep 0.25 --ymin -1 --ymax 1 --ystep 0.5 --samples 500 --adaptive 
echo.

echo ============================================================
echo 批处理完成！
echo ============================================================
echo 输出文件保存在 test 目录下

REM 注销虚拟环境
deactivate

pause
