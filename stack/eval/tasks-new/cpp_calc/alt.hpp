#pragma once

#include <charconv>
#include <cmath>
#include <cstddef>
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

namespace detail {
inline bool is_digit(char c) { return c >= '0' && c <= '9'; }
inline bool is_alpha(char c) { return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || c == '_'; }
}

inline std::vector<Token> tokenize(std::string_view src)
{
    using detail::is_alpha;
    using detail::is_digit;
    std::vector<Token> out;
    std::size_t i = 0;
    while (i < src.size()) {
        char c = src[i];
        if (c == ' ' || c == '\t') {
            ++i;
            continue;
        }
        std::size_t start = i;
        if (is_digit(c)) {
            while (i < src.size() && is_digit(src[i]))
                ++i;
            if (i + 1 < src.size() && src[i] == '.' && is_digit(src[i + 1])) {
                ++i;
                while (i < src.size() && is_digit(src[i]))
                    ++i;
            }
            out.push_back({Kind::Number, std::string(src.substr(start, i - start)), start});
        } else if (is_alpha(c)) {
            while (i < src.size() && (is_alpha(src[i]) || is_digit(src[i])))
                ++i;
            out.push_back({Kind::Name, std::string(src.substr(start, i - start)), start});
        } else if (c == '+' || c == '-' || c == '*' || c == '/' || c == '^' || c == '=') {
            out.push_back({Kind::Op, std::string(1, c), start});
            ++i;
        } else if (c == '(') {
            out.push_back({Kind::LParen, "(", start});
            ++i;
        } else if (c == ')') {
            out.push_back({Kind::RParen, ")", start});
            ++i;
        } else {
            throw Error(std::string("unexpected character '") + c + "'", start);
        }
    }
    out.push_back({Kind::End, "", src.size()});
    return out;
}

struct Node {
    enum class Type { Number, Name, Binary, Neg, Assign } type;
    std::string text;  // number text, name, operator, or assigned name
    std::size_t pos;   // token position (operator position for Binary)
    std::unique_ptr<Node> left;
    std::unique_ptr<Node> right;
};

namespace detail {

class Parser {
public:
    explicit Parser(std::string_view src) : toks_(tokenize(src)) {}

    std::unique_ptr<Node> line()
    {
        if (peek().kind == Kind::Name && toks_[i_ + 1].kind == Kind::Op && toks_[i_ + 1].text == "=") {
            const Token& name = next();
            const Token& eq = next();
            auto n = make(Node::Type::Assign, name.text, eq.pos);
            n->right = expr();
            expect_end();
            return n;
        }
        auto n = expr();
        expect_end();
        return n;
    }

private:
    std::vector<Token> toks_;
    std::size_t i_ = 0;

    const Token& peek() const { return toks_[i_]; }
    const Token& next() { return toks_[i_++]; }
    bool is_op(const char* op) const { return peek().kind == Kind::Op && peek().text == op; }

    static std::unique_ptr<Node> make(Node::Type t, std::string text, std::size_t pos)
    {
        auto n = std::make_unique<Node>();
        n->type = t;
        n->text = std::move(text);
        n->pos = pos;
        return n;
    }

    [[noreturn]] void unexpected() const
    {
        const Token& t = peek();
        if (t.kind == Kind::End)
            throw Error("unexpected end of input", t.pos);
        throw Error("unexpected '" + t.text + "'", t.pos);
    }

    void expect_end() const
    {
        if (peek().kind != Kind::End)
            unexpected();
    }

    std::unique_ptr<Node> expr()
    {
        auto l = term();
        while (is_op("+") || is_op("-")) {
            const Token& op = next();
            auto n = make(Node::Type::Binary, op.text, op.pos);
            n->left = std::move(l);
            n->right = term();
            l = std::move(n);
        }
        return l;
    }

    std::unique_ptr<Node> term()
    {
        auto l = unary();
        while (is_op("*") || is_op("/")) {
            const Token& op = next();
            auto n = make(Node::Type::Binary, op.text, op.pos);
            n->left = std::move(l);
            n->right = unary();
            l = std::move(n);
        }
        return l;
    }

    std::unique_ptr<Node> unary()
    {
        if (is_op("-")) {
            const Token& op = next();
            auto n = make(Node::Type::Neg, "-", op.pos);
            n->left = unary();
            return n;
        }
        return power();
    }

    std::unique_ptr<Node> power()
    {
        auto base = primary();
        if (is_op("^")) {
            const Token& op = next();
            auto n = make(Node::Type::Binary, op.text, op.pos);
            n->left = std::move(base);
            n->right = unary();
            return n;
        }
        return base;
    }

    std::unique_ptr<Node> primary()
    {
        const Token& t = peek();
        if (t.kind == Kind::Number) {
            next();
            return make(Node::Type::Number, t.text, t.pos);
        }
        if (t.kind == Kind::Name) {
            next();
            return make(Node::Type::Name, t.text, t.pos);
        }
        if (t.kind == Kind::LParen) {
            next();
            auto e = expr();
            if (peek().kind != Kind::RParen)
                throw Error("expected ')'", peek().pos);
            next();
            return e;
        }
        unexpected();
    }
};

}  // namespace detail

inline std::unique_ptr<Node> parse(std::string_view src)
{
    detail::Parser p(src);
    return p.line();
}

inline std::string to_string(const Node& n)
{
    switch (n.type) {
    case Node::Type::Number:
    case Node::Type::Name:
        return n.text;
    case Node::Type::Neg:
        return "(-" + to_string(*n.left) + ")";
    case Node::Type::Assign:
        return "(" + n.text + " = " + to_string(*n.right) + ")";
    case Node::Type::Binary:
        break;
    }
    return "(" + to_string(*n.left) + " " + n.text + " " + to_string(*n.right) + ")";
}

class Calc {
public:
    double eval(std::string_view line)
    {
        auto tree = parse(line);
        if (tree->type == Node::Type::Assign) {
            double v = compute(*tree->right);
            vars_[tree->text] = v;
            return v;
        }
        return compute(*tree);
    }

    std::optional<double> get(const std::string& name) const
    {
        auto it = vars_.find(name);
        if (it == vars_.end())
            return std::nullopt;
        return it->second;
    }

private:
    std::map<std::string, double> vars_;

    double compute(const Node& n) const
    {
        switch (n.type) {
        case Node::Type::Number: {
            double v = 0;
            std::from_chars(n.text.data(), n.text.data() + n.text.size(), v);
            return v;
        }
        case Node::Type::Name: {
            auto it = vars_.find(n.text);
            if (it == vars_.end())
                throw Error("unknown variable '" + n.text + "'", n.pos);
            return it->second;
        }
        case Node::Type::Neg:
            return -compute(*n.left);
        case Node::Type::Assign:
            return compute(*n.right);
        case Node::Type::Binary:
            break;
        }
        double l = compute(*n.left);
        double r = compute(*n.right);
        double v = 0;
        switch (n.text[0]) {
        case '+': v = l + r; break;
        case '-': v = l - r; break;
        case '*': v = l * r; break;
        case '/':
            if (r == 0)
                throw Error("division by zero", n.pos);
            v = l / r;
            break;
        default: v = std::pow(l, r); break;
        }
        if (!std::isfinite(v))
            throw Error("result is not finite", n.pos);
        return v;
    }
};

}  // namespace calc
