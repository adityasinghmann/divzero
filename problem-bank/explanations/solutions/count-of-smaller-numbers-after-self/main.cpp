#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

vector<int> smallerAfter(const vector<int>& nums) {
    //@ ranks
    vector<int> order = nums;
    sort(order.begin(), order.end());
    order.erase(unique(order.begin(), order.end()), order.end());
    //@ start
    int n = nums.size(), size = order.size();
    vector<int> tree(size + 1), out(n);
    for (int i = n - 1; i >= 0; i--) {
        int rank = lower_bound(order.begin(), order.end(), nums[i]) - order.begin();
        //@ count
        for (int k = rank; k > 0; k -= k & -k) out[i] += tree[k];
        //@ add
        for (int k = rank + 1; k <= size; k += k & -k) tree[k]++;
    //@ -
    }
    //@ done
    return out;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<int> nums(n);
    for (int& x : nums) cin >> x;
    for (int x : smallerAfter(nums)) cout << x << " ";
    cout << "\n";
//@ -
}
