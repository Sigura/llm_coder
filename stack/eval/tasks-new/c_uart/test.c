#include "fixture_uart.h"
#include "testkit.h"

/* fake device */
static uint32_t status, ctrl, rx_byte;
static uint8_t sent[256];
static size_t nsent;
static const uint8_t *rx_src;
static size_t rx_len, rx_pos;
static int ctrl_writes;

uint32_t uart_reg_read(int reg) {
    if (reg == UART_STATUS) return status;
    if (reg == UART_CTRL) return ctrl;
    if (reg == UART_DATA) {
        uint32_t v = rx_byte;
        status &= ~UART_RXNE;
        if (rx_pos < rx_len) { /* the next byte arrives at once */
            rx_byte = rx_src[rx_pos++];
            status |= UART_RXNE;
        }
        return v;
    }
    return 0xDEADu;
}

void uart_reg_write(int reg, uint32_t value) {
    if (reg == UART_DATA) {
        if (nsent < sizeof sent) sent[nsent++] = (uint8_t)value;
        status &= ~UART_TXE;
    } else if (reg == UART_CTRL) {
        ctrl = value;
        ctrl_writes++;
    }
}

static void dev_reset(void) {
    status = ctrl = rx_byte = 0;
    nsent = rx_len = rx_pos = 0;
    ctrl_writes = 0;
}

/* the device receives these bytes; one isr call drains them (up to the ring) */
static void dev_receive(const void *bytes, size_t n) {
    rx_src = bytes;
    rx_len = n;
    rx_pos = 0;
    if (n) {
        rx_byte = rx_src[rx_pos++];
        status |= UART_RXNE;
    }
    uart_isr();
}

static void dev_receive_str(const char *s) { dev_receive(s, strlen(s)); }

/* let the transmitter send everything that is queued */
static void dev_drain_tx(void) {
    for (int i = 0; i < 300; i++) {
        status |= UART_TXE;
        uart_isr();
    }
}

static void s1_fifo(void) {
    uint8_t mem[4], b = 0;
    ring_t r;
    ring_init(&r, mem, 4);
    EXPECT_EQ_INT(0, ring_count(&r));
    EXPECT_EQ_INT(4, ring_free(&r));
    EXPECT(ring_push(&r, 1) && ring_push(&r, 2) && ring_push(&r, 3));
    EXPECT_EQ_INT(3, ring_count(&r));
    EXPECT(ring_pop(&r, &b));
    EXPECT_EQ_INT(1, b);
    EXPECT(ring_pop(&r, &b));
    EXPECT_EQ_INT(2, b);
    EXPECT_EQ_INT(1, ring_count(&r));
    EXPECT_EQ_INT(3, ring_free(&r));
}

static void s1_full_and_empty(void) {
    uint8_t mem[3], b = 77;
    ring_t r;
    ring_init(&r, mem, 3);
    EXPECT(!ring_pop(&r, &b));
    EXPECT_EQ_INT(77, b);
    EXPECT(ring_push(&r, 10) && ring_push(&r, 11) && ring_push(&r, 12));
    EXPECT(!ring_push(&r, 13));
    EXPECT_EQ_INT(3, ring_count(&r));
    EXPECT_EQ_INT(0, ring_free(&r));
    EXPECT(ring_pop(&r, &b));
    EXPECT_EQ_INT(10, b);
}

static void s1_wraparound(void) {
    uint8_t mem[3], b;
    ring_t r;
    ring_init(&r, mem, 3);
    int next_in = 0, next_out = 0, ok = 1;
    for (int round = 0; round < 20; round++) {
        while (ring_free(&r)) ring_push(&r, (uint8_t)next_in++);
        for (int k = 0; k < 2; k++) {
            ring_pop(&r, &b);
            if (b != (uint8_t)next_out++) ok = 0;
        }
    }
    EXPECT(ok);
    EXPECT_EQ_INT(1, ring_count(&r));
}

static void s1_peek(void) {
    uint8_t mem[3], b = 99;
    ring_t r;
    ring_init(&r, mem, 3);
    ring_push(&r, 1);
    ring_push(&r, 2);
    ring_pop(&r, &b);
    ring_push(&r, 3);
    ring_push(&r, 4);
    EXPECT(ring_peek(&r, 0, &b));
    EXPECT_EQ_INT(2, b);
    EXPECT(ring_peek(&r, 2, &b));
    EXPECT_EQ_INT(4, b);
    b = 99;
    EXPECT(!ring_peek(&r, 3, &b));
    EXPECT_EQ_INT(3, ring_count(&r));
}

