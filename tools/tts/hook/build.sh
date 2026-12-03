#!/bin/bash
# rebuild hook.bin after changing uk2kana2.py rules: needs gcc-arm-none-eabi
set -e; cd "$(dirname "$0")"
cp ../uk2kana2.py . && python3 gen_c.py
arm-none-eabi-gcc -marm -mcpu=arm946e-s -Os -ffreestanding -nostdlib -fno-builtin -fno-pic -c hook.c -o hook.o
arm-none-eabi-gcc -marm -mcpu=arm946e-s -c entry.S -o entry.o
arm-none-eabi-ld -T link.ld entry.o hook.o -o hook.elf && arm-none-eabi-objcopy -O binary hook.elf hook.bin
