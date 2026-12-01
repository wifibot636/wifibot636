#include "stdio.h"
#include "stdarg.h"
 
#include "lcd.h"

lcd_hw lcd_hw_0_96 = {
    .name   = "0.96 inch",
    .type   = LCD_0_96_INCH,
    .rotate = LCD_ROTATE_270,
    .width  = 160,
    .height = 80,
};

lcd_hw lcd_hw_1_14 = {
    .name   = "1.14 inch",
    .type   = LCD_1_14_INCH,
    .rotate = LCD_ROTATE_270,
    .width  = 240,
    .height = 135,
};


lcd_hw lcd_hw_1_47 = {
    .name   = "1.47 inch",
    .type   = LCD_1_47_INCH,
    .rotate = LCD_ROTATE_270,
    .width  = 320,
    .height = 172,
};

lcd_hw* lcd_hw_desc[] = {
    &lcd_hw_0_96,
    &lcd_hw_1_14,
    &lcd_hw_1_47,
};

uint8_t lcd_cfg_order[][4] = {
    /* 0.96 inch */
    {0x08, 0xC8, 0x78, 0xA8},
    /* 1.14 inch */
    {0x00, 0xC0, 0x70, 0xA0},
    /* 1.47 inch */
    {0x00, 0xC0, 0x70, 0xA0}
};

void lcd_init_dev(lcd* plcd, lcd_type type, lcd_rotate rotate){
	uint16_t width;
	uint16_t height;
	
	plcd->hw = lcd_hw_desc[type];
	switch(rotate){
		case LCD_ROTATE_0:
		case LCD_ROTATE_180:
			width  = plcd->hw->width;
			height = plcd->hw->height;
		default:
			width  = plcd->hw->width;
			height = plcd->hw->height;

	}
	plcd->hw->width  = width;
	plcd->hw->height = height;
	plcd->hw->rotate = rotate;
	lcd_set_font(plcd, FONT_DEFAULT, LIGHTBLUE, BLACK);
	
	lcd_init_hw(plcd);
	lcd_clear(plcd, BLACK);
}

void lcd_write_reg_data(lcd_io* lcdio, int len, ...)
{
    va_list args;
    va_start(args, len);
    
    lcd_write_reg(lcdio, (uint8_t)va_arg(args, unsigned int));
    
    for (int i = 1; i < len; i++) {
        lcd_write_byte(lcdio, (uint8_t)va_arg(args, unsigned int));
    }

	va_end(args);     
}

void lcd_clear(lcd* plcd, uint16_t color)
{
    lcd_fill(plcd, 0, 0, plcd->hw->width - 1, plcd->hw->height - 1, color);
}

void lcd_set_font(lcd* plcd, font_type type, uint16_t front_color, uint16_t back_color)
{
    plcd->font = lcd_fonts[type];
    plcd->font.front_color = front_color;
    plcd->font.back_color  = back_color;
}

void lcd_init_hw(lcd* plcd)
{
	lcd_io_rst(plcd->io, 0);
	lcd_delay(100);
	lcd_io_rst(plcd->io, 1);
	lcd_delay(100);
	
	/* ???? */
    lcd_io_bl(plcd->io, 0);
    lcd_delay(100);
	
    // sleep out
    lcd_config_reg(plcd->io, 0x11);
		lcd_delay(5);

    /* ?????? */
    lcd_config_reg(plcd->io, 0x36, lcd_cfg_order[plcd->hw->type][plcd->hw->rotate]);

    /* 16bit/pixel */
    lcd_config_reg(plcd->io, 0x3A, 0x05);

    /* Porch Setting */
    lcd_config_reg(plcd->io, 0xB2, 0x0C, 0x0C, 0x00, 0x33, 0x33);
    
    /*  Gate Control */
    lcd_config_reg(plcd->io, 0xB7, 0x35);

    /* VCOM Setting */   
    lcd_config_reg(plcd->io, 0xBB, 0x19);
    
    /* LCM Control */
    lcd_config_reg(plcd->io, 0xC0, 0x2C);
    
    /* VDV and VRH Command Enable */
    lcd_config_reg(plcd->io, 0xC2, 0x01);
    
    /* VRH Set */ 
    lcd_config_reg(plcd->io, 0xC3, 0x12);
    
    /* VDV Set */
    lcd_config_reg(plcd->io, 0xC4, 0x20);

    /* Frame Rate Control in Normal Mode */
    lcd_config_reg(plcd->io, 0xC6, 0x0F);

    /* Power Control 1 */
    lcd_config_reg(plcd->io, 0xD0, 0xA4, 0xA1);
	
    switch(plcd->hw->type) {
        case LCD_0_96_INCH:
            /* Positive Voltage Gamma Control */
            lcd_config_reg(plcd->io, 0xE0, 0x07, 0x0E, 0x08, 0x07, 0x10, 0x07, 0x02, 0x07, 0x09, 0x0F, 0x25, 0x36, 0x00, 0x08, 0x04, 0x10);
            /* Negative Voltage Gamma Control */
            lcd_config_reg(plcd->io, 0xE1, 0x0A, 0x0D, 0x08, 0x07, 0x0F, 0x07, 0x02, 0x07, 0x09, 0x0F, 0x25, 0x35, 0x00, 0x09, 0x04, 0x10);
            break;
        case LCD_1_14_INCH:
            /* Positive Voltage Gamma Control */
            lcd_config_reg(plcd->io, 0xE0, 0xD0, 0x04, 0x0D, 0x11, 0x13, 0x2B, 0x3F, 0x54, 0x4C, 0x18, 0x0D, 0x0B, 0x1F, 0x23);
            /* Negative Voltage Gamma Control */
            lcd_config_reg(plcd->io, 0xE1, 0xD0, 0x04, 0x0C, 0x11, 0x13, 0x2C, 0x3F, 0x44, 0x51, 0x2F, 0x1F, 0x1F, 0x20, 0x23);
            break;
        case LCD_1_47_INCH:
            /* Positive Voltage Gamma Control */
            lcd_config_reg(plcd->io, 0xE0, 0xF0, 0x00, 0x04, 0x04, 0x04, 0x05, 0x29, 0x33, 0x3E, 0x38, 0x12, 0x12, 0x28, 0x30);
            /* Negative Voltage Gamma Control */
            lcd_config_reg(plcd->io, 0xE1, 0xF0, 0x07, 0x0A, 0x0D, 0x0B, 0x07, 0x28, 0x33, 0x3E, 0x36, 0x14, 0x14, 0x29, 0x32);
            break;
    }
    /* Display inversion */
    lcd_config_reg(plcd->io, 0x21);
    
    /* Display on */
    lcd_config_reg(plcd->io, 0x29);
		
}

