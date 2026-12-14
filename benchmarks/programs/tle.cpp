// Reads the input correctly, then never finishes: Time Limit Exceeded on the first test.
#include <iostream>

int main() {
    int n;
    std::cin >> n;
    volatile unsigned long long spin = 0;
    while (true) {
        ++spin;
    }
}
