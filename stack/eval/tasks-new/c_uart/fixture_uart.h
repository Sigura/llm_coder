#ifndef FIXTURE_UART_H
#define FIXTURE_UART_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

/* ---- fake UART registers (implemented by the tests) ---- */
enum { UART_STATUS = 0, UART_DATA = 1, UART_CTRL = 2 };
#define UART_RXNE (1u << 0) /* STATUS: a received byte waits in DATA */
#define UART_TXE  (1u << 1) /* STATUS: DATA can take a byte to send */
#define UART_RXIE (1u << 0) /* CTRL: interrupt when RXNE is set */
#define UART_TXIE (1u << 1) /* CTRL: interrupt when TXE is set */
uint32_t uart_reg_read(int reg);
void uart_reg_write(int reg, uint32_t value);

/* ---- step 1: ring buffer ---- */
typedef struct {
    uint8_t *data;
    size_t cap;
    size_t head;
    size_t count;
} ring_t;
void ring_init(ring_t *r, uint8_t *storage, size_t cap);
bool ring_push(ring_t *r, uint8_t b);
bool ring_pop(ring_t *r, uint8_t *out);
bool ring_peek(const ring_t *r, size_t i, uint8_t *out);
size_t ring_count(const ring_t *r);
size_t ring_free(const ring_t *r);

/* ---- step 2: UART driver ---- */
#define UART_RX_CAP 32
#define UART_TX_CAP 80
void uart_init(void);
void uart_isr(void);
bool uart_write(const uint8_t *buf, size_t n);
size_t uart_read(uint8_t *buf, size_t max);
unsigned uart_overruns(void);

/* ---- step 3: line protocol ---- */
enum {
    PROTO_NONE = 0,
    PROTO_LINE = 1,
    PROTO_ERR_CHECKSUM = -1,
    PROTO_ERR_FORMAT = -2,
    PROTO_ERR_OVERFLOW = -3,
    PROTO_ERR_TIMEOUT = -4
};
#define PROTO_MAX_PAYLOAD 64
#define PROTO_TIMEOUT_MS 100
void proto_init(void);
bool proto_send(const char *payload);
int proto_poll(char *out, size_t out_size, uint32_t now_ms);

#endif
