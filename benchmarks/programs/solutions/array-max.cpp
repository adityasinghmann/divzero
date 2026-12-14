#include <iostream>
#include <limits>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int n;
    if (!(std::cin >> n)) return 0;
    long long best = std::numeric_limits<long long>::min();
    for (int i = 0; i < n; ++i) {
        long long x;
        std::cin >> x;
        if (x > best) best = x;
    }
    std::cout << best << '\n';
    return 0;
}
