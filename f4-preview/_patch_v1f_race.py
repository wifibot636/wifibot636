# -*- coding: utf-8 -*-
"""v1f: SPI DMA 双缓冲 + 批量窗口写 + 启动诊断（patch race_demo.c, v1e -> v1f）"""
import io

P = r'E:\6_harness\car-edc\f4_vcp_dash\Src\race_demo.c'
s = io.open(P, encoding='utf-8').read()


def rep(old, new, tag):
    cnt = s.count(old)
    assert cnt == 1, (tag, cnt)
    return s.replace(old, new)


# ---------------------------------------------------------------- 1) 状态变量
old = "static uint32_t s_prof_max_ms;     /* 本秒最大帧间隔 ms（算 min fps） */\n"
new = ("static uint32_t s_prof_max_ms;     /* 本秒最大帧间隔 ms（算 min fps） */\n"
       "static uint32_t s_prof_wait_cyc;    /* v1f：本秒累计 DMA 等待周期 */\n"
       "\n"
       "/* ==== v1f：SPI DMA 双缓冲 + 启动自检 ================================= */\n"
       "static uint16_t s_dma_buf[2][RW * BAND_H];   /* 2 x 5120B ping-pong */\n"
       "static DMA_HandleTypeDef hdma_spi3_tx;\n"
       "static volatile uint8_t s_dma_done;\n"
       "static volatile uint8_t s_dma_err;\n"
       "static uint8_t s_dma_ready;\n"
       "static uint8_t s_diag_printed;\n"
       "static struct {\n"
       "    uint32_t hclk, pclk1, pclk2, ram;\n"
       "    uint16_t cr1;\n"
       "    uint8_t presc, spi_ok;\n"
       "    uint32_t us_blk4096, us_blk640, us_blk528, us_dma4096, us_blk4096_p4;\n"
       "} s_diag;\n"
       "\n"
       "static void race_dma_init(void);\n"
       "static void race_spi_selftest(void);\n")
s = rep(old, new, 'state vars')

# ------------------------------------------------- 2) SPI init 之后挂 DMA
old = ("    s_spi_ok = (uint8_t)HAL_SPI_Init(&hspi3);\n"
       "    if (s_spi_ok != (uint8_t)HAL_OK) {\n"
       "        Error_Handler();\n"
       "    }\n"
       "}\n")
new = ("    s_spi_ok = (uint8_t)HAL_SPI_Init(&hspi3);\n"
       "    if (s_spi_ok != (uint8_t)HAL_OK) {\n"
       "        Error_Handler();\n"
       "    }\n"
       "    race_dma_init();   /* v1f：SPI3_TX = DMA1 Stream5 Channel0 */\n"
       "}\n")
s = rep(old, new, 'dma init call')

