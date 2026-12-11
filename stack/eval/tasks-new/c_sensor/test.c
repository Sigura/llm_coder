#include "fixture_i2c.h"
#include "testkit.h"

/* fake bus: device TMP-X at TMP_ADDR with 256 byte registers (16-bit reads take reg and reg+1); scripted results */
static uint8_t regs[256];
static int script[16], nscript, pos_script;
static int calls, writes, write_reads, delays[16], ndelays;
static uint8_t last_w[4];
static size_t last_wlen, last_rlen;
static int ignore_writes_to;

static int next_result(uint8_t addr) {
    calls++;
    if (pos_script < nscript) return script[pos_script++];
    return addr == TMP_ADDR ? I2C_OK : I2C_NACK;
}

int i2c_write(uint8_t addr, const uint8_t *data, size_t len) {
    writes++;
    last_wlen = len;
    memcpy(last_w, data, len < 4 ? len : 4);
    int rc = next_result(addr);
    if (rc == I2C_OK && len == 2 && data[0] != ignore_writes_to) regs[data[0]] = data[1];
    return rc;
}

int i2c_write_read(uint8_t addr, const uint8_t *wdata, size_t wlen, uint8_t *rdata, size_t rlen) {
    write_reads++;
    last_wlen = wlen;
    last_rlen = rlen;
    memcpy(last_w, wdata, wlen < 4 ? wlen : 4);
    int rc = next_result(addr);
    if (rc == I2C_OK)
        for (size_t i = 0; i < rlen; i++) rdata[i] = regs[(uint8_t)(wdata[0] + i)];
    return rc;
}

void delay_ms(unsigned ms) {
    if (ndelays < 16) delays[ndelays++] = (int)ms;
}

static void bus(const int *results, int n) {
    memset(regs, 0, sizeof regs);
    regs[TMP_REG_ID] = TMP_ID;
    if (n) memcpy(script, results, sizeof(int) * (size_t)n);
    nscript = n;
    pos_script = calls = writes = write_reads = ndelays = 0;
    ignore_writes_to = -1;
}

static void set_temp(uint16_t raw) {
    regs[TMP_REG_TEMP] = (uint8_t)(raw >> 8);
    regs[TMP_REG_TEMP + 1] = (uint8_t)raw;
}

static void s1_read(void) {
    bus(NULL, 0);
    regs[0x22] = 0x7E;
    uint8_t v = 0;
    EXPECT_EQ_INT(I2C_OK, reg_read(TMP_ADDR, 0x22, &v));
    EXPECT_EQ_INT(0x7E, v);
    EXPECT_EQ_INT(1, write_reads);
    EXPECT_EQ_INT(1, last_wlen);
    EXPECT_EQ_INT(0x22, last_w[0]);
    EXPECT_EQ_INT(1, last_rlen);
}

static void s1_write(void) {
    bus(NULL, 0);
    EXPECT_EQ_INT(I2C_OK, reg_write(TMP_ADDR, 0x10, 0xC3));
    EXPECT_EQ_INT(1, writes);
    EXPECT_EQ_INT(2, last_wlen);
    EXPECT_EQ_INT(0x10, last_w[0]);
    EXPECT_EQ_INT(0xC3, last_w[1]);
    EXPECT_EQ_INT(0xC3, regs[0x10]);
}

static void s1_read16_big_endian(void) {
    bus(NULL, 0);
    regs[0x30] = 0x12;
    regs[0x31] = 0xF4;
    uint16_t v = 0;
    EXPECT_EQ_INT(I2C_OK, reg_read16(TMP_ADDR, 0x30, &v));
    EXPECT_EQ_INT(0x12F4, v);
    EXPECT_EQ_INT(2, last_rlen);
    EXPECT_EQ_INT(1, calls);
}

