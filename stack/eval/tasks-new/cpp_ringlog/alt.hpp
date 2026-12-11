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
    static_assert(N >= 1, "Ring capacity must be at least 1");

    template <bool Const>
    class Iter {
        using RingPtr = std::conditional_t<Const, const Ring*, Ring*>;

    public:
        using iterator_concept = std::forward_iterator_tag;
        using iterator_category = std::forward_iterator_tag;
        using value_type = T;
        using difference_type = std::ptrdiff_t;
        using reference = std::conditional_t<Const, const T&, T&>;
        using pointer = std::conditional_t<Const, const T*, T*>;

        Iter() = default;
        Iter(RingPtr ring, std::size_t i) : ring_(ring), i_(i) {}
        template <bool C = Const, class = std::enable_if_t<C>>
        Iter(const Iter<false>& other) : ring_(other.ring_), i_(other.i_) {}

        reference operator*() const { return (*ring_)[i_]; }
        pointer operator->() const { return &(*ring_)[i_]; }
        Iter& operator++()
        {
            ++i_;
            return *this;
        }
        Iter operator++(int)
        {
            Iter tmp = *this;
            ++i_;
            return tmp;
        }
        friend bool operator==(const Iter& a, const Iter& b) { return a.ring_ == b.ring_ && a.i_ == b.i_; }

    private:
        friend class Ring;
        template <bool>
        friend class Iter;
        RingPtr ring_ = nullptr;
        std::size_t i_ = 0;
    };

public:
    using value_type = T;
    using size_type = std::size_t;
    using iterator = Iter<false>;
    using const_iterator = Iter<true>;

    bool push(const T& v)
    {
        bool dropped = drop_if_full();
        data_[(head_ + count_) % N] = v;
        ++count_;
        return dropped;
    }

    bool push(T&& v)
    {
        bool dropped = drop_if_full();
        data_[(head_ + count_) % N] = std::move(v);
        ++count_;
        return dropped;
    }

    void pop_front()
    {
        if (empty())
            throw std::out_of_range("Ring::pop_front on empty ring");
        data_[head_] = T();
        head_ = (head_ + 1) % N;
        --count_;
    }

    T& front() { return at_checked_end(0); }
    const T& front() const { return const_cast<Ring*>(this)->at_checked_end(0); }
    T& back() { return at_checked_end(count_ - 1); }
    const T& back() const { return const_cast<Ring*>(this)->at_checked_end(count_ - 1); }

    T& operator[](std::size_t i) { return data_[(head_ + i) % N]; }
    const T& operator[](std::size_t i) const { return data_[(head_ + i) % N]; }

    T& at(std::size_t i)
    {
        if (i >= count_)
            throw std::out_of_range("Ring::at index out of range");
        return (*this)[i];
    }
    const T& at(std::size_t i) const
    {
        if (i >= count_)
            throw std::out_of_range("Ring::at index out of range");
        return (*this)[i];
    }

    std::size_t size() const { return count_; }
    bool empty() const { return count_ == 0; }
    bool full() const { return count_ == N; }
    void clear()
    {
        while (!empty())
            pop_front();
        head_ = 0;
    }
    static constexpr std::size_t capacity() { return N; }

    iterator begin() { return iterator(this, 0); }
    iterator end() { return iterator(this, count_); }
    const_iterator begin() const { return const_iterator(this, 0); }
    const_iterator end() const { return const_iterator(this, count_); }
    const_iterator cbegin() const { return begin(); }
    const_iterator cend() const { return end(); }

private:
    std::array<T, N> data_{};
    std::size_t head_ = 0;
    std::size_t count_ = 0;

    bool drop_if_full()
    {
        if (!full())
            return false;
        pop_front();
        return true;
    }

    T& at_checked_end(std::size_t i)
    {
        if (empty())
            throw std::out_of_range("Ring is empty");
        return (*this)[i];
    }
};

enum class Level { Debug, Info, Warn, Error };
struct Entry { Level level; std::string text; std::uint64_t seq; };

template <std::size_t N>
class Log {
    using RingT = Ring<Entry, N>;

public:
    using const_iterator = typename RingT::const_iterator;

    class FilterView {
    public:
        class iterator {
        public:
            using iterator_concept = std::forward_iterator_tag;
            using iterator_category = std::forward_iterator_tag;
            using value_type = Entry;
            using difference_type = std::ptrdiff_t;
            using reference = const Entry&;
            using pointer = const Entry*;

            iterator() = default;
            iterator(const_iterator it, const_iterator end, Level min) : it_(it), end_(end), min_(min) { skip(); }

            const Entry& operator*() const { return *it_; }
            const Entry* operator->() const { return &*it_; }
            iterator& operator++()
            {
                ++it_;
                skip();
                return *this;
            }
            iterator operator++(int)
            {
                iterator tmp = *this;
                ++*this;
                return tmp;
            }
            friend bool operator==(const iterator& a, const iterator& b) { return a.it_ == b.it_; }

        private:
            const_iterator it_{};
            const_iterator end_{};
            Level min_ = Level::Debug;

            void skip()
            {
                while (it_ != end_ && it_->level < min_)
                    ++it_;
            }
        };

        FilterView(const Log& log, Level min) : log_(&log), min_(min) {}
        iterator begin() const { return iterator(log_->begin(), log_->end(), min_); }
        iterator end() const { return iterator(log_->end(), log_->end(), min_); }

    private:
        const Log* log_;
        Level min_;
    };

    void write(Level level, std::string text)
    {
        ++seq_;
        if (ring_.push(Entry{level, std::move(text), seq_}))
            ++dropped_;
    }

    std::uint64_t dropped() const { return dropped_; }
    const_iterator begin() const { return ring_.begin(); }
    const_iterator end() const { return ring_.end(); }
    std::size_t size() const { return ring_.size(); }

    FilterView filter(Level min) const { return FilterView(*this, min); }

    std::size_t count(Level min) const
    {
        std::size_t n = 0;
        for (const Entry& e : ring_)
            if (e.level >= min)
                ++n;
        return n;
    }

private:
    RingT ring_;
    std::uint64_t seq_ = 0;
    std::uint64_t dropped_ = 0;
};

}  // namespace ringlog