# ------------------------------------------------- 3) 函数定义（Race_Init 前）
FUNCS = r'''
/* ==== v1f：SPI DMA 双缓冲 / 批量窗口写 / 启动自检 ======================== */
static void race_dma_init(void)
{
    __HAL_RCC_DMA1_CLK_ENABLE();
    hdma_spi3_tx.Instance = DMA1_Stream5;
    hdma_spi3_tx.Init.Channel = DMA_CHANNEL_0;
    hdma_spi3_tx.Init.Direction = DMA_MEMORY_TO_PERIPH;
    hdma_spi3_tx.Init.PeriphInc = DMA_PINC_DISABLE;
    hdma_spi3_tx.Init.MemInc = DMA_MINC_ENABLE;
    hdma_spi3_tx.Init.PeriphDataAlignment = DMA_PDATAALIGN_BYTE;
    hdma_spi3_tx.Init.MemDataAlignment = DMA_MDATAALIGN_BYTE;
    hdma_spi3_tx.Init.Mode = DMA_NORMAL;
    hdma_spi3_tx.Init.Priority = DMA_PRIORITY_HIGH;
    hdma_spi3_tx.Init.FIFOMode = DMA_FIFOMODE_DISABLE;
    if (HAL_DMA_Init(&hdma_spi3_tx) != HAL_OK) {
        s_dma_err = 1U;
        return;
    }
    __HAL_LINKDMA(&hspi3, hdmatx, hdma_spi3_tx);
    HAL_NVIC_SetPriority(DMA1_Stream5_IRQn, 6U, 0U);
    HAL_NVIC_EnableIRQ(DMA1_Stream5_IRQn);
    s_dma_done = 1U;
    s_dma_ready = 1U;
}

void DMA1_Stream5_IRQHandler(void)
{
    HAL_DMA_IRQHandler(&hdma_spi3_tx);
}

void HAL_SPI_TxCpltCallback(SPI_HandleTypeDef *hspi)
{
    if (hspi->Instance == SPI3) s_dma_done = 1U;
}

void HAL_SPI_ErrorCallback(SPI_HandleTypeDef *hspi)
{
    if (hspi->Instance == SPI3) {
        s_dma_err = 1U;
        s_dma_done = 1U;
    }
}

static void race_dma_wait(uint32_t *wait_cyc)
{
    uint32_t t0, spin = 0U;
    if (s_dma_ready == 0U) return;
    t0 = DWT->CYCCNT;
    while (s_dma_done == 0U) {
        if (++spin > 500000U) { s_dma_err = 1U; break; }
    }
    *wait_cyc += DWT->CYCCNT - t0;
}

static void race_dma_start(const uint16_t *buf, uint16_t bytes)
{
    if (bytes == 0U) return;
    if (s_dma_ready == 0U) {
        lcd_write_bulk(s_lcd->io, (uint8_t *)buf, (uint32_t)bytes);
        return;
    }
    s_dma_done = 0U;
    if (HAL_SPI_Transmit_DMA(&hspi3, (uint8_t *)buf, bytes) != HAL_OK) {
        s_dma_err = 1U;
        s_dma_done = 1U;
    }
}

static uint32_t race_spi_us_blk(const uint8_t *buf, uint16_t len)
{
    uint32_t t0 = DWT->CYCCNT;
    (void)HAL_SPI_Transmit(&hspi3, (uint8_t *)buf, len, 1000U);
    return race_cyc_to_us(DWT->CYCCNT - t0);
}

static uint32_t race_diag_mbps10(uint32_t bytes, uint32_t us)
{
    if (us == 0U) return 0U;
    return (uint32_t)(((uint64_t)bytes * 10U * 1000000U) / ((uint64_t)us * 1048576U));
}

/* A0：上电自检（屏顶 8 行写黑，标题动画随后整屏重绘） */
static void race_spi_selftest(void)
{
    uint8_t *buf = (uint8_t *)s_strip;
    uint32_t t0, wc = 0U;

    s_diag.hclk = HAL_RCC_GetHCLKFreq();
    s_diag.pclk1 = HAL_RCC_GetPCLK1Freq();
    s_diag.pclk2 = HAL_RCC_GetPCLK2Freq();
    s_diag.cr1 = (uint16_t)(SPI3->CR1 & 0xFFFFU);
    s_diag.presc = (uint8_t)RACE_SPI_PRESC;
    s_diag.spi_ok = s_spi_ok;
    {
        extern uint32_t _ebss;
        s_diag.ram = (uint32_t)((uintptr_t)&_ebss - (uintptr_t)0x20000000U);
    }

    lcd_set_address(s_lcd, 0, 0, RW - 1, (uint16_t)(BAND_H - 1));
    memset(buf, 0, 4096U);
    s_diag.us_blk4096 = race_spi_us_blk(buf, 4096U);
    s_diag.us_blk640 = race_spi_us_blk(buf, 640U);
    s_diag.us_blk528 = race_spi_us_blk(buf, 528U);

    t0 = DWT->CYCCNT;
    race_dma_start((const uint16_t *)buf, 4096U);
    race_dma_wait(&wc);
    s_diag.us_dma4096 = race_cyc_to_us(DWT->CYCCNT - t0);

    /* presc=4（12Mbit）对照，测完恢复配置值 */
#if (RACE_SPI_PRESC == 2)
    hspi3.Init.BaudRatePrescaler = SPI_BAUDRATEPRESCALER_4;
    if (HAL_SPI_Init(&hspi3) == HAL_OK) {
        s_diag.us_blk4096_p4 = race_spi_us_blk(buf, 4096U);
    }
    hspi3.Init.BaudRatePrescaler = SPI_BAUDRATEPRESCALER_2;
    (void)HAL_SPI_Init(&hspi3);
#else
    hspi3.Init.BaudRatePrescaler = SPI_BAUDRATEPRESCALER_2;
    if (HAL_SPI_Init(&hspi3) == HAL_OK) {
        s_diag.us_blk4096_p4 = race_spi_us_blk(buf, 4096U);
    }
    hspi3.Init.BaudRatePrescaler = SPI_BAUDRATEPRESCALER_4;
    (void)HAL_SPI_Init(&hspi3);
#endif
}

/* 诊断行延迟到 1.5s（USB 枚举完成）后打印一次 */
static void race_diag_print(void)
{
    uint32_t mb10;

    usb_printf("[RACE] clk hclk=%lu pclk1=%lu pclk2=%lu cr1=0x%04X\r\n",
               (unsigned long)s_diag.hclk, (unsigned long)s_diag.pclk1,
               (unsigned long)s_diag.pclk2, (unsigned)s_diag.cr1);

    mb10 = race_diag_mbps10(4096U, s_diag.us_blk4096);
    usb_printf("[RACE] spitest bytes=%lu us=%lu MBps=%u.%u presc=%u\r\n",
               4096UL, (unsigned long)s_diag.us_blk4096,
               (unsigned)(mb10 / 10U), (unsigned)(mb10 % 10U), (unsigned)s_diag.presc);
    mb10 = race_diag_mbps10(640U, s_diag.us_blk640);
    usb_printf("[RACE] spitest bytes=%lu us=%lu MBps=%u.%u presc=%u\r\n",
               640UL, (unsigned long)s_diag.us_blk640,
               (unsigned)(mb10 / 10U), (unsigned)(mb10 % 10U), (unsigned)s_diag.presc);
    mb10 = race_diag_mbps10(528U, s_diag.us_blk528);
    usb_printf("[RACE] spitest bytes=%lu us=%lu MBps=%u.%u presc=%u\r\n",
               528UL, (unsigned long)s_diag.us_blk528,
               (unsigned)(mb10 / 10U), (unsigned)(mb10 % 10U), (unsigned)s_diag.presc);
    mb10 = race_diag_mbps10(4096U, s_diag.us_dma4096);
    usb_printf("[RACE] spitest dma bytes=%lu us=%lu MBps=%u.%u presc=%u\r\n",
               4096UL, (unsigned long)s_diag.us_dma4096,
               (unsigned)(mb10 / 10U), (unsigned)(mb10 % 10U), (unsigned)s_diag.presc);
    mb10 = race_diag_mbps10(4096U, s_diag.us_blk4096_p4);
    usb_printf("[RACE] spitest bytes=%lu us=%lu MBps=%u.%u presc=4\r\n",
               4096UL, (unsigned long)s_diag.us_blk4096_p4,
               (unsigned)(mb10 / 10U), (unsigned)(mb10 % 10U));

    usb_printf("[RACE] init presc=%u spi_ok=%d ram=%u batch=1 dma=%u cl15fps=1\r\n",
               (unsigned)s_diag.presc, (int)s_diag.spi_ok,
               (unsigned)s_diag.ram, (unsigned)s_dma_ready);
}

/* 天际带：静态为主，只把对象脏区推屏（阻塞小包，不进 DMA） */
static uint32_t race_stream_sky(uint32_t *bands, uint32_t *draw_cyc)
{
    uint32_t px = 0U;
    int y0b, rows;

    for (y0b = (int)RACE_DYN_TOP; y0b < HORIZON; y0b += BAND_H) {
        uint32_t t0;
        rows = ((y0b + BAND_H) <= HORIZON) ? BAND_H : (HORIZON - y0b);
        (*bands)++;
        t0 = DWT->CYCCNT;
        race_render_band_dynamic(y0b, rows);
        *draw_cyc += DWT->CYCCNT - t0;
        if (s_dirty_x1 >= s_dirty_x0) {
            px += race_flush_band(y0b, rows, s_dirty_x0, s_dirty_x1) / 2U;
        }
        race_poll_inputs();
    }
    return px;
}

/* 道路区：一次 set_address(0,64,319,117)，7 条带 DMA ping-pong 流水 */
static uint32_t race_stream_road(uint32_t *bands, uint32_t *draw_cyc, uint32_t *wait_cyc)
{
    uint32_t px = 0U;
    int y0b, rows, k = 0;

    lcd_set_address(s_lcd, 0, (uint16_t)HORIZON, (uint16_t)(RW - 1), (uint16_t)(ROAD_BOTTOM - 1));
    for (y0b = HORIZON; y0b < (int)ROAD_BOTTOM; y0b += BAND_H) {
        uint32_t t0;
        uint32_t bytes;
        rows = ((y0b + BAND_H) <= (int)ROAD_BOTTOM) ? BAND_H : ((int)ROAD_BOTTOM - y0b);
        (*bands)++;
        t0 = DWT->CYCCNT;
        race_render_band_dynamic(y0b, rows);
        *draw_cyc += DWT->CYCCNT - t0;
        bytes = (uint32_t)RW * (uint32_t)rows * 2U;
        memcpy(s_dma_buf[k], s_strip, (size_t)bytes);
        race_dma_wait(wait_cyc);
        race_dma_start(s_dma_buf[k], (uint16_t)bytes);
        px += (uint32_t)RW * (uint32_t)rows;
        k ^= 1;
        race_poll_inputs();
    }
    race_dma_wait(wait_cyc);
    return px;
}

/* 仪表窗口：一次 set_address(28,122,291,171)，7 条带 DMA 流水（每帧/隔帧调用） */
static uint32_t race_stream_cluster(uint32_t *bands, uint32_t *draw_cyc, uint32_t *wait_cyc)
{
    uint32_t px = 0U;
    int y0b, rows, r, k = 0;

    lcd_set_address(s_lcd, (uint16_t)RACE_CL_X0, (uint16_t)RACE_CL_Y0,
                    (uint16_t)RACE_CL_X1, (uint16_t)(RH - 1));
    for (y0b = (int)RACE_CL_Y0; y0b < RH; y0b += BAND_H) {
        uint32_t t0;
        uint32_t bytes;
        rows = ((y0b + BAND_H) <= RH) ? BAND_H : (RH - y0b);
        (*bands)++;
        t0 = DWT->CYCCNT;
        race_render_band_dynamic(y0b, rows);
        *draw_cyc += DWT->CYCCNT - t0;
        for (r = 0; r < rows; r++) {
            memcpy((uint8_t *)s_dma_buf[k] + (size_t)r * (size_t)RACE_CL_W * 2U,
                   (uint8_t *)s_strip + (size_t)r * (size_t)RW * 2U + (size_t)RACE_CL_X0 * 2U,
                   (size_t)RACE_CL_W * 2U);
        }
        bytes = (uint32_t)RACE_CL_W * (uint32_t)rows * 2U;
        race_dma_wait(wait_cyc);
        race_dma_start(s_dma_buf[k], (uint16_t)bytes);
        px += (uint32_t)RACE_CL_W * (uint32_t)rows;
        k ^= 1;
        race_poll_inputs();
    }
    race_dma_wait(wait_cyc);
    return px;
}

'''
s = rep("void Race_Init(lcd *plcd)\n", "/* v1f 诊断/绘制流水函数定义 */\n" + FUNCS + "void Race_Init(lcd *plcd)\n", 'funcs')

