# =============================================================================
#  f4_kit_147  --  STM32F411CEU6  --  arm-none-eabi-gcc command line build
# -----------------------------------------------------------------------------
#  Mirrors the vendor Keil project:
#      ...\STM32F411CEU6_DEMO 25MHz\LCD_1.47inch\MDK-ARM\STM32F411CEU6.uvprojx
#  (only the files that project actually compiles: Src/*.c, HAL, SPI_LCD)
#
#  One-click:   build.cmd              (build-gcc\build.cmd -Clean for clean)
#  Outputs:     build-gcc\build\f4_kit_147.elf / .bin / .hex / .map
# =============================================================================

# ---- directories ------------------------------------------------------------
ROOT      := ..
BUILD_DIR := build
OBJ_DIR   := $(BUILD_DIR)/obj
TARGET    := f4_kit_147

# ---- toolchain (absolute paths as installed on this PC) ---------------------
GCC_BIN  ?= D:/7_cubeIDE/STM32CubeIDE_1.17.0/STM32CubeIDE/plugins/com.st.stm32cube.ide.mcu.externaltools.gnu-tools-for-stm32.12.3.rel1.win32_1.1.0.202410251130/tools/bin
MAKE_BIN ?= D:/7_cubeIDE/STM32CubeIDE_1.17.0/STM32CubeIDE/plugins/com.st.stm32cube.ide.mcu.externaltools.make.win32_2.2.0.202409170845/tools/bin

CC      := $(GCC_BIN)/arm-none-eabi-gcc.exe
OBJCOPY := $(GCC_BIN)/arm-none-eabi-objcopy.exe
SIZE    := $(GCC_BIN)/arm-none-eabi-size.exe

SHELL := $(MAKE_BIN)/sh.exe
MKDIR := $(MAKE_BIN)/mkdir.exe
RM    := $(MAKE_BIN)/rm.exe
export PATH := $(MAKE_BIN);$(GCC_BIN);$(PATH)$(Path)

# ---- sources ----------------------------------------------------------------
APP_SRCS := $(wildcard $(ROOT)/Src/*.c)
HAL_SRCS := $(wildcard $(ROOT)/Drivers/STM32F4xx_HAL_Driver/Src/*.c)
LCD_SRCS := $(wildcard $(ROOT)/Components/Devices/SPI_LCD/*.c)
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

INCLUDES := -I$(ROOT)/Inc \
            -I$(ROOT)/Drivers/STM32F4xx_HAL_Driver/Inc \
            -I$(ROOT)/Drivers/STM32F4xx_HAL_Driver/Inc/Legacy \
            -I$(ROOT)/Drivers/CMSIS/Device/ST/STM32F4xx/Include \
            -I$(ROOT)/Drivers/CMSIS/Include \
            -I$(ROOT)/Components/Devices/SPI_LCD \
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

ifeq ($(V),1)
Q :=
else
Q := @
endif

# ---- targets ----------------------------------------------------------------
.PHONY: all clean size rebuild

all: $(BIN) $(HEX)
	@echo
	@echo '--- f4_kit_147 build OK ---------------------------------------'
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
