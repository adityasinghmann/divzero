#include <algorithm>
#include <climits>
#include <iostream>
#include <vector>
using namespace std;

int maximumGap(const vector<int>& nums) {
    //@ start
    int n = nums.size();
    int low = *min_element(nums.begin(), nums.end());
    int high = *max_element(nums.begin(), nums.end());
    if (low == high) return 0;
    //@ width
    int width = max(1, (high - low) / (n - 1));
    int count = (high - low) / width + 1;
    vector<int> least(count, INT_MAX), most(count, -1);
    for (int x : nums) {
        //@ drop
        int b = (x - low) / width;
        least[b] = min(least[b], x);
        most[b] = max(most[b], x);
    //@ -
    }
    int gap = 0, before = low;
    for (int b = 0; b < count; b++) {
        //@ empty
        if (most[b] < 0) continue;
        //@ gap
        gap = max(gap, least[b] - before);
        before = most[b];
    //@ -
    }
    //@ done
    return gap;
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
    cout << maximumGap(nums) << "\n";
//@ -
}
