# =============================================================================
#  f4_vcp_dash  --  STM32F411CEU6  --  arm-none-eabi-gcc command line build
# -----------------------------------------------------------------------------
#  Base: KIT SDK Virtual_Port_Com (USB CDC, HSE 25MHz / SYSCLK 96MHz)
#      + KIT SDK LCD_1.47inch driver (SPI3 ST7789 320x172)
#      + dashboard.c (instrument cluster UI + demo vehicle model)
#
#  One-click:   build.cmd              (build-gcc\build.cmd -Clean for clean)
#  Outputs:     build-gcc\build\f4_vcp_dash.elf / .bin / .hex / .map
# =============================================================================

# ---- directories ------------------------------------------------------------
# v3.0 双板配置：BOARD=val（默认，验证板，行为与 v2.9 一致）
#                 BOARD=formal（正式版按钮板）
# 两者输出目录分开，互不干扰：build/ 与 build_formal/
ROOT      := ..
BOARD     ?= val
ifeq ($(BOARD),formal)
BUILD_DIR := build_formal
BOARD_DEF := -DBOARD_SELECT=2
else
BUILD_DIR := build
BOARD_DEF := -DBOARD_SELECT=1
endif

# 音频 bring-up（默认关）：AUDIO=on 时编入 I2S2 波形输出，
# 输出目录加 _audio 后缀（build_audio/、build_formal_audio/），不污染默认产物。
# 声浪引擎（task-12）：ENGINE=on 隐含 AUDIO=on，输出目录再加 _engine
# 后缀（build_audio_engine/、build_formal_audio_engine/）。
AUDIO     ?= off
ENGINE    ?= off
ifeq ($(ENGINE),on)
AUDIO := on
endif
ifeq ($(AUDIO),on)
BUILD_DIR := $(BUILD_DIR)_audio
AUDIO_DEF := -DAUDIO_BRINGUP=1
ifeq ($(ENGINE),on)
BUILD_DIR := $(BUILD_DIR)_engine
AUDIO_DEF += -DAUDIO_ENGINE=1
endif
else
AUDIO_DEF :=
endif
# 赛车游戏 demo（task-18）：RACE=on 时编入 race_demo.c（-DRACE_DEMO），
# 输出目录再加 _race 后缀（build_race/、build_formal_race/），TARGET 加 _race_f411；
# 默认构建的目录/产物名完全不变。
RACE      ?= off
ifeq ($(RACE),on)
BUILD_DIR := $(BUILD_DIR)_race
TARGET    := f4_vcp_dash_race_f411
RACE_DEF  := -DRACE_DEMO
else
RACE_DEF  :=
endif

OBJ_DIR   := $(BUILD_DIR)/obj
TARGET    ?= f4_vcp_dash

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
MW_SRCS  := $(wildcard $(ROOT)/Middlewares/ST/STM32_USB_Device_Library/Core/Src/*.c) \
            $(wildcard $(ROOT)/Middlewares/ST/STM32_USB_Device_Library/Class/CDC/Src/*.c)

SRCS     := $(APP_SRCS) $(HAL_SRCS) $(LCD_SRCS) $(MW_SRCS)
SRCS_REL := $(patsubst $(ROOT)/%,%,$(SRCS))
OBJS     := $(addprefix $(OBJ_DIR)/,$(SRCS_REL:.c=.o))

STARTUP_SRC := startup_stm32f411xe.s
STARTUP_OBJ := $(OBJ_DIR)/$(STARTUP_SRC:.s=.o)
OBJS        += $(STARTUP_OBJ)

# ---- flags ------------------------------------------------------------------
CPUFLAGS := -mcpu=cortex-m4 -mthumb -mfpu=fpv4-sp-d16 -mfloat-abi=hard
DEFINES  := -DUSE_HAL_DRIVER -DSTM32F411xE $(BOARD_DEF) $(AUDIO_DEF) $(RACE_DEF)

INCLUDES := -I$(ROOT)/Inc \
            -I$(ROOT)/Drivers/STM32F4xx_HAL_Driver/Inc \
            -I$(ROOT)/Drivers/STM32F4xx_HAL_Driver/Inc/Legacy \
            -I$(ROOT)/Drivers/CMSIS/Device/ST/STM32F4xx/Include \
            -I$(ROOT)/Drivers/CMSIS/Include \
            -I$(ROOT)/Components/Devices/SPI_LCD \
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
            -Wl,--print-memory-usage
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
.PHONY: all clean size rebuild both both_audio both_engine race both_race

all: $(BIN) $(HEX)
	@echo
	@echo '--- f4_vcp_dash build OK --------------------------------------'
	@$(SIZE) $(ELF)
	@echo '  board: $(BOARD) ($(BOARD_DEF))'
	@echo '  audio: $(AUDIO) ($(AUDIO_DEF))'
	@echo '  engine: $(ENGINE)'
	@echo '  race  : $(RACE) ($(RACE_DEF))'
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

# 一次构建两个版本：默认 build/（验证板）+ build_formal/（正式版）
both:
	@$(MAKE) BOARD=val all
	@$(MAKE) BOARD=formal all

# 一次构建两个版本的音频 bring-up 固件：build_audio/ + build_formal_audio/
both_audio:
	@$(MAKE) BOARD=val AUDIO=on all
	@$(MAKE) BOARD=formal AUDIO=on all

# 一次构建两个版本的声浪引擎固件：build_audio_engine/ + build_formal_audio_engine/
both_engine:
	@$(MAKE) BOARD=val ENGINE=on all
	@$(MAKE) BOARD=formal ENGINE=on all

# 赛车 demo：build_race/（默认验证板）；also both_race = 默认构建 + race 构建
race:
	@$(MAKE) RACE=on all

both_race:
	@$(MAKE) all
	@$(MAKE) RACE=on all

-include $(OBJS:.o=.d)

# v3.2: 声浪引擎用 -O2 编译（相对 -Os 显著减少内存流量/循环开销）
$(OBJ_DIR)/Src/audio_engine.o: CFLAGS += -O2
