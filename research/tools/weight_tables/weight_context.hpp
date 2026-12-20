// One tensor per call. Both arms use the same INT4 wire alphabet and coder.
#pragma once

#include <cstddef>
#include <cstdint>
#include <cstdlib>

namespace weight_context {
struct Counter {
  uint32_t zero = 1, one = 1;

  constexpr uint16_t probability() const {
    const unsigned total = zero + one;
    const unsigned p = (2048 * zero + total / 2) / total;
    return uint16_t(p < 1 ? 1 : p > 2047 ? 2047 : p);
  }
  constexpr void update(unsigned bit) {
    ++(bit ? one : zero);
    if (one + zero == 32768) {
      one = (one + 1) / 2;
      zero = (zero + 1) / 2;
    }
  }
};

// The leading 1 in each index encodes prefix length. Index 0 is unused.
using Trees = Counter[2][16];
static_assert(sizeof(Trees) == 256);

template <class Writer>
constexpr void encode(Writer& enc, const int8_t* data, size_t n, bool causal) {
  Trees trees{};
  for (size_t i = 0; i < n; ++i) {
    const unsigned symbol = unsigned(data[i] + 7);
    if (symbol > 14) std::abort();
    auto& tree = trees[causal && i && data[i - 1] == 0];
    unsigned node = 1;
    for (int shift = 3; shift >= 0; --shift) {
      const unsigned bit = (symbol >> shift) & 1u;
      enc.bit(tree[node].probability(), bit);
      tree[node].update(bit);
      node = node * 2 + bit;
    }
  }
}

template <class Reader>
void decode(Reader& dec, int8_t* out, size_t n, bool causal) {
  Trees trees{};
  bool was_zero = false;
  for (size_t i = 0; i < n; ++i) {
    auto& tree = trees[causal && was_zero];
    unsigned node = 1;
    while (node < 16) {
      // Discard the native reader's shift-5 adaptation; only the counts persist.
      uint16_t p = tree[node].probability();
      const unsigned bit = dec.decode_bit(&p);
      tree[node].update(bit);
      node = node * 2 + bit;
    }
    if (node == 31) std::abort();
    out[i] = int8_t(int(node) - 16 - 7);
    was_zero = out[i] == 0;
  }
}
}  // namespace weight_context
