#include <iostream>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int q;
    if (!(std::cin >> q)) return 0;
    while (q--) {
        long long a, b;
        std::cin >> a >> b;
        std::cout << a + b << '\n';
    }
    return 0;
}
