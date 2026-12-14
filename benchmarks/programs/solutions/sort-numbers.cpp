#include <algorithm>
#include <iostream>
#include <vector>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int n;
    if (!(std::cin >> n)) return 0;
    std::vector<long long> xs(n);
    for (auto &x : xs) std::cin >> x;
    std::sort(xs.begin(), xs.end());
    for (int i = 0; i < n; ++i) {
        if (i) std::cout << ' ';
        std::cout << xs[i];
    }
    std::cout << '\n';
    return 0;
}
