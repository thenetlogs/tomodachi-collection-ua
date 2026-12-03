    .arm
    .section .text.entry,"ax"
    .global entry
entry:
    push {r0,r2,r3,lr}
    mov r0, r1
    bl uk_translit
    mov r1, r0
    pop {r0,r2,r3,lr}
    push {r3,r4,r5,r6,r7,r8,r9,r10,r11,lr}
    sub sp, sp, #0x210
    ldr pc, =0x020372d8
    .ltorg