static void s1_errors_unchanged(void) {
    int r[] = {I2C_BUSY, -7, I2C_NACK};
    bus(r, 3);
    uint8_t v = 0x55;
    uint16_t w = 0x5555;
    EXPECT_EQ_INT(I2C_BUSY, reg_read(TMP_ADDR, 1, &v));
    EXPECT_EQ_INT(-7, reg_read16(TMP_ADDR, 1, &w));
    EXPECT_EQ_INT(I2C_NACK, reg_write(TMP_ADDR, 1, 2));
    EXPECT_EQ_INT(0x55, v);
    EXPECT_EQ_INT(0x5555, w);
    EXPECT_EQ_INT(3, calls);
    EXPECT_EQ_INT(0, ndelays);
}

static void s1_other_address(void) {
    bus(NULL, 0);
    uint8_t v;
    EXPECT_EQ_INT(I2C_NACK, reg_read(0x50, 0, &v));
}

static void s2_ok(void) {
    bus(NULL, 0);
    regs[5] = 9;
    uint8_t v = 0;
    EXPECT_EQ_INT(SENSOR_OK, sensor_read(TMP_ADDR, 5, &v));
    EXPECT_EQ_INT(9, v);
    EXPECT_EQ_INT(SENSOR_OK, sensor_write(TMP_ADDR, 6, 1));
    EXPECT_EQ_INT(2, calls);
    EXPECT_EQ_INT(0, ndelays);
}

static void s2_busy_then_ok(void) {
    int r[] = {I2C_BUSY, I2C_BUSY, I2C_OK};
    bus(r, 3);
    regs[5] = 0x44;
    uint8_t v = 0;
    EXPECT_EQ_INT(SENSOR_OK, sensor_read(TMP_ADDR, 5, &v));
    EXPECT_EQ_INT(0x44, v);
    EXPECT_EQ_INT(3, calls);
    EXPECT_EQ_INT(2, ndelays);
    EXPECT_EQ_INT(1, delays[0]);
    EXPECT_EQ_INT(2, delays[1]);
}

static void s2_busy_four_times(void) {
    int r[] = {I2C_BUSY, I2C_BUSY, I2C_BUSY, I2C_BUSY, I2C_OK};
    bus(r, 5);
    EXPECT_EQ_INT(SENSOR_EBUSY, sensor_write(TMP_ADDR, 5, 1));
    EXPECT_EQ_INT(4, calls);
    EXPECT_EQ_INT(3, ndelays);
    EXPECT_EQ_INT(4, delays[2]);
    EXPECT_EQ_INT(0, regs[5]);
}

static void s2_nack_no_retry(void) {
    int r[] = {I2C_NACK};
    bus(r, 1);
    uint16_t v = 7;
    EXPECT_EQ_INT(SENSOR_ENODEV, sensor_read16(TMP_ADDR, 0, &v));
    EXPECT_EQ_INT(1, calls);
    EXPECT_EQ_INT(0, ndelays);
    EXPECT_EQ_INT(7, v);
}

static void s2_other_error_eio(void) {
    int r[] = {-3};
    bus(r, 1);
    uint8_t v;
    EXPECT_EQ_INT(SENSOR_EIO, sensor_read(TMP_ADDR, 0, &v));
    int r2[] = {I2C_BUSY, -9};
    bus(r2, 2);
    EXPECT_EQ_INT(SENSOR_EIO, sensor_write(TMP_ADDR, 0, 1));
    EXPECT_EQ_INT(2, calls);
    EXPECT_EQ_INT(1, ndelays);
}

static void s2_busy_then_nack(void) {
    int r[] = {I2C_BUSY, I2C_NACK};
    bus(r, 2);
    uint16_t v;
    EXPECT_EQ_INT(SENSOR_ENODEV, sensor_read16(TMP_ADDR, 0, &v));
    EXPECT_EQ_INT(2, calls);
}

