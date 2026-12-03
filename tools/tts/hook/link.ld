SECTIONS { . = 0x01FF8320; .text : { *(.text.entry) *(.text*) *(.rodata*) *(.data*) *(.bss*) *(COMMON) } }
