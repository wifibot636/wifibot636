# =============================================================================
#  F4_LCD  --  STM32F411CEU6  --  arm-none-eabi-gcc command line build
# -----------------------------------------------------------------------------
#  Mirrors the Keil MDK project :  ..\MDK-ARM\F4_LCD.uvprojx
#  Toolchain                   :  GNU Tools for STM32 12.3.rel1 (bundled with
#                                 STM32CubeIDE 1.17.0)
#
#  One-click:   build.cmd              (bin\build.cmd -Clean for a clean build)
#  Direct:      build.ps1 needs -ExecutionPolicy Bypass on this machine
#               (policy is RemoteSigned and the .ps1 is unsigned -> build.cmd
#                does the bypass for you)
#
#  Outputs (under build-gcc/build/):
#      F4_LCD.elf  F4_LCD.bin  F4_LCD.hex  F4_LCD.map
#
#  NOTE: all application source dirs are pulled in with wildcards, so new .c
#        files dropped into Core/Src or MDK-ARM/Components/Devices/SPI_LCD are
#        compiled automatically without editing this Makefile.
# =============================================================================

# ---- directories ------------------------------------------------------------
ROOT      := ..
BUILD_DIR := build
OBJ_DIR   := $(BUILD_DIR)/obj
TARGET    := F4_LCD

# ---- toolchain (absolute paths as installed on this PC) ---------------------
GCC_BIN  ?= D:/7_cubeIDE/STM32CubeIDE_1.17.0/STM32CubeIDE/plugins/com.st.stm32cube.ide.mcu.externaltools.gnu-tools-for-stm32.12.3.rel1.win32_1.1.0.202410251130/tools/bin
MAKE_BIN ?= D:/7_cubeIDE/STM32CubeIDE_1.17.0/STM32CubeIDE/plugins/com.st.stm32cube.ide.mcu.externaltools.make.win32_2.2.0.202409170845/tools/bin

CC      := $(GCC_BIN)/arm-none-eabi-gcc.exe
OBJCOPY := $(GCC_BIN)/arm-none-eabi-objcopy.exe
SIZE    := $(GCC_BIN)/arm-none-eabi-size.exe

# POSIX sh + coreutils shipped with the CubeIDE make package.
# NOTE: on Windows `make` resolves its shell through PATH even when SHELL is an
# absolute path (otherwise every recipe dies with "Error -1"), so the tool
# directories are exported onto PATH for the recipes as well.
SHELL := $(MAKE_BIN)/sh.exe
MKDIR := $(MAKE_BIN)/mkdir.exe
RM    := $(MAKE_BIN)/rm.exe
export PATH := $(MAKE_BIN);$(GCC_BIN);$(PATH)$(Path)

