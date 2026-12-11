#include "fixture_i2c.h"

int reg_read(uint8_t addr, uint8_t reg, uint8_t *val) {
    return i2c_write_read(addr, &reg, 1, val, 1);
}

int reg_write(uint8_t addr, uint8_t reg, uint8_t val) {
    uint8_t buf[2] = {reg, val};
    return i2c_write(addr, buf, 2);
}

int reg_read16(uint8_t addr, uint8_t reg, uint16_t *val) {
    uint8_t buf[2];
    int rc = i2c_write_read(addr, &reg, 1, buf, 2);
    if (rc == I2C_OK) *val = (uint16_t)(buf[0] << 8 | buf[1]);
    return rc;
}

typedef enum { OP_READ, OP_WRITE, OP_READ16 } op_t;

static int with_retry(op_t op, uint8_t addr, uint8_t reg, void *val) {
    static const unsigned delays[] = {1, 2, 4};
    for (int attempt = 0;; attempt++) {
        int rc = op == OP_READ    ? reg_read(addr, reg, val)
                 : op == OP_WRITE ? reg_write(addr, reg, *(uint8_t *)val)
                                  : reg_read16(addr, reg, val);
        if (rc == I2C_OK) return SENSOR_OK;
        if (rc == I2C_NACK) return SENSOR_ENODEV;
        if (rc != I2C_BUSY) return SENSOR_EIO;
        if (attempt == 3) return SENSOR_EBUSY;
        delay_ms(delays[attempt]);
    }
}

int sensor_read(uint8_t addr, uint8_t reg, uint8_t *val) { return with_retry(OP_READ, addr, reg, val); }
int sensor_write(uint8_t addr, uint8_t reg, uint8_t val) { return with_retry(OP_WRITE, addr, reg, &val); }
int sensor_read16(uint8_t addr, uint8_t reg, uint16_t *val) { return with_retry(OP_READ16, addr, reg, val); }

int sensor_write_verify(uint8_t addr, uint8_t reg, uint8_t val) {
    uint8_t back;
    int rc = sensor_write(addr, reg, val);
    if (rc == SENSOR_OK) rc = sensor_read(addr, reg, &back);
    if (rc != SENSOR_OK) return rc;
    return back == val ? SENSOR_OK : SENSOR_EVERIFY;
}

int temp_init(temp_t *t) {
    uint8_t id;
    int rc = sensor_read(TMP_ADDR, TMP_REG_ID, &id);
    if (rc != SENSOR_OK) return rc;
    if (id != TMP_ID) return SENSOR_ENODEV;
    rc = sensor_write_verify(TMP_ADDR, TMP_REG_CONFIG, TMP_CONFIG_START);
    if (rc != SENSOR_OK) return rc;
    t->count = 0;
    t->next = 0;
    return SENSOR_OK;
}

int temp_read(temp_t *t, int32_t *milli_c) {
    uint16_t raw;
    int rc = sensor_read16(TMP_ADDR, TMP_REG_TEMP, &raw);
    if (rc != SENSOR_OK) return rc;
    int32_t sixteenths = raw >> 4;
    if (sixteenths & 0x800) sixteenths -= 0x1000;
    int32_t twice = sixteenths * 125; /* 2 x milli-degrees */
    int32_t m = twice >= 0 ? (twice + 1) / 2 : -((-twice + 1) / 2);
    t->samples[t->next] = m;
    t->next = (t->next + 1) % TMP_AVG_N;
    if (t->count < TMP_AVG_N) t->count++;
    *milli_c = m;
    return SENSOR_OK;
}

int temp_average(const temp_t *t, int32_t *milli_c) {
    if (t->count == 0) return SENSOR_ENODATA;
    int64_t sum = 0;
    for (int i = 0; i < t->count; i++) sum += t->samples[i];
    *milli_c = (int32_t)(sum / t->count);
    return SENSOR_OK;
}

int32_t milli_c_to_milli_f(int32_t milli_c) { return milli_c * 9 / 5 + 32000; }