static void s2_write_verify(void) {
    bus(NULL, 0);
    EXPECT_EQ_INT(SENSOR_OK, sensor_write_verify(TMP_ADDR, 0x20, 0x5A));
    EXPECT_EQ_INT(1, writes);
    EXPECT_EQ_INT(1, write_reads);
    bus(NULL, 0);
    ignore_writes_to = 0x20;
    EXPECT_EQ_INT(SENSOR_EVERIFY, sensor_write_verify(TMP_ADDR, 0x20, 0x5A));
}

static void s2_write_verify_errors(void) {
    int r[] = {I2C_NACK};
    bus(r, 1);
    EXPECT_EQ_INT(SENSOR_ENODEV, sensor_write_verify(TMP_ADDR, 0x20, 1));
    EXPECT_EQ_INT(0, write_reads);
    int r2[] = {I2C_OK, -4};
    bus(r2, 2);
    EXPECT_EQ_INT(SENSOR_EIO, sensor_write_verify(TMP_ADDR, 0x20, 1));
}

static void s3_init(void) {
    bus(NULL, 0);
    temp_t t;
    t.count = 3;
    t.next = 2;
    EXPECT_EQ_INT(SENSOR_OK, temp_init(&t));
    EXPECT_EQ_INT(TMP_CONFIG_START, regs[TMP_REG_CONFIG]);
    EXPECT_EQ_INT(0, t.count);
    EXPECT_EQ_INT(0, t.next);
}

static void s3_init_wrong_id(void) {
    bus(NULL, 0);
    regs[TMP_REG_ID] = 0xA4;
    temp_t t;
    EXPECT_EQ_INT(SENSOR_ENODEV, temp_init(&t));
    EXPECT_EQ_INT(0, writes);
}

static void s3_init_errors(void) {
    int r[] = {I2C_NACK};
    bus(r, 1);
    temp_t t;
    EXPECT_EQ_INT(SENSOR_ENODEV, temp_init(&t));
    bus(NULL, 0);
    ignore_writes_to = TMP_REG_CONFIG;
    EXPECT_EQ_INT(SENSOR_EVERIFY, temp_init(&t));
}

static void s3_conversion(void) {
    static const struct { uint16_t raw; int32_t milli; } cases[] = {
        {0x1910, 25063}, {0x0000, 0}, {0x0010, 63}, {0x0020, 125}, {0x7FF0, 127938},
        {0xFFF0, -63}, {0xE6F0, -25063}, {0x8000, -128000}, {0x191F, 25063}, {0xFFFF, -63}};
    temp_t t;
    for (size_t i = 0; i < sizeof cases / sizeof cases[0]; i++) {
        bus(NULL, 0);
        temp_init(&t);
        set_temp(cases[i].raw);
        int32_t m = 12345;
        EXPECT_EQ_INT(SENSOR_OK, temp_read(&t, &m));
        if (m != cases[i].milli) printf("  raw 0x%04X: ", cases[i].raw);
        EXPECT_EQ_INT(cases[i].milli, m);
    }
}

static void s3_read_uses_retries(void) {
    temp_t t;
    bus(NULL, 0);
    temp_init(&t);
    set_temp(0x0100);
    int r[] = {I2C_BUSY, I2C_OK};
    memcpy(script, r, sizeof r);
    nscript = 2;
    pos_script = 0;
    int32_t m = 0;
    EXPECT_EQ_INT(SENSOR_OK, temp_read(&t, &m));
    EXPECT_EQ_INT(1000, m);
}

static void s3_failed_read_untouched(void) {
    temp_t t;
    bus(NULL, 0);
    temp_init(&t);
    set_temp(0x0100);
    int32_t m = 0;
    temp_read(&t, &m);
    int r[] = {-8};
    memcpy(script, r, sizeof r);
    nscript = 1;
    pos_script = 0;
    m = 777;
    EXPECT_EQ_INT(SENSOR_EIO, temp_read(&t, &m));
    EXPECT_EQ_INT(777, m);
    EXPECT_EQ_INT(1, t.count);
    EXPECT_EQ_INT(1, t.next);
}