uint8_t lcd_cfg_address[][4][4] = {
    /* 0.96 inch */
    { {26, 26,  1,  1}, {26, 26,  1,  1}, { 1,  1, 26, 26}, { 1,  1, 26, 26} },
    /* 1.14 inch */
    { {52, 52, 40, 40}, {53, 53, 40, 40}, {40, 40, 53, 53}, {40, 40, 52, 52} },
    /* 1.47 inch */
    { {34, 34,  0,  0}, {34, 34,  0,  0}, { 0,  0, 34, 34}, { 0,  0, 34, 34} },
};

/******************************************************************************
      ????:?????????
      ????:x1,x2 ???????????
                y1,y2 ???????????
      ???:  ?
******************************************************************************/
void lcd_set_address(lcd* plcd, uint16_t x1, uint16_t y1, uint16_t x2, uint16_t y2)
{
    /* ????? */
    lcd_config_reg(plcd->io, 0x2a);
    lcd_write_halfword(plcd->io, x1 + lcd_cfg_address[plcd->hw->type][plcd->hw->rotate][0]);
    lcd_write_halfword(plcd->io, x2 + lcd_cfg_address[plcd->hw->type][plcd->hw->rotate][1]);
    /* ????? */
    lcd_config_reg(plcd->io, 0x2b);
    lcd_write_halfword(plcd->io, y1 + lcd_cfg_address[plcd->hw->type][plcd->hw->rotate][2]);
    lcd_write_halfword(plcd->io, y2 + lcd_cfg_address[plcd->hw->type][plcd->hw->rotate][3]);
    /* ???? */
    lcd_config_reg(plcd->io, 0x2c);
}

void lcd_draw_point(lcd* plcd, uint16_t x, uint16_t y, uint16_t color)
{
    lcd_set_address(plcd, x, y, x, y);
    lcd_write_halfword(plcd->io, color);
}

void lcd_fill(lcd* plcd, uint16_t x1, uint16_t y1, uint16_t x2, uint16_t y2, uint16_t color)
{
    uint16_t width, height;
    width  = x2 - x1 + 1;
    height = y2 - y1 + 1;
    
    color = (color << 8) | (color >> 8);

    if(!plcd->line_buffer) {
        for(int i = 0; i < height; i++) {
            for(int j = 0; j < width; j++) {
                lcd_draw_point(plcd, x1 + j, y1 + i, color);
            }
        }
    } else {
        for(int i = 0; i < width; i++)
            plcd->line_buffer[i] = color;

        lcd_set_address(plcd, x1, y1, x2, y2);
        for(int i = 0; i < height; i++)
            lcd_write_bulk(plcd->io, (uint8_t *)&plcd->line_buffer[0], width * 2);
    }
}

void lcd_print(lcd* plcd, uint16_t x, uint16_t y, const char *fmt, ...)
{
    unsigned char buffer[128] = { 0 }; 
    va_list ap;
    
    va_start(ap,fmt);
    vsnprintf((char*)buffer, sizeof(buffer), fmt, ap);
    va_end(ap);

    lcd_show_string(plcd, x, y, buffer);
}

/*** *p:??????? ?16?? ***/
void lcd_show_string(lcd* plcd, uint16_t x, uint16_t y, const uint8_t *p)
{
    while(*p != '\0') {
        if(x > plcd->hw->width - plcd->font.width) {
            x = 0;
            y += plcd->font.height;
        }

        lcd_show_char(plcd, x, y, *p++); 
        x += plcd->font.width;
    }
}

//???????????
//num:??????:" "--->"~"
void lcd_show_char(lcd* plcd, uint16_t x, uint16_t y, uint16_t chr)
{
    uint8_t width = 0;
    chr = chr - ' ';
    
    if(x > plcd->hw->width - plcd->font.width ||
       y > plcd->hw->height - plcd->font.height) {
        return;
    }

    lcd_set_address(plcd, x, y, x + plcd->font.width - 1, y + plcd->font.height - 1);
    
    for(int idx = 0; idx < plcd->font.bytes; idx++) {
        uint8_t data = plcd->font.addr[chr * plcd->font.bytes + idx];
        for(int pixel = 0; pixel < 8; pixel++) {
            if(data & 0x01)
                lcd_write_halfword(plcd->io, plcd->font.front_color);
            else
                lcd_write_halfword(plcd->io, plcd->font.back_color);
            data >>= 1;

            width++;
            if(width == plcd->font.width) {
                width = 0;
                break;
            }
        }
    }  	 	  
}