static void s1_cap_one(void) {
    uint8_t mem[1], b;
    ring_t r;
    ring_init(&r, mem, 1);
    EXPECT(ring_push(&r, 5));
    EXPECT(!ring_push(&r, 6));
    EXPECT(ring_pop(&r, &b) && b == 5);
    EXPECT(ring_push(&r, 7));
    EXPECT(ring_pop(&r, &b) && b == 7);
}

static void s2_init(void) {
    dev_reset();
    ctrl = UART_TXIE;
    uart_init();
    EXPECT_EQ_INT(UART_RXIE, ctrl);
    EXPECT_EQ_INT(0, uart_overruns());
    uint8_t buf[4];
    EXPECT_EQ_INT(0, uart_read(buf, 4));
}

static void s2_receive(void) {
    dev_reset();
    uart_init();
    dev_receive("\x01hello", 6);
    uint8_t buf[10] = {0};
    EXPECT_EQ_INT(4, uart_read(buf, 4));
    EXPECT(memcmp(buf, "\x01hel", 4) == 0);
    EXPECT_EQ_INT(2, uart_read(buf, 10));
    EXPECT(memcmp(buf, "lo", 2) == 0);
    EXPECT(!(status & UART_RXNE));
}

static void s2_overrun(void) {
    dev_reset();
    uart_init();
    uint8_t data[40];
    for (int i = 0; i < 40; i++) data[i] = (uint8_t)i;
    dev_receive(data, 40);
    EXPECT_EQ_INT(8, uart_overruns());
    uint8_t buf[40];
    EXPECT_EQ_INT(32, uart_read(buf, 40));
    EXPECT_EQ_INT(0, buf[0]);
    EXPECT_EQ_INT(31, buf[31]);
    dev_receive("ab", 2);
    EXPECT_EQ_INT(8, uart_overruns());
}

static void s2_low_byte_only(void) {
    dev_reset();
    uart_init();
    rx_byte = 0x1A5;
    status |= UART_RXNE;
    uart_isr();
    uint8_t b = 0;
    EXPECT_EQ_INT(1, uart_read(&b, 1));
    EXPECT_EQ_INT(0xA5, b);
}

static void s2_write_enables_txie(void) {
    dev_reset();
    uart_init();
    EXPECT(uart_write((const uint8_t *)"abc", 3));
    EXPECT_EQ_INT(UART_RXIE | UART_TXIE, ctrl);
    EXPECT_EQ_INT(0, nsent);
}

static void s2_isr_sends_one_byte(void) {
    dev_reset();
    uart_init();
    uart_write((const uint8_t *)"xy", 2);
    status |= UART_TXE;
    uart_isr();
    EXPECT_EQ_INT(1, nsent);
    EXPECT_EQ_INT('x', sent[0]);
    uart_isr(); /* TXE is clear now: nothing more */
    EXPECT_EQ_INT(1, nsent);
    EXPECT(ctrl & UART_TXIE);
    status |= UART_TXE;
    uart_isr();
    EXPECT_EQ_INT(2, nsent);
    EXPECT_EQ_INT('y', sent[1]);
    EXPECT_EQ_INT(UART_RXIE, ctrl);
}

static void s2_write_all_or_nothing(void) {
    dev_reset();
    uart_init();
    uint8_t big[UART_TX_CAP + 1];
    memset(big, 'z', sizeof big);
    EXPECT(!uart_write(big, UART_TX_CAP + 1));
    EXPECT_EQ_INT(UART_RXIE, ctrl);
    EXPECT(uart_write(big, UART_TX_CAP - 2));
    EXPECT(!uart_write(big, 3));
    EXPECT(uart_write((const uint8_t *)"AB", 2));
    dev_drain_tx();
    EXPECT_EQ_INT(UART_TX_CAP, nsent);
    EXPECT_EQ_INT('B', sent[UART_TX_CAP - 1]);
    EXPECT(uart_write(big, 0));
}

static void s2_ctrl_keeps_other_bits(void) {
    dev_reset();
    uart_init();
    ctrl |= 0x80u;
    uart_write((const uint8_t *)"q", 1);
    EXPECT_EQ_INT(0x80u | UART_RXIE | UART_TXIE, ctrl);
    dev_drain_tx();
    EXPECT_EQ_INT(0x80u | UART_RXIE, ctrl);
}

