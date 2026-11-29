#pragma once
#ifdef __cplusplus
#include <type_traits>
template <class E, typename std::enable_if<std::is_enum<E>::value, int>::type = 0>
constexpr typename std::underlying_type<E>::type format_as(E e) { return static_cast<typename std::underlying_type<E>::type>(e); }
#endif