# ------------------------------------------------- 4) Init 中跑自检
s = rep("    race_prof_init();\n    race_objs_init();",
        "    race_prof_init();\n    race_spi_selftest();   /* v1f：时钟/吞吐诊断（结果延迟到 USB 就绪后打印） */\n    race_objs_init();",
        'selftest call')

# ------------------------------------------------- 5) 动态帧循环替换
old_loop = """        /* v1e：天际带 y=16..63（只推对象脏区）+ 道路区整宽 y=64..117 + 仪表屏窗口 y=118..171 */
        for (y0b = (int)RACE_DYN_TOP; y0b < ROAD_BOTTOM; y0b += BAND_H) {
            int rows = ((y0b + BAND_H) <= ROAD_BOTTOM) ? BAND_H : (ROAD_BOTTOM - y0b);
            uint32_t t0;
            bands++;
            t0 = DWT->CYCCNT;
            race_render_band_dynamic(y0b, rows);
            draw_cyc += DWT->CYCCNT - t0;
            t0 = DWT->CYCCNT;
            if ((y0b + rows) <= HORIZON) {
                if (s_dirty_x1 >= s_dirty_x0) {
                    px += race_flush_band(y0b, rows, s_dirty_x0, s_dirty_x1) / 2U;
                }
            } else {
                px += race_flush_band(y0b, rows, 0, RW - 1) / 2U;
            }
            spi_cyc += DWT->CYCCNT - t0;
            race_poll_inputs();
        }
        for (y0b = ROAD_BOTTOM; y0b < RH; y0b += BAND_H) {
            int rows = ((y0b + BAND_H) <= RH) ? BAND_H : (RH - y0b);
            uint32_t t0;
            bands++;
            t0 = DWT->CYCCNT;
            race_render_band_dynamic(y0b, rows);
            draw_cyc += DWT->CYCCNT - t0;
            t0 = DWT->CYCCNT;
            px += race_flush_band(y0b, rows, RACE_CL_X0, RACE_CL_X1) / 2U;
            spi_cyc += DWT->CYCCNT - t0;
            race_poll_inputs();
        }
"""
new_loop = """        /* v1f：天际带推脏区 -> 道路区批量窗口（1 次 set_address + DMA 流水）
         *      -> 仪表窗口批量写（隔帧刷新，约 15fps） */
        {
            uint32_t st0 = DWT->CYCCNT;
            uint32_t wc = 0U, dcyc = 0U;
            px += race_stream_sky(&bands, &dcyc);
            px += race_stream_road(&bands, &dcyc, &wc);
            if ((s_frame_cnt & 1U) == 0U) {
                px += race_stream_cluster(&bands, &dcyc, &wc);
            }
            draw_cyc = dcyc;
            spi_cyc = DWT->CYCCNT - st0;
            if (spi_cyc > draw_cyc) spi_cyc -= draw_cyc;
            else spi_cyc = 0U;
            s_prof_wait_cyc += wc;
        }
"""
s = rep(old_loop, new_loop, 'dyn loop')