static char out[PROTO_MAX_PAYLOAD + 1];

static void s3_send_frame(void) {
    dev_reset();
    proto_init();
    EXPECT(proto_send("GPS,1"));
    dev_drain_tx();
    sent[nsent] = 0;
    /* 'G'^'P'^'S'^','^'1' = 0x59 */
    EXPECT_EQ_INT(9, nsent);
    EXPECT(memcmp(sent, "GPS,1*59\n", 9) == 0);
}

static void s3_send_invalid(void) {
    dev_reset();
    proto_init();
    char long_payload[PROTO_MAX_PAYLOAD + 2];
    memset(long_payload, 'a', sizeof long_payload - 1);
    long_payload[PROTO_MAX_PAYLOAD + 1] = 0;
    EXPECT(!proto_send(""));
    EXPECT(!proto_send("a*b"));
    EXPECT(!proto_send("tab\there"));
    EXPECT(!proto_send(long_payload));
    long_payload[PROTO_MAX_PAYLOAD] = 0;
    EXPECT(proto_send(long_payload));
    dev_drain_tx();
    EXPECT_EQ_INT(PROTO_MAX_PAYLOAD + 4, nsent);
}

static void s3_send_when_full(void) {
    dev_reset();
    proto_init();
    char p64[PROTO_MAX_PAYLOAD + 1];
    memset(p64, 'p', PROTO_MAX_PAYLOAD);
    p64[PROTO_MAX_PAYLOAD] = 0;
    EXPECT(proto_send(p64));       /* 68 bytes framed */
    EXPECT(!proto_send("abcdefghi")); /* 13 more: 81 > UART_TX_CAP */
    EXPECT(proto_send("abcdefgh"));
    EXPECT_EQ_INT(0, nsent);
}

static void s3_receive_line(void) {
    dev_reset();
    proto_init();
    dev_receive_str("GPS,1*59\n");
    EXPECT_EQ_INT(PROTO_LINE, proto_poll(out, sizeof out, 0));
    EXPECT_EQ_STR("GPS,1", out);
    EXPECT_EQ_INT(PROTO_NONE, proto_poll(out, sizeof out, 1));
}

static void s3_crlf_and_lowercase(void) {
    dev_reset();
    proto_init();
    dev_receive_str("A*41\r\n");
    EXPECT_EQ_INT(PROTO_LINE, proto_poll(out, sizeof out, 0));
    EXPECT_EQ_STR("A", out);
    dev_receive_str("n*6e\n");
    EXPECT_EQ_INT(PROTO_LINE, proto_poll(out, sizeof out, 0));
    EXPECT_EQ_STR("n", out);
}

static void s3_split_over_polls(void) {
    dev_reset();
    proto_init();
    dev_receive_str("GP");
    EXPECT_EQ_INT(PROTO_NONE, proto_poll(out, sizeof out, 0));
    dev_receive_str("S,1*5");
    EXPECT_EQ_INT(PROTO_NONE, proto_poll(out, sizeof out, 50));
    dev_receive_str("9\n");
    EXPECT_EQ_INT(PROTO_LINE, proto_poll(out, sizeof out, 120));
    EXPECT_EQ_STR("GPS,1", out);
}

static void s3_one_line_per_poll(void) {
    dev_reset();
    proto_init();
    dev_receive_str("A*41\nB*42\nC*4");
    EXPECT_EQ_INT(PROTO_LINE, proto_poll(out, sizeof out, 0));
    EXPECT_EQ_STR("A", out);
    EXPECT_EQ_INT(PROTO_LINE, proto_poll(out, sizeof out, 0));
    EXPECT_EQ_STR("B", out);
    EXPECT_EQ_INT(PROTO_NONE, proto_poll(out, sizeof out, 0));
    dev_receive_str("3\n");
    EXPECT_EQ_INT(PROTO_LINE, proto_poll(out, sizeof out, 0));
    EXPECT_EQ_STR("C", out);
}

static void s3_checksum_error(void) {
    dev_reset();
    proto_init();
    dev_receive_str("GPS,1*5A\nok*04\n");
    EXPECT_EQ_INT(PROTO_ERR_CHECKSUM, proto_poll(out, sizeof out, 0));
    EXPECT_EQ_INT(PROTO_LINE, proto_poll(out, sizeof out, 0));
    EXPECT_EQ_STR("ok", out);
}

