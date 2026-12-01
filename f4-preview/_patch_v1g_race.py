# v1g: fix v1f black screen (DMA path missed DC=1) + explicit window row clamp + dma=? in 1Hz log
import io

P = r'E:\6_harness\car-edc\f4_vcp_dash\Src\race_demo.c'
s = io.open(P, encoding='utf-8').read()


def rep(old, new, tag):
    global s
    n = s.count(old)
    assert n == 1, (tag, n)
    s = s.replace(old, new)
    print('patched:', tag)


# 1) DMA 快速路径：像素数据必须 DC=1（lcd_set_address 末尾 0x2C 会把 DC 置回命令态）
rep(
    "static void race_dma_start(const uint16_t *buf, uint16_t bytes)\n"
    "{\n"
    "    if (bytes == 0U) return;\n",
    "static void race_dma_start(const uint16_t *buf, uint16_t bytes)\n"
    "{\n"
    "    if (bytes == 0U) return;\n"
    "    /* v1g：lcd_set_address() 末尾会写 0x2C 并把 DC 置回 0（命令态），\n"
    "     * DMA 快速路径绕过了 lcd_write_bulk()，因此必须自己先把 DC 置 1（数据态）。 */\n"
    "    lcd_io_dc(s_lcd->io, 1);\n",
    'dma_start DC=1',
)

# 2) 自检里写的是像素数据，同样需要 DC=1
rep(
    "    lcd_set_address(s_lcd, 0, 0, RW - 1, (uint16_t)(BAND_H - 1));\n"
    "    memset(buf, 0, 4096U);\n",
    "    lcd_set_address(s_lcd, 0, 0, RW - 1, (uint16_t)(BAND_H - 1));\n"
    "    lcd_io_dc(s_lcd->io, 1);   /* v1g：自检写的是像素数据 */\n"
    "    memset(buf, 0, 4096U);\n",
    'selftest DC=1',
)

# 3) 道路流式：显式按真实窗口高度 clamp（54 行，末带 6 行）
rep(
    "    lcd_set_address(s_lcd, 0, (uint16_t)HORIZON, (uint16_t)(RW - 1), (uint16_t)(ROAD_BOTTOM - 1));\n"
    "    for (y0b = HORIZON; y0b < (int)ROAD_BOTTOM; y0b += BAND_H) {\n"
    "        uint32_t t0;\n"
    "        uint32_t bytes;\n"
    "        rows = ((y0b + BAND_H) <= (int)ROAD_BOTTOM) ? BAND_H : ((int)ROAD_BOTTOM - y0b);\n",
    "    /* v1g：窗口 = HORIZON..ROAD_BOTTOM-1，共 54 行；末带只发剩余 6 行 */\n"
    "    lcd_set_address(s_lcd, 0, (uint16_t)HORIZON, (uint16_t)(RW - 1), (uint16_t)(ROAD_BOTTOM - 1));\n"
    "    for (y0b = HORIZON; y0b < (int)ROAD_BOTTOM; y0b += BAND_H) {\n"
    "        uint32_t t0;\n"
    "        uint32_t bytes;\n"
    "        int rem = (int)ROAD_BOTTOM - y0b;\n"
    "        rows = (rem < BAND_H) ? rem : BAND_H;\n"
    "        if (rows <= 0) break;\n",
    'road rows clamp',
)

# 4) 仪表流式：窗口 = RACE_CL_Y0..RH-1，共 50 行；末带只发剩余 2 行
rep(
    "    lcd_set_address(s_lcd, (uint16_t)RACE_CL_X0, (uint16_t)RACE_CL_Y0,\n"
    "                    (uint16_t)RACE_CL_X1, (uint16_t)(RH - 1));\n"
    "    for (y0b = (int)RACE_CL_Y0; y0b < RH; y0b += BAND_H) {\n"
    "        uint32_t t0;\n"
    "        uint32_t bytes;\n"
    "        rows = ((y0b + BAND_H) <= RH) ? BAND_H : (RH - y0b);\n",
    "    /* v1g：窗口 = RACE_CL_Y0..RH-1，共 50 行；末带只发剩余 2 行 */\n"
    "    lcd_set_address(s_lcd, (uint16_t)RACE_CL_X0, (uint16_t)RACE_CL_Y0,\n"
    "                    (uint16_t)RACE_CL_X1, (uint16_t)(RH - 1));\n"
    "    for (y0b = (int)RACE_CL_Y0; y0b < RH; y0b += BAND_H) {\n"
    "        uint32_t t0;\n"
    "        uint32_t bytes;\n"
    "        int rem = (int)RH - y0b;\n"
    "        rows = (rem < BAND_H) ? rem : BAND_H;\n"
    "        if (rows <= 0) break;\n",
    'cluster rows clamp',
)

# 5) 1Hz 日志补 dma 状态
rep(
    "spi_err=%lu presc=%u",
    "spi_err=%lu dma=%u presc=%u",
    'log format dma',
)
rep(
    "                   (unsigned long)s_prof_err, (unsigned)RACE_SPI_PRESC,",
    "                   (unsigned long)s_prof_err, (unsigned)s_dma_ready, (unsigned)RACE_SPI_PRESC,",
    'log args dma',
)

io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('done bytes=', len(s))
