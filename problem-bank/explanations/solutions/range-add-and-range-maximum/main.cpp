#include <algorithm>
#include <climits>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

vector<long long> best, extra;

void build(const vector<int>& nums, int node, int low, int high) {
    //@ leaf
    if (low == high) {
        best[node] = nums[low];
        return;
    }
    //@ build
    int mid = (low + high) / 2;
    build(nums, 2 * node, low, mid);
    build(nums, 2 * node + 1, mid + 1, high);
    best[node] = max(best[2 * node], best[2 * node + 1]);
//@ -
}

void add(int node, int low, int high, int l, int r, int v) {
    //@ cover
    if (l <= low && high <= r) {
        best[node] += v;
        extra[node] += v;
        return;
    }
    //@ parts
    int mid = (low + high) / 2;
    if (l <= mid) add(2 * node, low, mid, l, r, v);
    if (r > mid) add(2 * node + 1, mid + 1, high, l, r, v);
    //@ again
    best[node] = max(best[2 * node], best[2 * node + 1]) + extra[node];
//@ -
}

long long largest(int node, int low, int high, int l, int r) {
    //@ whole
    if (l <= low && high <= r) return best[node];
    //@ ask
    int mid = (low + high) / 2;
    long long out = LLONG_MIN;
    if (l <= mid) out = largest(2 * node, low, mid, l, r);
    if (r > mid) out = max(out, largest(2 * node + 1, mid + 1, high, l, r));
    //@ plus
    return out + extra[node];
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, count;
    cin >> n;
    vector<int> nums(n);
    for (int& x : nums) cin >> x;
    best.assign(4 * n, 0);
    extra.assign(4 * n, 0);
    build(nums, 1, 0, n - 1);
    cin >> count;
    while (count--) {
        string op;
        int l, r, v;
        cin >> op >> l >> r;
        if (op == "add") {
            cin >> v;
            add(1, 0, n - 1, l, r, v);
        } else {
            cout << largest(1, 0, n - 1, l, r) << "\n";
        }
    }
//@ -
}
