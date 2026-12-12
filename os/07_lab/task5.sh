#!/bin/bash
echo "(С) Максим Ботников 3515"
read -p "x1 y1 x2 y2: " x1 y1 x2 y2
dx=$((x1 - x2))
dy=$((y1 - y2))
dx=${dx#-}
dy=${dy#-}
if [ $dx -eq $dy ]
then
    echo "Да"
else
    echo "Нет"
fi
