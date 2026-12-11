#include "fixture_uart.h"

#include <stdio.h>
#include <string.h>

void ring_init(ring_t *r, uint8_t *storage, size_t cap) {
    r->data = storage;
    r->cap = cap;
    r->head = 0;
    r->count = 0;
}

bool ring_push(ring_t *r, uint8_t b) {
    if (r->count == r->cap) return false;
    r->data[(r->head + r->count) % r->cap] = b;
    r->count++;
    return true;
}

bool ring_pop(ring_t *r, uint8_t *out) {
    if (r->count == 0) return false;
    *out = r->data[r->head];
    r->head = (r->head + 1) % r->cap;
    r->count--;
    return true;
}

bool ring_peek(const ring_t *r, size_t i, uint8_t *out) {
    if (i >= r->count) return false;
    *out = r->data[(r->head + i) % r->cap];
    return true;
}

size_t ring_count(const ring_t *r) { return r->count; }
size_t ring_free(const ring_t *r) { return r->cap - r->count; }
static uint8_t rx_mem[UART_RX_CAP], tx_mem[UART_TX_CAP];
static ring_t rx, tx;
static unsigned overruns;

void uart_init(void) {
    ring_init(&rx, rx_mem, UART_RX_CAP);
    ring_init(&tx, tx_mem, UART_TX_CAP);
    overruns = 0;
    uart_reg_write(UART_CTRL, UART_RXIE);
}

void uart_isr(void) {
    while (uart_reg_read(UART_STATUS) & UART_RXNE) {
        uint8_t b = (uint8_t)(uart_reg_read(UART_DATA) & 0xFF);
        if (!ring_push(&rx, b)) overruns++;
    }
    uint8_t b;
    if ((uart_reg_read(UART_STATUS) & UART_TXE) && ring_pop(&tx, &b)) uart_reg_write(UART_DATA, b);
    if (ring_count(&tx) == 0) uart_reg_write(UART_CTRL, uart_reg_read(UART_CTRL) & ~UART_TXIE);
}

bool uart_write(const uint8_t *buf, size_t n) {
    if (ring_free(&tx) < n) return false;
    if (n == 0) return true;
    for (size_t i = 0; i < n; i++) ring_push(&tx, buf[i]);
    uart_reg_write(UART_CTRL, uart_reg_read(UART_CTRL) | UART_TXIE);
    return true;
}

size_t uart_read(uint8_t *buf, size_t max) {
    size_t n = 0;
    while (n < max && ring_pop(&rx, &buf[n])) n++;
    return n;
}

unsigned uart_overruns(void) { return overruns; }

#define LINE_MAX (PROTO_MAX_PAYLOAD + 4)
static char line[LINE_MAX];
static size_t line_len;
static bool dropping;
static uint32_t last_byte_ms;

void proto_init(void) {
    uart_init();
    line_len = 0;
    dropping = false;
}

static bool payload_ok(const char *p, size_t n) {
    if (n < 1 || n > PROTO_MAX_PAYLOAD) return false;
    for (size_t i = 0; i < n; i++)
        if (p[i] < 0x20 || p[i] > 0x7E || p[i] == '*') return false;
    return true;
}

static uint8_t checksum(const char *p, size_t n) {
    uint8_t c = 0;
    for (size_t i = 0; i < n; i++) c ^= (uint8_t)p[i];
    return c;
}

bool proto_send(const char *payload) {
    size_t n = strlen(payload);
    if (!payload_ok(payload, n)) return false;
    char frame[PROTO_MAX_PAYLOAD + 5];
    snprintf(frame, sizeof frame, "%s*%02X\n", payload, checksum(payload, n));
    return uart_write((const uint8_t *)frame, n + 4);
}

static int hexval(char h) {
    const char *d = "0123456789abcdef", *p = h ? strchr(d, h | 0x20) : NULL;
    return p ? (int)(p - d) : -1;
}

static int parse_line(char *out, size_t n) {
    if (n > 0 && line[n - 1] == '\r') n--;
    char *star = memchr(line, '*', n);
    if (!star || (size_t)(star - line) + 3 != n) return PROTO_ERR_FORMAT;
    size_t plen = (size_t)(star - line);
    int hi = hexval(star[1]), lo = hexval(star[2]);
    if (hi < 0 || lo < 0 || !payload_ok(line, plen)) return PROTO_ERR_FORMAT;
    if (checksum(line, plen) != (uint8_t)(hi * 16 + lo)) return PROTO_ERR_CHECKSUM;
    memcpy(out, line, plen);
    out[plen] = '\0';
    return PROTO_LINE;
}

int proto_poll(char *out, size_t out_size, uint32_t now_ms) {
    (void)out_size;
    uint8_t b;
    while (uart_read(&b, 1) == 1) {
        last_byte_ms = now_ms;
        if (b == '\n') {
            size_t n = line_len;
            bool overflow = dropping;
            line_len = 0;
            dropping = false;
            return overflow ? PROTO_ERR_OVERFLOW : parse_line(out, n);
        }
        if (dropping) continue;
        if (line_len == LINE_MAX) {
            dropping = true;
            line_len = 0;
            continue;
        }
        line[line_len++] = (char)b;
    }
    if (line_len > 0 && now_ms - last_byte_ms >= PROTO_TIMEOUT_MS) {
        line_len = 0;
        return PROTO_ERR_TIMEOUT;
    }
    return PROTO_NONE;
}
