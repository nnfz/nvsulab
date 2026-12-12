#!/bin/bash
echo "(С) Максим Ботников 3515"
for ((a=10; a<=99; a++))
do
    for ((b=10; b<=99; b++))
    do
        if [ $(( (100*a + b) % (a*b) )) -eq 0 ]
        then
            echo "$a $b"
        fi
    done
done