# 去掉不再使用的 y0b 声明（避免 -Wunused）
s = rep("        uint32_t draw_cyc = 0U, spi_cyc = 0U, px = 0U, bands = 0U;\n        int y0b;\n",
        "        uint32_t draw_cyc = 0U, spi_cyc = 0U, px = 0U, bands = 0U;\n",
        'y0b decl')

# ------------------------------------------------- 6) 诊断打印触发
s = rep("""        return;
    }

#if (RACE_AUTO_DRIVE != 0)
    race_auto_update(now);
#endif
""",
        """        return;
    }

    /* v1f：诊断行在 USB 枚举完成后打印一次（Race_Init 里太早，CDC 会吞） */
    if ((s_diag_printed == 0U) && ((uint32_t)(now - s_title_t0) > 1500U)) {
        s_diag_printed = 1U;
        race_diag_print();
    }

#if (RACE_AUTO_DRIVE != 0)
    race_auto_update(now);
#endif
""",
        'diag trigger')

# ------------------------------------------------- 7) 1Hz 汇总：wait_us 实测
s = rep("        uint32_t spi_us  = (uint32_t)((uint64_t)race_cyc_to_us(s_prof_spi_cyc) / frames);\n",
        "        uint32_t spi_us  = (uint32_t)((uint64_t)race_cyc_to_us(s_prof_spi_cyc) / frames);\n"
        "        uint32_t wait_us = (uint32_t)((uint64_t)race_cyc_to_us(s_prof_wait_cyc) / frames);\n",
        'wait_us calc')
