#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

long long hoursAt(const vector<int>& piles, int speed) {
    //@ hours
    long long total = 0;
    for (int pile : piles) total += (pile + speed - 1LL) / speed;
    return total;
//@ -
}

int slowest(const vector<int>& piles, int h) {
    //@ start
    int lo = 1, hi = *max_element(piles.begin(), piles.end());
    while (lo < hi) {
        //@ middle
        int mid = lo + (hi - lo) / 2;
        long long needed = hoursAt(piles, mid);
        //@ cut
        if (needed <= h) hi = mid;
        else lo = mid + 1;
    //@ -
    }
    //@ done
    return lo;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<int> piles(n);
    for (int& x : piles) cin >> x;
    int h;
    cin >> h;
    cout << slowest(piles, h) << "\n";
//@ -
}