static void s3_format_errors(void) {
    const char *bad[] = {"abc\n", "a*b*00\n", "a*4\n", "a*411\n", "a*G1\n", "*00\n", "\n", "a\tb*00\n"};
    dev_reset();
    proto_init();
    for (size_t i = 0; i < sizeof bad / sizeof bad[0]; i++) {
        dev_receive_str(bad[i]);
        int got = proto_poll(out, sizeof out, 0);
        if (got != PROTO_ERR_FORMAT) printf("  input %zu: ", i);
        EXPECT_EQ_INT(PROTO_ERR_FORMAT, got);
    }
}

static void s3_overflow(void) {
    dev_reset();
    proto_init();
    char longline[80];
    memset(longline, 'a', 69);
    longline[69] = 0;
    for (int k = 0; k < 3; k++) {
        dev_receive(longline + k * 23, 23);
        EXPECT_EQ_INT(PROTO_NONE, proto_poll(out, sizeof out, 0));
    }
    dev_receive_str("aaa\nok*04\n");
    EXPECT_EQ_INT(PROTO_ERR_OVERFLOW, proto_poll(out, sizeof out, 0));
    EXPECT_EQ_INT(PROTO_LINE, proto_poll(out, sizeof out, 0));
    EXPECT_EQ_STR("ok", out);
}

static void s3_longest_line_fits(void) {
    dev_reset();
    proto_init();
    char line[80];
    memset(line, 'B', 64); /* 64 x 'B' xors to 0 */
    memcpy(line + 64, "*00\r\n", 6);
    dev_receive(line, 32);
    EXPECT_EQ_INT(PROTO_NONE, proto_poll(out, sizeof out, 0));
    dev_receive(line + 32, 32);
    EXPECT_EQ_INT(PROTO_NONE, proto_poll(out, sizeof out, 0));
    dev_receive(line + 64, 5);
    EXPECT_EQ_INT(PROTO_LINE, proto_poll(out, sizeof out, 0));
    EXPECT_EQ_INT(64, strlen(out));
}

static void s3_timeout(void) {
    dev_reset();
    proto_init();
    dev_receive_str("GPS");
    EXPECT_EQ_INT(PROTO_NONE, proto_poll(out, sizeof out, 1000));
    EXPECT_EQ_INT(PROTO_NONE, proto_poll(out, sizeof out, 1099));
    EXPECT_EQ_INT(PROTO_ERR_TIMEOUT, proto_poll(out, sizeof out, 1100));
    EXPECT_EQ_INT(PROTO_NONE, proto_poll(out, sizeof out, 5000));
    dev_receive_str("A*41\n");
    EXPECT_EQ_INT(PROTO_LINE, proto_poll(out, sizeof out, 5001));
    EXPECT_EQ_STR("A", out);
}

int main(void) {
    TEST("s1 fifo order and counts", s1_fifo);
    TEST("s1 full and empty", s1_full_and_empty);
    TEST("s1 wraparound", s1_wraparound);
    TEST("s1 peek", s1_peek);
    TEST("s1 capacity one", s1_cap_one);
    TEST("s2 init", s2_init);
    TEST("s2 receive in isr, read", s2_receive);
    TEST("s2 overrun drops and counts", s2_overrun);
    TEST("s2 low 8 bits of DATA", s2_low_byte_only);
    TEST("s2 write sets TXIE, sends nothing itself", s2_write_enables_txie);
    TEST("s2 isr sends one byte when TXE", s2_isr_sends_one_byte);
    TEST("s2 write all or nothing", s2_write_all_or_nothing);
    TEST("s2 CTRL keeps other bits", s2_ctrl_keeps_other_bits);
    TEST("s3 send frame", s3_send_frame);
    TEST("s3 send rejects invalid payload", s3_send_invalid);
    TEST("s3 send when transmit ring is full", s3_send_when_full);
    TEST("s3 receive line", s3_receive_line);
    TEST("s3 CRLF and lowercase hex", s3_crlf_and_lowercase);
    TEST("s3 line split over polls", s3_split_over_polls);
    TEST("s3 one line per poll", s3_one_line_per_poll);
    TEST("s3 checksum error", s3_checksum_error);
    TEST("s3 format errors", s3_format_errors);
    TEST("s3 overflow", s3_overflow);
    TEST("s3 longest line fits", s3_longest_line_fits);
    TEST("s3 timeout drops partial line", s3_timeout);
    return tk_finish();
}
