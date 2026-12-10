#include "fixture_uart.h"

#include <string.h>

void ring_init(ring_t *r, uint8_t *storage, size_t cap)
{
    r->data = storage;
    r->cap = cap;
    r->head = 0;
    r->count = 0;
}

bool ring_push(ring_t *r, uint8_t b)
{
    if (r->count >= r->cap)
        return false;
    r->data[(r->head + r->count) % r->cap] = b;
    r->count++;
    return true;
}

bool ring_pop(ring_t *r, uint8_t *out)
{
    if (r->count == 0)
        return false;
    *out = r->data[r->head];
    r->head = (r->head + 1) % r->cap;
    r->count--;
    return true;
}

bool ring_peek(const ring_t *r, size_t i, uint8_t *out)
{
    if (i >= r->count)
        return false;
    *out = r->data[(r->head + i) % r->cap];
    return true;
}

size_t ring_count(const ring_t *r) { return r->count; }

size_t ring_free(const ring_t *r) { return r->cap - r->count; }

static uint8_t rx_storage[UART_RX_CAP];
static uint8_t tx_storage[UART_TX_CAP];
static ring_t rx_ring;
static ring_t tx_ring;
static unsigned overruns;

void uart_init(void)
{
    ring_init(&rx_ring, rx_storage, UART_RX_CAP);
    ring_init(&tx_ring, tx_storage, UART_TX_CAP);
    overruns = 0;
    uart_reg_write(UART_CTRL, UART_RXIE);
}

void uart_isr(void)
{
    while (uart_reg_read(UART_STATUS) & UART_RXNE) {
        uint8_t b = (uint8_t)(uart_reg_read(UART_DATA) & 0xFFu);
        if (!ring_push(&rx_ring, b))
            overruns++;
    }
    if ((uart_reg_read(UART_STATUS) & UART_TXE) && ring_count(&tx_ring) > 0) {
        uint8_t b;
        ring_pop(&tx_ring, &b);
        uart_reg_write(UART_DATA, b);
    }
    if (ring_count(&tx_ring) == 0)
        uart_reg_write(UART_CTRL, uart_reg_read(UART_CTRL) & ~UART_TXIE);
}

bool uart_write(const uint8_t *buf, size_t n)
{
    if (n == 0)
        return true;
    if (ring_free(&tx_ring) < n)
        return false;
    for (size_t i = 0; i < n; i++)
        ring_push(&tx_ring, buf[i]);
    uart_reg_write(UART_CTRL, uart_reg_read(UART_CTRL) | UART_TXIE);
    return true;
}

size_t uart_read(uint8_t *buf, size_t max)
{
    size_t n = 0;
    while (n < max && ring_pop(&rx_ring, &buf[n]))
        n++;
    return n;
}

unsigned uart_overruns(void) { return overruns; }

#define LINE_MAX_LEN (PROTO_MAX_PAYLOAD + 4)

static char line_buf[LINE_MAX_LEN];
static size_t line_len;
static bool line_overflow;
static bool line_started;
static uint32_t line_last_ms;

static void line_reset(void)
{
    line_len = 0;
    line_overflow = false;
    line_started = false;
}

void proto_init(void)
{
    uart_init();
    line_reset();
    line_last_ms = 0;
}

static bool payload_valid(const char *p, size_t n)
{
    if (n < 1 || n > PROTO_MAX_PAYLOAD)
        return false;
    for (size_t i = 0; i < n; i++) {
        unsigned char c = (unsigned char)p[i];
        if (c < 0x20 || c > 0x7E || c == '*')
            return false;
    }
    return true;
}

static uint8_t checksum(const char *p, size_t n)
{
    uint8_t x = 0;
    for (size_t i = 0; i < n; i++)
        x ^= (uint8_t)p[i];
    return x;
}

static int hex_value(char c)
{
    if (c >= '0' && c <= '9')
        return c - '0';
    if (c >= 'A' && c <= 'F')
        return c - 'A' + 10;
    if (c >= 'a' && c <= 'f')
        return c - 'a' + 10;
    return -1;
}

bool proto_send(const char *payload)
{
    static const char digits[] = "0123456789ABCDEF";
    size_t n = 0;
    while (n <= PROTO_MAX_PAYLOAD && payload[n] != '\0')
        n++;
    if (!payload_valid(payload, n))
        return false;
    uint8_t frame[PROTO_MAX_PAYLOAD + 4];
    memcpy(frame, payload, n);
    uint8_t sum = checksum(payload, n);
    frame[n] = '*';
    frame[n + 1] = (uint8_t)digits[sum >> 4];
    frame[n + 2] = (uint8_t)digits[sum & 0xF];
    frame[n + 3] = '\n';
    return uart_write(frame, n + 4);
}

static int parse_line(char *out)
{
    size_t n = line_len;
    if (n > 0 && line_buf[n - 1] == '\r')
        n--;
    size_t star = n;
    for (size_t i = 0; i < n; i++) {
        if (line_buf[i] == '*') {
            if (star != n)
                return PROTO_ERR_FORMAT;
            star = i;
        }
    }
    if (star == n || n - star - 1 != 2)
        return PROTO_ERR_FORMAT;
    if (!payload_valid(line_buf, star))
        return PROTO_ERR_FORMAT;
    int hi = hex_value(line_buf[star + 1]);
    int lo = hex_value(line_buf[star + 2]);
    if (hi < 0 || lo < 0)
        return PROTO_ERR_FORMAT;
    if (checksum(line_buf, star) != (uint8_t)(hi << 4 | lo))
        return PROTO_ERR_CHECKSUM;
    memcpy(out, line_buf, star);
    out[star] = '\0';
    return PROTO_LINE;
}

int proto_poll(char *out, size_t out_size, uint32_t now_ms)
{
    (void)out_size;
    uint8_t b;
    while (uart_read(&b, 1) == 1) {
        line_last_ms = now_ms;
        if (b == '\n') {
            int rc = line_overflow ? PROTO_ERR_OVERFLOW : parse_line(out);
            line_reset();
            return rc;
        }
        line_started = true;
        if (line_overflow)
            continue;
        if (line_len < LINE_MAX_LEN) {
            line_buf[line_len++] = (char)b;
        } else {
            line_overflow = true;
            line_len = 0;
        }
    }
    if (line_started && (uint32_t)(now_ms - line_last_ms) >= PROTO_TIMEOUT_MS) {
        line_reset();
        return PROTO_ERR_TIMEOUT;
    }
    return PROTO_NONE;
}
