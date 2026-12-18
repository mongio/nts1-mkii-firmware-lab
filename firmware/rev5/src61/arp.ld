ENTRY(init4)
SECTIONS {
 . = 0x0805b880;
 .patch : { *(.text*) *(.rodata*) }
 .forbidden : { *(.data*) *(.bss*) *(COMMON) }
 ASSERT(SIZEOF(.forbidden) == 0, "unexpected writable section")
 ASSERT(. <= 0x08060000, "sector 2 overflow")
 /DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) *(.comment*) }
}
