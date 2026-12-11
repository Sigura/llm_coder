#ifndef FIXTURE_I2C_H
#define FIXTURE_I2C_H
#include <stddef.h>
#include <stdint.h>

/* ---- fake I2C bus (implemented by the tests) ---- */
#define I2C_OK 0
#define I2C_NACK (-1) /* no device answered */
#define I2C_BUSY (-2) /* bus busy, try again later */
/* other negative values: other bus errors */
int i2c_write(uint8_t addr, const uint8_t *data, size_t len);
int i2c_write_read(uint8_t addr, const uint8_t *wdata, size_t wlen, uint8_t *rdata, size_t rlen);
void delay_ms(unsigned ms);

/* ---- step 1: register access ---- */
int reg_read(uint8_t addr, uint8_t reg, uint8_t *val);
int reg_write(uint8_t addr, uint8_t reg, uint8_t val);
int reg_read16(uint8_t addr, uint8_t reg, uint16_t *val);

/* ---- step 2: retries and error codes ---- */
#define SENSOR_OK 0
#define SENSOR_EIO (-5)
#define SENSOR_EBUSY (-16)
#define SENSOR_ENODEV (-19)
#define SENSOR_EVERIFY (-22)
#define SENSOR_ENODATA (-61)
int sensor_read(uint8_t addr, uint8_t reg, uint8_t *val);
int sensor_write(uint8_t addr, uint8_t reg, uint8_t val);
int sensor_read16(uint8_t addr, uint8_t reg, uint16_t *val);
int sensor_write_verify(uint8_t addr, uint8_t reg, uint8_t val);

/* ---- step 3: temperature reader ---- */
#define TMP_ADDR 0x48
#define TMP_REG_TEMP 0x00
#define TMP_REG_CONFIG 0x01
#define TMP_REG_ID 0x0F
#define TMP_ID 0xA5
#define TMP_CONFIG_START 0x60
#define TMP_AVG_N 4
typedef struct {
    int32_t samples[TMP_AVG_N];
    int count;
    int next;
} temp_t;
int temp_init(temp_t *t);
int temp_read(temp_t *t, int32_t *milli_c);
int temp_average(const temp_t *t, int32_t *milli_c);
int32_t milli_c_to_milli_f(int32_t milli_c);

#endif