static void s3_average(void) {
    temp_t t;
    bus(NULL, 0);
    temp_init(&t);
    int32_t m = 4242;
    EXPECT_EQ_INT(SENSOR_ENODATA, temp_average(&t, &m));
    EXPECT_EQ_INT(4242, m);
    uint16_t raws[] = {0x1000, 0x1100, 0x1200}; /* 16000, 17000, 18000 */
    for (int i = 0; i < 3; i++) {
        set_temp(raws[i]);
        temp_read(&t, &m);
    }
    EXPECT_EQ_INT(SENSOR_OK, temp_average(&t, &m));
    EXPECT_EQ_INT(17000, m);
}

static void s3_average_window(void) {
    temp_t t;
    bus(NULL, 0);
    temp_init(&t);
    int32_t m;
    uint16_t raws[] = {0x0010, 0x0020, 0x0030, 0x0040, 0x0050, 0x0060}; /* 63, 125, 188, 250, 313, 375 */
    for (int i = 0; i < 6; i++) {
        set_temp(raws[i]);
        temp_read(&t, &m);
    }
    EXPECT_EQ_INT(4, t.count);
    EXPECT_EQ_INT(2, t.next);
    EXPECT_EQ_INT(375, t.samples[1]);
    temp_average(&t, &m);
    EXPECT_EQ_INT((188 + 250 + 313 + 375) / 4, m);
}

static void s3_average_truncates(void) {
    temp_t t;
    bus(NULL, 0);
    temp_init(&t);
    int32_t m;
    uint16_t raws[] = {0xFFF0, 0xFFE0}; /* -63, -125: mean -94 */
    for (int i = 0; i < 2; i++) {
        set_temp(raws[i]);
        temp_read(&t, &m);
    }
    temp_average(&t, &m);
    EXPECT_EQ_INT(-94, m);
}

static void s3_fahrenheit(void) {
    EXPECT_EQ_INT(32000, milli_c_to_milli_f(0));
    EXPECT_EQ_INT(212000, milli_c_to_milli_f(100000));
    EXPECT_EQ_INT(-40000, milli_c_to_milli_f(-40000));
    EXPECT_EQ_INT(77113, milli_c_to_milli_f(25063));
    EXPECT_EQ_INT(31999, milli_c_to_milli_f(-1));
    EXPECT_EQ_INT(1832000, milli_c_to_milli_f(1000000));
    EXPECT_EQ_INT(-1768000, milli_c_to_milli_f(-1000000));
}

int main(void) {
    TEST("s1 read register", s1_read);
    TEST("s1 write register", s1_write);
    TEST("s1 read16 high byte first", s1_read16_big_endian);
    TEST("s1 errors returned unchanged, value kept", s1_errors_unchanged);
    TEST("s1 other address", s1_other_address);
    TEST("s2 ok without retry", s2_ok);
    TEST("s2 busy then ok", s2_busy_then_ok);
    TEST("s2 busy four times", s2_busy_four_times);
    TEST("s2 NACK no retry", s2_nack_no_retry);
    TEST("s2 other errors are EIO", s2_other_error_eio);
    TEST("s2 busy then NACK", s2_busy_then_nack);
    TEST("s2 write verify", s2_write_verify);
    TEST("s2 write verify errors", s2_write_verify_errors);
    TEST("s3 init", s3_init);
    TEST("s3 init wrong id", s3_init_wrong_id);
    TEST("s3 init errors", s3_init_errors);
    TEST("s3 conversion and rounding", s3_conversion);
    TEST("s3 read uses retries", s3_read_uses_retries);
    TEST("s3 failed read leaves state", s3_failed_read_untouched);
    TEST("s3 average", s3_average);
    TEST("s3 average window", s3_average_window);
    TEST("s3 average truncates toward zero", s3_average_truncates);
    TEST("s3 fahrenheit", s3_fahrenheit);
    return tk_finish();
}