# ---- sources ----------------------------------------------------------------
# Application code: wildcard on purpose (main thread keeps adding files here).
APP_SRCS := $(wildcard $(ROOT)/Core/Src/*.c)
# Vendor / library code
HAL_SRCS := $(wildcard $(ROOT)/Drivers/STM32F4xx_HAL_Driver/Src/*.c)
LCD_SRCS := $(wildcard $(ROOT)/MDK-ARM/Components/Devices/SPI_LCD/*.c)
USB_SRCS := $(wildcard $(ROOT)/USB_DEVICE/App/*.c) \
            $(wildcard $(ROOT)/USB_DEVICE/Target/*.c)
MW_SRCS  := $(wildcard $(ROOT)/Middlewares/ST/STM32_USB_Device_Library/Core/Src/*.c) \
            $(wildcard $(ROOT)/Middlewares/ST/STM32_USB_Device_Library/Class/CDC/Src/*.c)

SRCS     := $(APP_SRCS) $(HAL_SRCS) $(LCD_SRCS) $(USB_SRCS) $(MW_SRCS)
SRCS_REL := $(patsubst $(ROOT)/%,%,$(SRCS))
OBJS     := $(addprefix $(OBJ_DIR)/,$(SRCS_REL:.c=.o))

STARTUP_SRC := startup_stm32f411xe.s
STARTUP_OBJ := $(OBJ_DIR)/$(STARTUP_SRC:.s=.o)
OBJS        += $(STARTUP_OBJ)

# ---- flags ------------------------------------------------------------------
CPUFLAGS := -mcpu=cortex-m4 -mthumb -mfpu=fpv4-sp-d16 -mfloat-abi=hard

DEFINES  := -DUSE_HAL_DRIVER -DSTM32F411xE

# Same include list as the Keil project (uvprojx <IncludePath>), relative to
# the project root (..), plus the SPI_LCD component dir which sits under MDK-ARM.
INCLUDES := -I$(ROOT)/Core/Inc \
            -I$(ROOT)/Drivers/STM32F4xx_HAL_Driver/Inc \
            -I$(ROOT)/Drivers/STM32F4xx_HAL_Driver/Inc/Legacy \
            -I$(ROOT)/Drivers/CMSIS/Device/ST/STM32F4xx/Include \
            -I$(ROOT)/Drivers/CMSIS/Include \
            -I$(ROOT)/MDK-ARM/Components/Devices/SPI_LCD \
            -I$(ROOT)/USB_DEVICE/App \
            -I$(ROOT)/USB_DEVICE/Target \
            -I$(ROOT)/Middlewares/ST/STM32_USB_Device_Library/Core/Inc \
            -I$(ROOT)/Middlewares/ST/STM32_USB_Device_Library/Class/CDC/Inc

CFLAGS   := $(CPUFLAGS) $(DEFINES) $(INCLUDES) -std=gnu11 -Os -g \
            -ffunction-sections -fdata-sections -Wall -MMD -MP
ASFLAGS  := $(CPUFLAGS) -x assembler-with-cpp -c

LDSCRIPT := STM32F411CEUx_FLASH.ld
LDFLAGS  := $(CPUFLAGS) -T $(LDSCRIPT) \
            --specs=nano.specs --specs=nosys.specs \
            -Wl,--gc-sections \
            -Wl,-Map=$(BUILD_DIR)/$(TARGET).map,--cref \
            -Wl,--print-memory-usage \
            -Wl,-u,_printf_float
LDLIBS   := -lm

ELF := $(BUILD_DIR)/$(TARGET).elf
BIN := $(BUILD_DIR)/$(TARGET).bin
HEX := $(BUILD_DIR)/$(TARGET).hex

# Set V=1 to echo full command lines.
ifeq ($(V),1)
Q :=
else
Q := @
endif

# ---- targets ----------------------------------------------------------------
.PHONY: all clean size rebuild

all: $(BIN) $(HEX)
	@echo
	@echo '--- F4_LCD build OK -------------------------------------------'
	@$(SIZE) $(ELF)
	@echo '  elf : $(ELF)'
	@echo '  bin : $(BIN)'
	@echo '  hex : $(HEX)'
	@echo '---------------------------------------------------------------'

$(ELF): $(OBJS) $(LDSCRIPT)
	@echo '  LD      $@'
	$(Q)$(CC) $(LDFLAGS) $(OBJS) $(LDLIBS) -o $@

$(BIN): $(ELF)
	@echo '  BIN     $@'
	$(Q)$(OBJCOPY) -O binary -S $(ELF) $@

$(HEX): $(ELF)
	@echo '  HEX     $@'
	$(Q)$(OBJCOPY) -O ihex $(ELF) $@

$(OBJ_DIR)/%.o: $(ROOT)/%.c
	@$(MKDIR) -p $(@D)
	@echo '  CC      $<'
	$(Q)$(CC) $(CFLAGS) -c $< -o $@

$(OBJ_DIR)/%.o: %.s
	@$(MKDIR) -p $(@D)
	@echo '  AS      $<'
	$(Q)$(CC) $(ASFLAGS) $< -o $@

size: $(ELF)
	@$(SIZE) $(ELF)

clean:
	@echo '  CLEAN   $(BUILD_DIR)'
	$(Q)$(RM) -rf $(BUILD_DIR)

rebuild:
	$(MAKE) -C . clean
	$(MAKE) -C . all

-include $(OBJS:.o=.d)
