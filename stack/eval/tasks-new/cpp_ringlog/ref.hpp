#pragma once
#include <array>
#include <cstddef>
#include <cstdint>
#include <iterator>
#include <stdexcept>
#include <string>
#include <type_traits>
#include <utility>

namespace ringlog {

template <class T, std::size_t N>
class Ring {
    static_assert(N >= 1, "N must be at least 1");
    std::array<T, N> buf_{};
    std::size_t head_ = 0, size_ = 0;

    template <bool Const>
    class Iter {
        using R = std::conditional_t<Const, const Ring, Ring>;
        R* r_ = nullptr;
        std::size_t i_ = 0;
        friend class Ring;
        Iter(R* r, std::size_t i) : r_(r), i_(i) {}

    public:
        using iterator_category = std::forward_iterator_tag;
        using value_type = T;
        using difference_type = std::ptrdiff_t;
        using pointer = std::conditional_t<Const, const T*, T*>;
        using reference = std::conditional_t<Const, const T&, T&>;
        Iter() = default;
        operator Iter<true>() const { return Iter<true>(r_, i_); }
        reference operator*() const { return (*r_)[i_]; }
        pointer operator->() const { return &(*r_)[i_]; }
        Iter& operator++() { ++i_; return *this; }
        Iter operator++(int) { Iter t = *this; ++i_; return t; }
        bool operator==(const Iter& o) const { return r_ == o.r_ && i_ == o.i_; }
    };

public:
    using iterator = Iter<false>;
    using const_iterator = Iter<true>;

    bool push(const T& v) { return emplace(T(v)); }
    bool push(T&& v) { return emplace(std::move(v)); }
    void pop_front() {
        check();
        head_ = (head_ + 1) % N;
        --size_;
    }
    T& front() { check(); return buf_[head_]; }
    const T& front() const { check(); return buf_[head_]; }
    T& back() { check(); return (*this)[size_ - 1]; }
    const T& back() const { check(); return (*this)[size_ - 1]; }
    T& operator[](std::size_t i) { return buf_[(head_ + i) % N]; }
    const T& operator[](std::size_t i) const { return buf_[(head_ + i) % N]; }
    T& at(std::size_t i) { if (i >= size_) throw std::out_of_range("Ring::at"); return (*this)[i]; }
    const T& at(std::size_t i) const { if (i >= size_) throw std::out_of_range("Ring::at"); return (*this)[i]; }
    std::size_t size() const { return size_; }
    bool empty() const { return size_ == 0; }
    bool full() const { return size_ == N; }
    void clear() { head_ = size_ = 0; }
    static constexpr std::size_t capacity() { return N; }

    iterator begin() { return iterator(this, 0); }
    iterator end() { return iterator(this, size_); }
    const_iterator begin() const { return const_iterator(this, 0); }
    const_iterator end() const { return const_iterator(this, size_); }
    const_iterator cbegin() const { return begin(); }
    const_iterator cend() const { return end(); }

private:
    void check() const { if (size_ == 0) throw std::out_of_range("Ring is empty"); }
    bool emplace(T&& v) {
        bool dropped = full();
        if (dropped) pop_front();
        buf_[(head_ + size_) % N] = std::move(v);
        ++size_;
        return dropped;
    }
};

enum class Level { Debug, Info, Warn, Error };
struct Entry { Level level; std::string text; std::uint64_t seq; };

template <std::size_t N>
class Log {
    Ring<Entry, N> ring_;
    std::uint64_t seq_ = 0, dropped_ = 0;

public:
    class View {
        const Log* log_;
        Level min_;

    public:
        class iterator {
            typename Ring<Entry, N>::const_iterator it_, end_;
            Level min_ = Level::Debug;
            void skip() { while (it_ != end_ && it_->level < min_) ++it_; }

        public:
            using iterator_category = std::forward_iterator_tag;
            using value_type = Entry;
            using difference_type = std::ptrdiff_t;
            iterator() = default;
            iterator(typename Ring<Entry, N>::const_iterator it, typename Ring<Entry, N>::const_iterator end, Level min)
                : it_(it), end_(end), min_(min) { skip(); }
            const Entry& operator*() const { return *it_; }
            iterator& operator++() { ++it_; skip(); return *this; }
            iterator operator++(int) { iterator t = *this; ++*this; return t; }
            bool operator==(const iterator& o) const { return it_ == o.it_; }
        };
        View(const Log* log, Level min) : log_(log), min_(min) {}
        iterator begin() const { return iterator(log_->begin(), log_->end(), min_); }
        iterator end() const { return iterator(log_->end(), log_->end(), min_); }
    };

    void write(Level level, std::string text) {
        if (ring_.push(Entry{level, std::move(text), ++seq_})) ++dropped_;
    }
    std::uint64_t dropped() const { return dropped_; }
    auto begin() const { return ring_.begin(); }
    auto end() const { return ring_.end(); }
    std::size_t size() const { return ring_.size(); }
    View filter(Level min) const { return View(this, min); }
    std::size_t count(Level min) const {
        std::size_t n = 0;
        for (const Entry& e : ring_) n += e.level >= min;
        return n;
    }
};

}  // namespace ringlog
