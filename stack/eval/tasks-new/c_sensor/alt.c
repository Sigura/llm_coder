#include "fixture_i2c.h"

int reg_read(uint8_t addr, uint8_t reg, uint8_t *val)
{
    uint8_t w[1] = {reg};
    uint8_t r[1];
    int rc = i2c_write_read(addr, w, 1, r, 1);
    if (rc == I2C_OK)
        *val = r[0];
    return rc;
}

int reg_write(uint8_t addr, uint8_t reg, uint8_t val)
{
    uint8_t w[2] = {reg, val};
    return i2c_write(addr, w, 2);
}

int reg_read16(uint8_t addr, uint8_t reg, uint16_t *val)
{
    uint8_t w[1] = {reg};
    uint8_t r[2];
    int rc = i2c_write_read(addr, w, 1, r, 2);
    if (rc == I2C_OK)
        *val = (uint16_t)((unsigned)r[0] << 8 | r[1]);
    return rc;
}

static int map_result(int rc)
{
    if (rc == I2C_OK)
        return SENSOR_OK;
    if (rc == I2C_BUSY)
        return SENSOR_EBUSY;
    if (rc == I2C_NACK)
        return SENSOR_ENODEV;
    return SENSOR_EIO;
}

enum { OP_READ, OP_WRITE, OP_READ16 };

static int with_retry(int op, uint8_t addr, uint8_t reg, uint8_t wval, uint8_t *val8, uint16_t *val16)
{
    static const unsigned delays[] = {1, 2, 4};
    int rc = I2C_BUSY;
    for (int attempt = 0; attempt < 4; attempt++) {
        if (attempt > 0)
            delay_ms(delays[attempt - 1]);
        switch (op) {
        case OP_READ:
            rc = reg_read(addr, reg, val8);
            break;
        case OP_WRITE:
            rc = reg_write(addr, reg, wval);
            break;
        default:
            rc = reg_read16(addr, reg, val16);
            break;
        }
        if (rc != I2C_BUSY)
            break;
    }
    return map_result(rc);
}

int sensor_read(uint8_t addr, uint8_t reg, uint8_t *val)
{
    return with_retry(OP_READ, addr, reg, 0, val, NULL);
}

int sensor_write(uint8_t addr, uint8_t reg, uint8_t val)
{
    return with_retry(OP_WRITE, addr, reg, val, NULL, NULL);
}

int sensor_read16(uint8_t addr, uint8_t reg, uint16_t *val)
{
    return with_retry(OP_READ16, addr, reg, 0, NULL, val);
}

int sensor_write_verify(uint8_t addr, uint8_t reg, uint8_t val)
{
    int rc = sensor_write(addr, reg, val);
    if (rc != SENSOR_OK)
        return rc;
    uint8_t back;
    rc = sensor_read(addr, reg, &back);
    if (rc != SENSOR_OK)
        return rc;
    return back == val ? SENSOR_OK : SENSOR_EVERIFY;
}

int temp_init(temp_t *t)
{
    uint8_t id;
    int rc = sensor_read(TMP_ADDR, TMP_REG_ID, &id);
    if (rc != SENSOR_OK)
        return rc;
    if (id != TMP_ID)
        return SENSOR_ENODEV;
    rc = sensor_write_verify(TMP_ADDR, TMP_REG_CONFIG, TMP_CONFIG_START);
    if (rc != SENSOR_OK)
        return rc;
    t->count = 0;
    t->next = 0;
    return SENSOR_OK;
}

int temp_read(temp_t *t, int32_t *milli_c)
{
    uint16_t raw;
    int rc = sensor_read16(TMP_ADDR, TMP_REG_TEMP, &raw);
    if (rc != SENSOR_OK)
        return rc;
    int32_t steps = (int32_t)(raw >> 4);
    if (steps >= 2048)
        steps -= 4096;
    /* steps * 62.5 rounded half away from zero */
    int32_t twice = steps * 125;
    int32_t mc = twice >= 0 ? (twice + 1) / 2 : (twice - 1) / 2;
    *milli_c = mc;
    t->samples[t->next] = mc;
    t->next = (t->next + 1) % TMP_AVG_N;
    if (t->count < TMP_AVG_N)
        t->count++;
    return SENSOR_OK;
}

int temp_average(const temp_t *t, int32_t *milli_c)
{
    if (t->count == 0)
        return SENSOR_ENODATA;
    int64_t sum = 0;
    for (int i = 0; i < t->count; i++)
        sum += t->samples[i];
    *milli_c = (int32_t)(sum / t->count);
    return SENSOR_OK;
}

int32_t milli_c_to_milli_f(int32_t milli_c)
{
    return (int32_t)((int64_t)milli_c * 9 / 5 + 32000);
}