s = rep("                   (unsigned long)spi_us, 0UL, (unsigned long)bands, (unsigned long)px,",
        "                   (unsigned long)spi_us, (unsigned long)wait_us, (unsigned long)bands, (unsigned long)px,",
        'wait_us print')
s = rep("        s_prof_spi_cyc = 0U;\n",
        "        s_prof_spi_cyc = 0U;\n        s_prof_wait_cyc = 0U;\n",
        'wait reset')
# DMA 错误在打印前并入 spi_err 计数
s = rep("        usb_printf(\"[RACE] fps=%lu min=%lu draw_us=%lu spi_us=%lu wait_us=%lu bands=%lu px=%lu spi_err=%lu presc=%u spd=%u gear=%u thr=%u brk=%u enc=%d steer=%d auto=%u\\r\\n\",",
        "        if (s_dma_err != 0U) { s_dma_err = 0U; s_prof_err++; }\n"
        "        usb_printf(\"[RACE] fps=%lu min=%lu draw_us=%lu spi_us=%lu wait_us=%lu bands=%lu px=%lu spi_err=%lu presc=%u spd=%u gear=%u thr=%u brk=%u enc=%d steer=%d auto=%u\\r\\n\",",
        'dma err fold')

io.open(P, 'w', encoding='utf-8', newline='').write(s)
print('patched OK, bytes =', len(s))
