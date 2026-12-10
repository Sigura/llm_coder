#pragma once
#include <cctype>
#include <cmath>
#include <map>
#include <memory>
#include <optional>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

namespace calc {

struct Error : std::runtime_error {
    std::size_t pos;
    Error(const std::string& msg, std::size_t pos) : std::runtime_error(msg), pos(pos) {}
};

enum class Kind { Number, Name, Op, LParen, RParen, End };
struct Token { Kind kind; std::string text; std::size_t pos; };

inline std::vector<Token> tokenize(std::string_view src) {
    std::vector<Token> out;
    auto digit = [&](std::size_t i) { return i < src.size() && std::isdigit((unsigned char)src[i]); };
    auto word = [&](std::size_t i) { return i < src.size() && (std::isalnum((unsigned char)src[i]) || src[i] == '_'); };
    std::size_t i = 0;
    while (i < src.size()) {
        char c = src[i];
        std::size_t start = i;
        if (c == ' ' || c == '\t') ++i;
        else if (digit(i)) {
            while (digit(i)) ++i;
            if (i < src.size() && src[i] == '.' && digit(i + 1)) for (++i; digit(i);) ++i;
            out.push_back({Kind::Number, std::string(src.substr(start, i - start)), start});
        } else if (std::isalpha((unsigned char)c) || c == '_') {
            while (word(i)) ++i;
            out.push_back({Kind::Name, std::string(src.substr(start, i - start)), start});
        } else if (std::string_view("+-*/^=").find(c) != std::string_view::npos) {
            out.push_back({Kind::Op, std::string(1, c), i++});
        } else if (c == '(' || c == ')') {
            out.push_back({c == '(' ? Kind::LParen : Kind::RParen, std::string(1, c), i++});
        } else throw Error(std::string("unexpected character '") + c + "'", i);
    }
    out.push_back({Kind::End, "", src.size()});
    return out;
}

struct Node {
    char op = 0;  // 0 number, 'v' variable, '~' negation, '=' assignment, else binary operator
    std::string text;
    std::size_t pos = 0;
    std::unique_ptr<Node> a, b;
};

struct Parser {
    std::vector<Token> t;
    std::size_t i = 0;
    const Token& peek() const { return t[i]; }
    bool is_op(std::string_view ops) const { return peek().kind == Kind::Op && ops.find(peek().text[0]) != ops.npos; }
    [[noreturn]] void fail() const {
        throw Error(peek().kind == Kind::End ? "unexpected end of input" : "unexpected '" + peek().text + "'", peek().pos);
    }
    static std::unique_ptr<Node> make(char op, std::string text, std::size_t pos, std::unique_ptr<Node> a = nullptr,
                                      std::unique_ptr<Node> b = nullptr) {
        return std::unique_ptr<Node>(new Node{op, std::move(text), pos, std::move(a), std::move(b)});
    }
    std::unique_ptr<Node> line() {
        std::unique_ptr<Node> n;
        if (peek().kind == Kind::Name && t[i + 1].kind == Kind::Op && t[i + 1].text == "=") {
            Token name = t[i];
            i += 2;
            n = make('=', name.text, name.pos, expr());
        } else n = expr();
        if (peek().kind != Kind::End) fail();
        return n;
    }
    std::unique_ptr<Node> binary(std::unique_ptr<Node> (Parser::*next)(), const char* ops) {
        auto n = (this->*next)();
        while (is_op(ops)) {
            Token op = t[i++];
            n = make(op.text[0], op.text, op.pos, std::move(n), (this->*next)());
        }
        return n;
    }
    std::unique_ptr<Node> expr() { return binary(&Parser::term, "+-"); }
    std::unique_ptr<Node> term() { return binary(&Parser::unary, "*/"); }
    std::unique_ptr<Node> unary() {
        if (!is_op("-")) return power();
        std::size_t pos = t[i++].pos;
        return make('~', "-", pos, unary());
    }
    std::unique_ptr<Node> power() {
        auto n = primary();
        if (!is_op("^")) return n;
        std::size_t pos = t[i++].pos;
        return make('^', "^", pos, std::move(n), unary());
    }
    std::unique_ptr<Node> primary() {
        Token tok = peek();
        if (tok.kind == Kind::Number || tok.kind == Kind::Name) return ++i, make(tok.kind == Kind::Number ? 0 : 'v', tok.text, tok.pos);
        if (tok.kind != Kind::LParen) fail();
        auto n = (++i, expr());
        if (peek().kind != Kind::RParen) throw Error("expected ')'", peek().pos);
        ++i;
        return n;
    }
};

inline std::unique_ptr<Node> parse(std::string_view src) { return Parser{tokenize(src)}.line(); }

inline std::string to_string(const Node& n) {
    if (n.op == 0 || n.op == 'v') return n.text;
    if (n.op == '~') return "(-" + to_string(*n.a) + ")";
    if (n.op == '=') return "(" + n.text + " = " + to_string(*n.a) + ")";
    return "(" + to_string(*n.a) + " " + n.text + " " + to_string(*n.b) + ")";
}

class Calc {
    std::map<std::string, double> vars_;

    double value(const Node& n) const {
        if (n.op == 0) return std::stod(n.text);
        if (n.op == 'v') {
            auto it = vars_.find(n.text);
            if (it == vars_.end()) throw Error("unknown variable '" + n.text + "'", n.pos);
            return it->second;
        }
        if (n.op == '~') return -value(*n.a);
        double a = value(*n.a), b = value(*n.b);
        if (n.op == '/' && b == 0) throw Error("division by zero", n.pos);
        double r = n.op == '+' ? a + b : n.op == '-' ? a - b : n.op == '*' ? a * b : n.op == '/' ? a / b : std::pow(a, b);
        if (!std::isfinite(r)) throw Error("result is not finite", n.pos);
        return r;
    }

public:
    double eval(std::string_view line) {
        auto n = parse(line);
        if (n->op != '=') return value(*n);
        return vars_[n->text] = value(*n->a);
    }
    std::optional<double> get(const std::string& name) const {
        auto it = vars_.find(name);
        return it == vars_.end() ? std::nullopt : std::optional<double>(it->second);
    }
};

}  // namespace calc
